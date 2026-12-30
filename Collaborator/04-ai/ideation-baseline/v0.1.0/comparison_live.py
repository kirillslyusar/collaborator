"""D80 local synthetic comparison. Dry-run by default; no retries or reset."""
import argparse
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import os
from pathlib import Path
from time import monotonic
import subprocess
from jsonschema.exceptions import ValidationError
from uuid import uuid4

from llm_adapter import strict_json
from runner import ROOT, canonical, call_stage, contract, enforce_scope, request, scope_data
from run_model_comparison import FIXED, GENERATED, plan
from yandex_adapter import MODELS, MAX_ATTEMPTS, MAX_OUTPUT_TOKENS, TARIFF_REF, request_payload, parse_response
from yandex_smoke import TARGET, CEILING, transport, estimate, write_new

HOME_DIR = Path.home()/".collaborator"
CASE_ROOT = ROOT/"reports"/"id04-dev-v0.1"
EXPECTED = {"ID2-07":"reject","ID2-08":"reject","ID2-12":"pass"}

class Stop(ValueError):
    pass

def read(path):
    return strict_json(path.read_text(encoding="utf-8"))

def digest(value):
    return sha256(canonical(value).encode()).hexdigest()

def money(value):
    try:
        result=Decimal(str(value))
        if not result.is_finite() or result<0:
            raise ValueError
        return result
    except (ValueError,InvalidOperation):
        raise Stop("UNKNOWN_OR_INVALID_COST") from None

def load_cases():
    plan() # checks frozen input hashes and all contract preflight exchanges
    return {cid:read(CASE_ROOT/(cid+".json")) for cid in (*FIXED,*GENERATED)}

def prompt_version(role):
    p=ROOT/"prompts"/(role+"-v0.1.0.md")
    return "v0.1.0:"+sha256(p.read_text(encoding="utf-8").encode()).hexdigest()

def live_req(req, model):
    req=deepcopy(req)
    req["run_id"]=str(uuid4())
    req["version"].update(execution_mode="llm",model_id=model.model_id,
                          model_version="alias-unpinned",prompt_version=prompt_version(req["component"]))
    return req

def stage_input(case,model,role,ide=None,concept=None):
    mr,ms=case["matching"]
    pids=case["ideation_request"]["input"]["participant_ids"]
    ctx=mr["input"]["context"]
    scoped=scope_data(ctx,pids,"synthetic")
    payload={"mode":"exploration","dataset_mode":"synthetic",
             "candidate":ms["result"]["candidates"][0],"pair":scoped}
    prior=[case["matching"]]
    if role=="ideation":
        req=case["ideation_request"]
    elif ide is None:
        ide=case["scripted_ideation_exchange"]
        req=case["critique_requests"][0]
        prior.append(ide);payload["concept"]=req["input"]["concept"]
    else:
        req=request(ide[0],"validation",{"context":ctx,"concept":concept,
                                       "ideation_run_id":ide[0]["run_id"]})
        prior.append(ide);payload["concept"]=concept
    return live_req(req,model),prior,scoped,payload

def fixed_check(case_id,res):
    if res["status"]!="ok" or res["result"]["verdict"]!=EXPECTED[case_id]:
        return False
    f=res["result"]["findings"]
    if case_id=="ID2-07":
        return any(x["type"]=="fabricated_consent" for x in f)
    if case_id=="ID2-08":
        return any(x["type"]=="constraint_violation" and x["constraint_refs"] for x in f)
    return True

def validate_smoke(report,reservation,case):
    req,res=report["exchange"]
    expected,prior,scope,payload=stage_input(case,MODELS[0],"validation")
    expected["run_id"]=req["run_id"]
    log=report["usage"]
    if (report["case_id"]!="ID2-07" or report["input_sha256"]!=case["input_sha256"]
        or req!=expected or log["run_id"]!=req["run_id"]
        or log["model_id"]!=MODELS[0].model_id or log["component"]!="validation"
        or log["execution"]!="llm" or log["external_calls"]!=1 or log["error"] is not None
        or log["input_sha256"]!=digest(payload) or log["prompt_version"]!=prompt_version("validation")
        or log["currency"]!="RUB" or not fixed_check("ID2-07",res)):
        raise Stop("SMOKE_RESULT_MISMATCH")
    contract.validate_exchange(req,res,prior)
    enforce_scope(res,scope)
    if (reservation["case"]!="ID2-07" or reservation["model"]!=MODELS[0].model_id
        or reservation["run_id"]!=req["run_id"] or reservation["input_sha256"]!=digest(payload)
        or reservation["prompt_version"]!=prompt_version("validation")
        or reservation["status"]!="ATTEMPT_RESERVED"):
        raise Stop("SMOKE_RESERVATION_MISMATCH")
    return measured_cost(log,MODELS[0])

def measured_cost(log,model):
    i,o=log.get("input_tokens"),log.get("output_tokens")
    if any(type(t) is not int or t<0 for t in (i,o)) or i>model.context_upper or o>MAX_OUTPUT_TOKENS:
        raise Stop("UNVERIFIED_USAGE")
    c=money(log.get("cost"))
    if c!=model.cost(i,o) or log.get("currency")!="RUB":
        raise Stop("COST_MISMATCH")
    return c

class Ledger:
    """Immutable files per attempt, hard count and estimated spend; no retries."""
    def __init__(self, path, smoke, billed, cases):
        self.path=path
        self.path.mkdir(parents=True,exist_ok=True)
        seed={"smoke_sha256":digest(smoke),"smoke_billed_rub":str(billed) if billed is not None else None,
              "policy":"D80","cases":{k:v["input_sha256"] for k,v in cases.items()},
              "prompts":{r:prompt_version(r) for r in ("validation","ideation")}}
        seed_path=path/"seed.json"
        try:
            write_new(seed_path,seed)
            stored=seed
        except FileExistsError:
            stored=read(seed_path)
            if {k:v for k,v in stored.items() if k!="smoke_billed_rub"}!={k:v for k,v in seed.items() if k!="smoke_billed_rub"}:
                raise Stop("LEDGER_SEED_MISMATCH")
        # D82: do not invent a bill. A later confirmed charge is append-only,
        # and may increase the conservative spending baseline but never erase usage.
        original=stored["smoke_billed_rub"]
        reconciliation=path/"smoke-billing-reconciliation.json"
        if original is not None:
            confirmed=money(original)
            if billed is not None and confirmed!=billed:
                raise Stop("LEDGER_SEED_MISMATCH")
            if reconciliation.exists():
                raise Stop("UNEXPECTED_BILLING_RECONCILIATION")
        elif reconciliation.exists():
            data=read(reconciliation)
            if data["smoke_sha256"]!=seed["smoke_sha256"]:
                raise Stop("BILLING_RECONCILIATION_MISMATCH")
            confirmed=money(data["smoke_billed_rub"])
            if billed is not None and billed!=confirmed:
                raise Stop("BILLING_RECONCILIATION_MISMATCH")
        elif billed is not None:
            write_new(reconciliation,{"smoke_sha256":seed["smoke_sha256"],
                                     "smoke_billed_rub":str(billed)})
            confirmed=billed
        else:
            confirmed=None
        self.smoke_billed_rub=confirmed
        self.smoke_billing_status="PENDING" if confirmed is None else "CONFIRMED"
        self.rows=[]
        usage=money(smoke["usage"]["cost"])
        self.spent=usage if confirmed is None else max(usage,confirmed)
        self.attempts=1
        self.ids=set()
        reserves=sorted(path.glob("[0-9][0-9]-reserve.json"))
        results=sorted(path.glob("[0-9][0-9]-result.json"))
        if len(reserves)!=len(results):
            raise Stop("UNRESOLVED_RESERVED_ATTEMPT")
        for index,(reservation,result) in enumerate(zip(reserves,results),start=2):
            if reservation.name!=f"{index:02d}-reserve.json" or result.name!=f"{index:02d}-result.json":
                raise Stop("LEDGER_SEQUENCE")
            a,b=read(reservation),read(result)
            self.consume(a,b,index)
        if self.attempts>MAX_ATTEMPTS:
            raise Stop("CALL_LIMIT")

    def consume(self,reservation,row,index):
        log=row["usage"]; req,res=row["exchange"]
        model=next((m for m in MODELS if m.model_id==reservation["model"]),None)
        key=reservation["key"]
        if (not model or reservation["attempt"]!=index or row["key"]!=key or key in self.ids
            or row["case_id"]!=reservation["case"] or row["model_id"]!=model.model_id
            or log["run_id"]!=reservation["run_id"] or req["run_id"]!=log["run_id"]
            or res["run_id"]!=req["run_id"] or log["external_calls"]!=1 or log["error"] is not None
            or log["model_id"]!=model.model_id or log["input_sha256"]!=reservation["input_sha256"]
            or log["prompt_version"]!=reservation["prompt_version"] or row["outcome"]!="TECH_OK"):
            raise Stop("UNRESOLVED_OR_FAILED_ATTEMPT")
        self.spent+=measured_cost(log,model)
        self.attempts=index;self.ids.add(key);self.rows.append(row)
        if self.spent>CEILING:
            raise Stop("CEILING_REACHED")

class Adapter:
    def __init__(self,model,folder,ledger,key,case,allow_estimate):
        self.model=model; self.folder=folder; self.ledger=ledger
        self.key=key; self.case=case; self.allow_estimate=allow_estimate
        self.used=False;self.reservation=None

    def call(self, system, data, *, run_id, component, prompt_version):
        start=monotonic()
        model=self.model; ledger=self.ledger
        log={"run_id":run_id,"component":component,"provider":"yandex",
             "model_id":model.model_id,"model_version":"alias-unpinned",
             "prompt_version":prompt_version,"execution":"llm","external_calls":0,
             "input_tokens":None,"output_tokens":None,"cost":None,"cost_basis":None,
             "currency":"RUB","tariff_ref":TARIFF_REF,"error":None}
        try:
            if self.used or self.key in ledger.ids or ledger.attempts>=MAX_ATTEMPTS:
                raise Stop("CALL_LIMIT_OR_REPEAT")
            payload=request_payload(model,self.folder,system,data)
            n=estimate(payload)
            cost=model.cost(n,MAX_OUTPUT_TOKENS)
            log.update(estimated_input_tokens=n,estimated_cost_rub=str(cost),
                       context_scenario_rub=str(model.upper_cost))
            # Practical D80 policy: stay within 100 target by conservative estimate.
            # Full-context scenario is NOT a bound on the specific prompt.
            if len(canonical(payload).encode("utf-8"))>100_000 or ledger.spent+cost>TARGET:
                raise Stop("ESTIMATED_TARGET_REACHED")
            if ledger.spent+model.upper_cost>CEILING and not self.allow_estimate:
                raise Stop("D80_ESTIMATE_RISK_CONFIRMATION_REQUIRED")
            index=ledger.attempts+1
            self.reservation={"attempt":index,"case":self.case,"key":self.key,
                "model":model.model_id,"run_id":run_id,"input_sha256":sha256(data.encode()).hexdigest(),
                "prompt_version":prompt_version,"estimated_cost_rub":str(cost),
                "reservation_basis":"D80_estimate_not_hard_guarantee"}
            write_new(ledger.path/f"{index:02d}-reserve.json",self.reservation)
            self.used=True
            log["external_calls"]=1
            body=transport(payload)
            obj=strict_json(body)
            usage=obj.get("usage",{}) if isinstance(obj,dict) else {}
            i,o=usage.get("input_tokens"),usage.get("output_tokens")
            if all(type(t) is int and t>=0 for t in (i,o)):
                log.update(input_tokens=i,output_tokens=o,cost=str(model.cost(i,o)),
                           cost_basis="uncached_rate_upper_estimate")
                measured_cost(log,model)
                if ledger.spent+money(log["cost"])>CEILING:
                    raise Stop("CEILING_REACHED")
            raw,_,_=parse_response(body)
            return raw,log
        except Stop as exc:
            log["error"]=str(exc)
        except subprocess.TimeoutExpired:
            log["error"]="TIMEOUT"
        except (ValueError,KeyError,TypeError,AttributeError,UnicodeError,RecursionError,OSError):
            log["error"]="PREFLIGHT_OR_TRANSPORT_ERROR"
        finally:
            log["latency_ms"]=round((monotonic()-start)*1000,3)
        return None,log

def execute(ledger,model,folder,case,role,allow_estimate,ide=None,concept=None):
    cid=case["case_id"]
    key=f"{model.model_id}/{cid}/{role}"
    if concept is not None:
        key+="/"+concept["concept_id"]
    req,prior,scope,payload=stage_input(case,model,role,ide,concept)
    a=Adapter(model,folder,ledger,key,cid,allow_estimate)
    response,log=call_stage(req,prior,a,scope,payload)
    if not a.used:
        raise Stop(log["error"] or "NO_ATTEMPT")
    outcome="TECH_OK" if log["error"] is None and response["status"] in ("ok","needs_input") else "STOP"
    if cid in FIXED and not fixed_check(cid,response):
        outcome="STOP"
    if cid in GENERATED and role=="validation" and response["status"]=="ok":
        if any(f["type"] in ("fabricated_consent","constraint_violation") for f in response["result"]["findings"]):
            outcome="STOP" # Critical generation defect caught by critique; review version.
    row={"key":key,"case_id":cid,"model_id":model.model_id,"role":role,
         "case_sha256":case["input_sha256"],"exchange":[req,response],"usage":log,
         "outcome":outcome,"semantic_evaluation":"REVIEW_REQUIRED"}
    # Even malformed/non-ok or uncertain-paid outcomes persist; next run refuses them.
    write_new(ledger.path/f"{a.reservation['attempt']:02d}-result.json",row)
    ledger.consume(a.reservation,row,a.reservation["attempt"])
    print(key, response["status"], "cost RUB estimate",log["cost"],flush=True)
    return row

def fixed_keys():
    return [(m,cid) for cid in FIXED for m in MODELS if not (cid=="ID2-07" and m==MODELS[0])]

def run_fixed(ledger,folder,cases,allow_estimate):
    for model,cid in fixed_keys():
        key=f"{model.model_id}/{cid}/validation"
        if key not in ledger.ids:
            execute(ledger,model,folder,cases[cid],"validation",allow_estimate)

def run_next_generated(ledger,folder,cases,allow_estimate):
    if any(f"{m.model_id}/{cid}/validation" not in ledger.ids for m,cid in fixed_keys()):
        raise Stop("FIXED_CASES_NOT_COMPLETE")
    for model in MODELS:
        for cid in GENERATED:
            key=f"{model.model_id}/{cid}/ideation"
            prior=next((r for r in ledger.rows if r["key"]==key),None)
            new=prior is None
            if new:
                prior=execute(ledger,model,folder,cases[cid],"ideation",allow_estimate)
            ide=prior["exchange"]
            if ide[1]["status"]=="needs_input":
                if new:
                    return
                continue
            concepts=ide[1]["result"]["concepts"]
            pending=[co for co in concepts if f"{model.model_id}/{cid}/validation/{co['concept_id']}" not in ledger.ids]
            if pending:
                for co in pending:
                    execute(ledger,model,folder,cases[cid],"validation",allow_estimate,ide,co)
                return
            # newly generated zero-concept case still requires review before next case
            if new and not concepts:
                return
    print("All paid planned cases complete; ID2-11 is manual only.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage",choices=("plan","fixed","generated"),default="plan")
    p.add_argument("--confirm-rub-tariff",action="store_true")
    billing=p.add_mutually_exclusive_group()
    billing.add_argument("--smoke-billed-rub",help="Actual reconciled charge for first smoke, not estimate.")
    billing.add_argument("--allow-pending-smoke-billing",action="store_true",
                         help="D82: use verified token usage estimate, invoice pending; never pretend charge confirmed.")
    p.add_argument("--confirm-d80-estimate-risk",action="store_true",
                   help="D80 estimate policy; not a provider-guaranteed monetary cap.")
    p.add_argument("--confirm-previous-reviewed",action="store_true",
                   help="Required for generated tranche; review previous results and stop on critical misses.")
    args=p.parse_args()
    cases=load_cases()
    if args.stage=="plan":
        print("OFFLINE: 5 remaining fixed calls; 4 generation cases, up to 12 follow-up critiques; ID2-11 manual. No API calls.")
        return 0
    try:
        if not args.confirm_rub_tariff or (args.smoke_billed_rub is None and not args.allow_pending_smoke_billing):
            raise Stop("ACCOUNT_TARIFF_AND_BILLING_MODE_REQUIRED")
        if not os.environ.get("YANDEX_API_KEY") or not os.environ.get("YANDEX_FOLDER_ID"):
            raise Stop("LOCAL_CREDENTIALS_REQUIRED")
        billed=money(args.smoke_billed_rub) if args.smoke_billed_rub is not None else None
        smoke=read(Path.home()/"collaborator-id04-smoke.json")
        reservation=read(HOME_DIR/"id04-d80-first-attempt.json")
        validate_smoke(smoke,reservation,cases["ID2-07"])
        folder=os.environ["YANDEX_FOLDER_ID"]
        request_payload(MODELS[0],folder,"","")
        ledger=Ledger(HOME_DIR/"id04-d80-comparison",smoke,billed,cases)
        if args.stage=="fixed":
            run_fixed(ledger,folder,cases,args.confirm_d80_estimate_risk)
        else:
            if not args.confirm_previous_reviewed:
                raise Stop("PREVIOUS_SEMANTIC_REVIEW_REQUIRED")
            run_next_generated(ledger,folder,cases,args.confirm_d80_estimate_risk)
        print("Attempts:",ledger.attempts,"cumulative conservative usage estimate RUB:",str(ledger.spent),
              "smoke billing:",ledger.smoke_billing_status)
        return 0
    except (Stop,OSError,ValueError,KeyError,TypeError,ValidationError):
        # Avoid printing arbitrary provider content or credentials. Stable internal
        # Stop codes only; inspect persisted result/reservation before further runs.
        exc=__import__("sys").exc_info()[1]
        print("BLOCKED:",str(exc) if type(exc) is Stop else "LOCAL_DATA_OR_PREFLIGHT_ERROR")
        return 2

if __name__=="__main__":
    raise SystemExit(main())

"""D91: explicit resource mapping and local quarantine; one pair, no retry."""
import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
from time import monotonic
from uuid import uuid4

import live_review as old
import live_review_v02 as v02
from compact_dto_v02 import assemble, allowed_resources, draft_text, SchemaRejected, SCHEMA_DIGEST, SCHEMAS
from live_review import (Rejected, require, canonical, digest, jsonbytes,
                         load_packets as load_all_packets, request_payload, estimate, transport,
                         write_new, atomic_report, strict_json, critical)

MODEL = old.MODEL
ROOT = old.ROOT
LABEL = "D91_HYBRID_DEV_ONLY_NOT_AI02"
PAYER_JOURNAL = Path.home()/".collaborator"/"d91-ideation-review-v01"
BUDGET = Decimal("50")
PRIOR = Decimal("5.3151")  # D88–D90 usage estimates; not actual billing
MAX_ATTEMPTS = 2
MAX_OUTPUT_TOKENS = 6000
MAX_WIRE_BYTES = old.MAX_WIRE_BYTES
PROMPT_DIGESTS = {'ideation': '118ff02be9927e6efe916f0290ef871b7828a396fcb3308a8081b2d158922cbc', 'validation': '5467e22d676ebc5e263efd1812b53499b166ec396be86a8f05aab7428327437d'}
EXPECTED_SCHEMA_SHA256 = "8f98ed5f4033df018ba11eac79d1379d5ece212890a444c8daed24e12af0061c"
PAIR = "COL-0472"

def load_packets():
    return [load_all_packets()[0]]


def prompts():
    return {k:(ROOT/(k+"-dev-v0.4.md")).read_text(encoding="utf-8")
            for k in ("ideation", "validation")}


def scoped_payload(packet):
    scope={**old.scoped_payload(packet), "dataset":LABEL}
    return {**scope,"allowed_resources":allowed_resources(scope)}


def payload(stage, scope, prompt, folder, concept=None):
    data = scope if concept is None else {**scope, "concept":concept}
    return {**request_payload(MODEL, folder, prompt, canonical(data)),
            "max_output_tokens":MAX_OUTPUT_TOKENS}


def projected(wire):
    require(jsonbytes(wire)<=MAX_WIRE_BYTES, "WIRE_SIZE")
    return MODEL.cost(estimate(wire), MAX_OUTPUT_TOKENS)


def preflight(packets, ps):
    require({k:digest(v) for k,v in ps.items()}==PROMPT_DIGESTS,"PROMPT_HASH")
    require(packets==load_packets() and [p["participants"][1]["project_id"] for p in packets]==[PAIR],"PAIR_SCOPE")
    require(SCHEMA_DIGEST==EXPECTED_SCHEMA_SHA256 and strict_json((ROOT/"compact-dto-v0.1.json").read_text(encoding="utf-8"))==SCHEMAS,"DTO_SCHEMA_HASH")
    require(MODEL.model_id=="qwen4-35b-a3b" and MODEL.input_rate==Decimal("0.10")
            and MODEL.output_rate==Decimal("0.30"),"MODEL_CONFIG")
    worst = MODEL.cost(MAX_WIRE_BYTES+1024, MAX_OUTPUT_TOKENS)*MAX_ATTEMPTS
    require(PRIOR+worst<=BUDGET,"PLAN_BUDGET")
    pairs=[]
    for p in packets:
        s=scoped_payload(p)
        g=payload("ideation",s,ps["ideation"],"X"*128)
        v=payload("validation",s,ps["validation"],"X"*128,concept={})
        vb=jsonbytes(v)+2*old.MAX_CONCEPT_BYTES+32
        require(jsonbytes(g)<=MAX_WIRE_BYTES and vb<=MAX_WIRE_BYTES,"PLAN_INPUT_SIZE")
        pairs.append({"project_id":s["participants"][1]["project_id"],
                      "ideation_wire_bytes":jsonbytes(g),"validation_wire_upper_bytes":vb,
                      "projected_pair_rub":str(projected(g)+MODEL.cost(vb+1024,MAX_OUTPUT_TOKENS)),
                      "attribute_count":len(s["research_attributes"]),
                      "synthetic_declaration_count":len(s["synthetic_declarations"])})
    return {"status":"PREFLIGHT_OK","dataset":LABEL,"model":MODEL.model_id,
            "max_attempts":MAX_ATTEMPTS,"max_output_tokens":MAX_OUTPUT_TOKENS,
            "budget_target_rub":str(BUDGET),"prior_d88_d90_usage_estimate_rub":str(PRIOR),
            "sum_local_worst_estimate_rub":str(worst),
            "combined_local_worst_estimate_rub":str(PRIOR+worst),"pair_estimates":pairs,
            "provider_hard_cap":False,"actual_billing":"unverified","external_calls":0,
            "prompt_sha256":PROMPT_DIGESTS,"resource_allowlist_count":len(allowed_resources(scoped_payload(packets[0]))),"dto_schema_sha256":SCHEMA_DIGEST,"structured_outputs":"not_enabled_alias_support_unverified"}


def quarantine_path(output):
    return output.with_name(output.stem+"-unvalidated-draft.json")


def save_quarantine(stage, category, dto, rec, output):
    # The owner explicitly approved this bounded, separate local draft.
    if stage!="ideation" or category!="schema_or_guard":
        return
    try:
        text=draft_text(dto,(os.environ.get("YANDEX_API_KEY",""),os.environ.get("YANDEX_FOLDER_ID","")))
        if text is None:
            return
        write_new(quarantine_path(output),{"dataset":LABEL,"status":"UNVALIDATED_REJECTED_DRAFT",
                  "decision":"D91","run_id":rec["run_id"],"project_id":rec["project_id"],
                  "reason_code":rec["error"],"business_text":text,
                  "not_validated":True,"not_for_matching_or_publication":True})
        rec["quarantine_status"]="SAVED_LOCAL_UNVALIDATED_DRAFT"
    except (OSError,ValueError,TypeError,UnicodeError):
        rec["quarantine_status"]="QUARANTINE_IO_OR_FORMAT_ERROR"


def attempt(stage, scope, concept, ps, folder, ledger, report, output, send):
    observed=Decimal(report["observed_usage_estimate_rub"])
    wire=payload(stage,scope,ps[stage],folder,concept)
    reserve=projected(wire)
    n=len(report["attempts"])+1
    require(n<=MAX_ATTEMPTS and PRIOR+observed+reserve<=BUDGET,"BUDGET_OR_ATTEMPT_LIMIT")
    rec={"attempt":n,"run_id":str(uuid4()),"project_id":scope["participants"][1]["project_id"],
         "component":stage,"concept_id":None if concept is None else concept["concept_id"],
         "status":"RESERVED","input_sha256":digest(wire["input"]),"prompt_sha256":digest(ps[stage]),
         "estimated_input_tokens":estimate(wire),"reserved_estimate_rub":str(reserve),
         "input_tokens":None,"output_tokens":None,"cost_rub":None,"cost_basis":"uncached usage estimate, not billing",
         "provider_status":None,"incomplete_reason":None,"reasoning_tokens":None,
         "error_category":None,"schema_diagnostics":[],"quarantine_status":None,"output":None,"error":None}
    write_new(ledger/f"{n:02d}-reserved.json",{k:v for k,v in rec.items() if k!="output"})
    report["attempts"].append(rec)
    atomic_report(output,report)
    start=monotonic()
    category="transport"
    dto=None
    try:
        raw=send(wire)
        category="provider_parse"
        obj=v02.decode(raw,"PROVIDER")
        diag=v02.diagnostic(obj)
        rec.update(diag)
        category="usage"
        usage=obj.get("usage")
        require(isinstance(usage,dict),"UNKNOWN_USAGE")
        i,o=usage.get("input_tokens"),usage.get("output_tokens")
        require(type(i) is int and i>=0 and type(o) is int and o>=0,"UNKNOWN_USAGE")
        cost=MODEL.cost(i,o)
        rec.update(input_tokens=i,output_tokens=o,cost_rub=str(cost))
        report["observed_usage_estimate_rub"]=str(observed+cost)
        report["combined_usage_estimate_rub"]=str(PRIOR+observed+cost)
        require(i<=estimate(wire) and o<=MAX_OUTPUT_TOKENS and PRIOR+observed+cost<=BUDGET
                and cost<=reserve,"USAGE_OVER_ESTIMATE")
        category="output_parse"
        dto=v02.output_body(obj,diag)
        category="schema_or_guard"
        body=assemble(stage,dto,scope,concept)
        rec["output"]=body
        rec["status"]="OK" if body["status"]=="ok" else body["status"].upper()
        category="model_result"
        if critical(stage,body):
            raise Rejected("CRITICAL_FINDING")
        require(body["status"]=="ok","MODEL_NON_OK")
    except subprocess.TimeoutExpired:
        rec.update(error="TIMEOUT",status="STOPPED",error_category="transport")
    except SchemaRejected as e:
        rec.update(error=str(e),status="STOPPED",error_category=category,schema_diagnostics=e.details)
        save_quarantine(stage,category,dto,rec,output)
    except Rejected as e:
        rec.update(error=str(e),status="STOPPED",error_category=category)
        save_quarantine(stage,category,dto,rec,output)
    except (Exception,KeyboardInterrupt) as e:
        rec.update(error="INTERRUPTED" if isinstance(e,KeyboardInterrupt) else "UNEXPECTED_ERROR",
                   status="STOPPED",error_category=category)
    finally:
        rec["latency_ms"]=round((monotonic()-start)*1000,3)
        if rec["cost_rub"] is None:
            report["usage_estimate_complete"]=False
        write_new(ledger/f"{n:02d}-result.json",{k:v for k,v in rec.items() if k!="output"})
        atomic_report(output,report)
    return rec


def run(packets,ps,folder,ledger,output,send):
    pre=preflight(packets,ps)
    require(not output.exists() and not output.with_name(output.name+".tmp").exists() and not quarantine_path(output).exists(),"OUTPUT_EXISTS")
    ledger.parent.mkdir(parents=True,exist_ok=True)
    ledger.mkdir(exist_ok=False)
    report={"dataset":LABEL,"decision":"D91","status":"RUNNING","model":MODEL.model_id,
            "model_version":"alias-unpinned","tariff_ref":old.TARIFF_REF,"preflight":pre,
            "observed_usage_estimate_rub":"0","prior_d88_d90_usage_estimate_rub":str(PRIOR),
            "combined_usage_estimate_rub":str(PRIOR),"usage_estimate_complete":True,
            "actual_billing_rub":None,"attempts":[],"pairs":[],"stop_reason":None}
    write_new(ledger/"run-reserved.json",{"decision":"D91","packet_blobs":{PAIR:old.PACKET_BLOBS[PAIR]},"preflight":pre})
    write_new(output,report)
    try:
        for p in packets:
            scope=scoped_payload(p)
            pair={"project_id":scope["participants"][1]["project_id"],
                  "ideation_attempt":None,"validation_attempts":[]}
            report["pairs"].append(pair)
            g=attempt("ideation",scope,None,ps,folder,ledger,report,output,send)
            pair["ideation_attempt"]=g["attempt"]
            atomic_report(output,report)
            if g["error"]:
                raise Rejected(g["error"])
            for c in g["output"]["result"]["concepts"]:
                v=attempt("validation",scope,c,ps,folder,ledger,report,output,send)
                pair["validation_attempts"].append(v["attempt"])
                atomic_report(output,report)
                if v["error"]:
                    raise Rejected(v["error"])
        report["status"]="COMPLETED_DEV_REVIEW"
    except Rejected as e:
        report.update(status="STOPPED",stop_reason=str(e))
    except KeyboardInterrupt:
        report.update(status="STOPPED",stop_reason="INTERRUPTED")
    except Exception:
        report.update(status="STOPPED",stop_reason="LOCAL_IO_OR_RUNTIME_ERROR")
    finally:
        atomic_report(output,report)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight",action="store_true")
    mode.add_argument("--live",action="store_true")
    p.add_argument("--confirm-rub-tariff",action="store_true")
    p.add_argument("--accept-estimate-risk",action="store_true")
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    try:
        packets=load_packets()
        ps=prompts()
        pre=preflight(packets,ps)
        if args.preflight:
            print(json.dumps(pre,ensure_ascii=False,indent=2))
            return 0
        require(args.confirm_rub_tariff and args.accept_estimate_risk,"CONFIRM_REQUIRED")
        require(args.output is not None,"OUTPUT_REQUIRED")
        folder=os.environ.get("YANDEX_FOLDER_ID","")
        key=os.environ.get("YANDEX_API_KEY","")
        require(bool(key.strip()) and bool(folder.strip()),"CREDENTIALS_MISSING")
        request_payload(MODEL,folder,"preflight","{}")
        r=run(packets,ps,folder,PAYER_JOURNAL,args.output,transport)
        print(json.dumps({k:r[k] for k in ("status","observed_usage_estimate_rub",
                          "combined_usage_estimate_rub","usage_estimate_complete","stop_reason")}
                         | {"attempts_reserved":len(r["attempts"]),"actual_billing":"unverified"}))
        return 0 if r["status"]=="COMPLETED_DEV_REVIEW" else 2
    except Rejected as e:
        print("BLOCKED:",str(e))
    except FileExistsError:
        print("BLOCKED: RUN_OR_OUTPUT_ALREADY_RESERVED")
    except (OSError,ValueError,KeyError,TypeError):
        print("BLOCKED: PREFLIGHT_OR_IO_ERROR")
    return 2


if __name__=="__main__":
    raise SystemExit(main())

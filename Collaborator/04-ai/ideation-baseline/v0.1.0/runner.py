"""Offline AI-04 chain. Contract check ≠ factual/semantic evaluation."""
from copy import deepcopy
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
from uuid import uuid4
from jsonschema.exceptions import ValidationError
from llm_adapter import ModelAdapter, ModelConfig, ReplayTransport

ROOT=Path(__file__).resolve().parent
CONTRACT=ROOT.parent.parent/"contracts"/"v0.2.0"
spec=importlib.util.spec_from_file_location("ai02_contract_v020",CONTRACT/"validate.py")
contract=importlib.util.module_from_spec(spec); spec.loader.exec_module(contract)
ALGORITHM="ideation-baseline-v0.1.0"
BODY={"status","result","evidence","assumptions","warnings","errors"}
# Explicit diagnostic allowlists: never emit validation values or exception text.
DIAGNOSTIC_RULES={"OUTPUT_KEYS","OUTPUT_SCOPE","RESOURCE_SCOPE","FINDING_SCOPE",
    "FINDING_EVIDENCE_SCOPE","FINDING_CONSTRAINT_SCOPE","CONCEPT_ID","CONCEPT_SCOPE",
    "CONCEPT_BENEFITS","CONCEPT_CONTRIBUTIONS","RESOURCE_REF","AVAILABILITY_INVENTED",
    "AVAILABILITY_UNVERIFIED","OUTPUT_EVIDENCE_LINK","INADMISSIBLE_FACT",
    "VALIDATION_REJECT","VALIDATION_UNSUPPORTED","CRITICAL_OUTPUT","MISSING_INTENT"}
DIAGNOSTIC_VALIDATORS={"type","required","additionalProperties","enum","const","oneOf",
    "anyOf","allOf","not","pattern","minItems","maxItems","uniqueItems","minLength",
    "maxLength","minimum","maximum","format","if","dependentRequired"}

class InputRejected(ValueError):
    pass

def canonical(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)

def issue(code):
    return {"code":code,"message":code,"severity":"warning","object_refs":[]}

def envelope(req,body):
    return {**{k:deepcopy(req[k]) for k in ("component","run_id","version")},
            "message_type":"response",**deepcopy(body)}

def nonok(req,status,code):
    return envelope(req,{"status":status,"result":None,"evidence":[],"assumptions":[],
                         "warnings":[issue(code)] if status=="needs_input" else [],
                         "errors":[issue(code)] if status=="error" else []})

def request(previous, component, inputs):
    v=deepcopy(previous["version"])
    # Mock outputs are deterministic fixture replay, not LLM-generated.
    v.update(algorithm_version=ALGORITHM,execution_mode="deterministic",
             model_id=None,model_version=None,prompt_version=None)
    return {"component":component,"run_id":str(uuid4()),"version":v,
            "message_type":"request","input":deepcopy(inputs)}

def scope_data(ctx,pids,mode):
    evidence={x["evidence_id"]:x for x in ctx["evidence"]}
    claims=[x for x in ctx["claims"] if x["project_id"] in pids and contract.usable(x,evidence,mode)]
    ids={x["claim_id"] for x in claims}
    ev=[x for x in ctx["evidence"] if x["claim_id"] in ids and x["relation"]=="supports" and x["checked_at"]]
    sources={x["source_id"] for x in ev}
    decl={k:[x for x in ctx[k] if x["project_id"] in pids] for k in ("intents","interests","preferences","constraints")}
    sources.update(x["source_ref"] for xs in decl.values() for x in xs if x.get("source_ref"))
    return {"participant_ids":list(pids),"claims":claims,"evidence":ev,
            "sources":[x for x in ctx["sources"] if x["source_id"] in sources],**decl}

def enforce_scope(response, scoped):
    allowed_e={x["evidence_id"] for x in scoped["evidence"]}
    allowed_c={x["claim_id"] for x in scoped["claims"]}
    if not set(response["evidence"])<=allowed_e:
        raise ValueError("OUTPUT_SCOPE")
    if response["status"]!="ok":
        return
    if response["component"]=="ideation":
        for co in response["result"]["concepts"]:
            if not all(r["claim_id"] in allowed_c for r in co["required_resources"]):
                raise ValueError("RESOURCE_SCOPE")
    else:
        for f in response["result"]["findings"]:
            if not set(f["claim_refs"])<=allowed_c or not set(f["evidence_refs"])<=allowed_e:
                raise ValueError("FINDING_SCOPE")

def call_stage(req, prior, adapter, scoped, payload):
    # A valid non-ok probe checks the full request and prior before any transport.
    contract.validate_exchange(req,nonok(req,"needs_input","PREFLIGHT"),prior)
    prompt=(ROOT/"prompts"/(req["component"]+"-v0.1.0.md")).read_text(encoding="utf-8")
    digest=sha256(prompt.encode()).hexdigest()
    data=canonical(payload)
    raw,log=adapter.call(prompt,data,run_id=req["run_id"],component=req["component"],prompt_version="v0.1.0:"+digest)
    log["input_sha256"]=sha256(data.encode()).hexdigest()
    log["snapshot_id"]=req["version"]["input_snapshot_id"]
    log["dataset_mode"]=req["version"]["dataset_mode"]
    if raw is None:
        res=nonok(req,"error",log["error"])
    else:
        try:
            if set(raw)!=BODY:
                raise ValueError("OUTPUT_KEYS")
            res=envelope(req,raw)
            contract.validate_exchange(req,res,prior)
            enforce_scope(res,scoped)
        except (ValidationError,ValueError,KeyError,TypeError,RecursionError) as exc:
            # Keep the exact gate category without storing untrusted provider
            # texts, raw JSON or error messages containing input values.
            if isinstance(exc,ValidationError):
                rule=exc.validator
                log["contract_diagnostic"]={"kind":"schema","validator":rule if isinstance(rule,str) and rule in DIAGNOSTIC_VALIDATORS else "unknown"}
            elif isinstance(exc,ValueError) and str(exc) in DIAGNOSTIC_RULES:
                log["contract_diagnostic"]={"kind":"rule","code":str(exc)}
            else:
                log["contract_diagnostic"]={"kind":"structure","code":type(exc).__name__}
            log["error"]="OUTPUT_CONTRACT"
            res=nonok(req,"error","OUTPUT_CONTRACT")
    contract.validate_exchange(req,res,prior)
    return res,log

def run_chain(matching, candidate_id, mode, ideation_adapter, validation_adapter):
    """Trusted caller supplies prior exchange. This is not authentication.
    Do not pass a D74 hybrid overlay; only a genuine AI-02 exchange."""
    if type(ideation_adapter) is not ModelAdapter or type(validation_adapter) is not ModelAdapter:
        raise InputRejected("OFFLINE_ADAPTER_REQUIRED")
    try:
        mr,ms=deepcopy(matching)
        contract.validate_exchange(mr,ms)
        if mr["component"]!="matching" or ms["status"]!="ok":
            raise ValueError("MATCHING_NOT_OK")
        if mr["version"]["dataset_mode"] not in ("synthetic","real"):
            raise ValueError("HYBRID_NOT_ADMITTED")
        if mode not in ("exploration","intent_based"):
            raise ValueError("MODE")
        a=ms["result"]["requester_id"]
        cand=next((x for x in ms["result"]["candidates"] if x["project_id"]==candidate_id),None)
        if cand is None or not cand["basis"]["fact_refs"]:
            raise ValueError("CANDIDATE_NOT_ADMITTED")
        ctx=mr["input"]["context"]; pids=[a,candidate_id]
        ir=request(mr,"ideation",{"context":ctx,"participant_ids":pids,"matching_run_id":mr["run_id"],"mode":mode})
        prior=[[mr,ms]]
        contract.validate_exchange(ir,nonok(ir,"needs_input","PREFLIGHT"),prior)
        scoped=scope_data(ctx,pids,ir["version"]["dataset_mode"])
    except (ValidationError,ValueError,TypeError,KeyError,IndexError,AttributeError,RecursionError):
        raise InputRejected("MATCHING_OR_INPUT_REJECTED") from None
    result={"purpose":"dev/self_check","execution":"mock","matching_run_id":mr["run_id"],
            "candidate_id":candidate_id,"ideation":None,"validations":[],"usage":[]}
    if mode=="intent_based" and not all(any(t["project_id"]==p and t["state"]=="declared" for t in scoped["intents"]) for p in pids):
        res=nonok(ir,"needs_input","MISSING_DECLARED_INTENTS")
        contract.validate_exchange(ir,res,prior)
        result["ideation"]=[ir,res]
        return result
    payload={"mode":mode,"dataset_mode":ir["version"]["dataset_mode"],"candidate":cand,"pair":scoped}
    res,log=call_stage(ir,prior,ideation_adapter,scoped,payload)
    result["ideation"]=[ir,res]; result["usage"].append(log)
    if res["status"]!="ok":
        return result
    for co in res["result"]["concepts"]:
        vr=request(ir,"validation",{"context":ctx,"concept":co,"ideation_run_id":ir["run_id"]})
        vs,log=call_stage(vr,[*prior,[ir,res]],validation_adapter,scoped,
                           {**payload,"concept":co})
        result["validations"].append([vr,vs]); result["usage"].append(log)
    return result

def replay_body(response):
    return {k:deepcopy(response[k]) for k in BODY}

def demo():
    x=json.loads((CONTRACT/"examples.json").read_text())
    cfg=ModelConfig("mock","fixture-replay","v1")
    return run_chain(x["matching"],"SYN-B","exploration",
                     ModelAdapter(cfg,ReplayTransport([replay_body(x["ideation"][1])])),
                     ModelAdapter(cfg,ReplayTransport([replay_body(x["validation"][1])])))

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description="Run offline synthetic fixture; no external calls.")
    p.add_argument("output",type=Path)
    args=p.parse_args()
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(demo(),f,ensure_ascii=False,indent=2,allow_nan=False); f.write("\n")

"""D89: one isolated dev review, no retry, no AI-02 exchange."""
import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
from time import monotonic
from uuid import uuid4

import live_review as old
from live_review import (Rejected, require, canonical, digest, jsonbytes,
                         load_packets, request_payload, estimate, transport,
                         write_new, atomic_report, strict_json, critical)

MODEL = old.MODEL
ROOT = old.ROOT
LABEL = "D89_HYBRID_DEV_ONLY_NOT_AI02"
PAYER_JOURNAL = Path.home()/".collaborator"/"d89-ideation-review-v01"
BUDGET = Decimal("50")
PRIOR = Decimal("1.6962")  # D88 usage estimate; not actual billing
MAX_ATTEMPTS = 6
MAX_OUTPUT_TOKENS = 6000
MAX_WIRE_BYTES = old.MAX_WIRE_BYTES
PROMPT_DIGESTS = {'ideation': '1738d7a3c297b8248c6488d493e7bf9aa57ab529062cdba2575afca36bfe3e16', 'validation': 'd48c52ff9b12988cc1188013b24ce62853395b2e2e4f618b888dd37697f27383'}
STATUS = {"completed", "incomplete", "failed", "cancelled", "queued", "in_progress"}
REASON = {"max_output_tokens", "content_filter"}
MISSING = "unknown"


def prompts():
    return {k:(ROOT/(k+"-dev-v0.2.md")).read_text(encoding="utf-8")
            for k in ("ideation", "validation")}


def scoped_payload(packet):
    return {**old.scoped_payload(packet), "dataset":LABEL}


def payload(stage, scope, prompt, folder, concept=None):
    data = scope if concept is None else {**scope, "concept":concept}
    return {**request_payload(MODEL, folder, prompt, canonical(data)),
            "max_output_tokens":MAX_OUTPUT_TOKENS}


def projected(wire):
    require(jsonbytes(wire)<=MAX_WIRE_BYTES, "WIRE_SIZE")
    return MODEL.cost(estimate(wire), MAX_OUTPUT_TOKENS)


def preflight(packets, ps):
    require({k:digest(v) for k,v in ps.items()}==PROMPT_DIGESTS,"PROMPT_HASH")
    require([p["participants"][1]["project_id"] for p in packets]==list(old.PAIR_ORDER),"PAIR_ORDER")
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
            "budget_target_rub":str(BUDGET),"prior_d88_usage_estimate_rub":str(PRIOR),
            "sum_local_worst_estimate_rub":str(worst),
            "combined_local_worst_estimate_rub":str(PRIOR+worst),"pair_estimates":pairs,
            "provider_hard_cap":False,"actual_billing":"unverified","external_calls":0,
            "prompt_sha256":PROMPT_DIGESTS}


def enum(value, allowed):
    return value if isinstance(value,str) and value in allowed else MISSING


def diagnostic(obj):
    status=enum(obj.get("status"),STATUS)
    details=obj.get("incomplete_details")
    reason=enum(details.get("reason"),REASON) if isinstance(details,dict) else None
    usage=obj.get("usage")
    usage=usage if isinstance(usage,dict) else {}
    tokens=usage.get("output_tokens_details")
    reasoning=tokens.get("reasoning_tokens") if isinstance(tokens,dict) else None
    o=usage.get("output_tokens")
    if type(reasoning) is not int or type(o) is not int or not 0<=reasoning<=o:
        reasoning=None
    return {"provider_status":status,"incomplete_reason":reason,"reasoning_tokens":reasoning}


def decode(raw, stage):
    try:
        obj=strict_json(raw)
    except (ValueError,TypeError,RecursionError):
        raise Rejected(stage+"_MALFORMED_JSON") from None
    require(isinstance(obj,dict),stage+"_NOT_OBJECT")
    return obj


def output_body(obj, diag):
    if diag["provider_status"]=="incomplete":
        raise Rejected("INCOMPLETE_MAX_OUTPUT" if diag["incomplete_reason"]=="max_output_tokens"
                       else "INCOMPLETE_RESPONSE")
    require(diag["provider_status"]=="completed","PROVIDER_STATUS")
    items=obj.get("output")
    require(isinstance(items,list),"OUTPUT_STRUCTURE")
    parts=[]
    for item in items:
        require(isinstance(item,dict),"OUTPUT_STRUCTURE")
        if item.get("type")=="reasoning":
            continue
        require(item.get("type")=="message" and item.get("role")=="assistant","UNEXPECTED_OUTPUT")
        require(isinstance(item.get("content"),list),"OUTPUT_STRUCTURE")
        for part in item["content"]:
            require(isinstance(part,dict),"OUTPUT_STRUCTURE")
            require(part.get("type")!="refusal","PROVIDER_REFUSAL")
            require(part.get("type")=="output_text" and isinstance(part.get("text"),str),"UNEXPECTED_CONTENT")
            parts.append(part["text"])
    require(bool(parts),"EMPTY_OUTPUT")
    raw="".join(parts)
    require(len(raw.encode("utf-8"))<=old.MAX_OUTPUT_BYTES,"OUTPUT_SIZE")
    return decode(raw,"OUTPUT")


def verify_body(stage,body,scope,concept=None):
    old.verify_body(stage,body,scope,concept)
    if stage=="ideation" and body["status"]=="ok":
        require(len(body["result"]["concepts"])<=1,"CONCEPT_LIMIT")
        require(body["result"]["concepts"] or body["assumptions"],"EMPTY_IDEATION_REASON")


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
         "error_category":None,"output":None,"error":None}
    write_new(ledger/f"{n:02d}-reserved.json",{k:v for k,v in rec.items() if k!="output"})
    report["attempts"].append(rec)
    atomic_report(output,report)
    start=monotonic()
    category="transport"
    try:
        raw=send(wire)
        category="provider_parse"
        obj=decode(raw,"PROVIDER")
        diag=diagnostic(obj)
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
        body=output_body(obj,diag)
        category="schema_or_guard"
        verify_body(stage,body,scope,concept)
        rec["output"]=body
        rec["status"]="OK" if body["status"]=="ok" else body["status"].upper()
        category="model_result"
        if critical(stage,body):
            raise Rejected("CRITICAL_FINDING")
        require(body["status"]=="ok","MODEL_NON_OK")
    except subprocess.TimeoutExpired:
        rec.update(error="TIMEOUT",status="STOPPED",error_category="transport")
    except Rejected as e:
        rec.update(error=str(e),status="STOPPED",error_category=category)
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
    require(not output.exists() and not output.with_name(output.name+".tmp").exists(),"OUTPUT_EXISTS")
    ledger.parent.mkdir(parents=True,exist_ok=True)
    ledger.mkdir(exist_ok=False)
    report={"dataset":LABEL,"decision":"D89","status":"RUNNING","model":MODEL.model_id,
            "model_version":"alias-unpinned","tariff_ref":old.TARIFF_REF,"preflight":pre,
            "observed_usage_estimate_rub":"0","prior_d88_usage_estimate_rub":str(PRIOR),
            "combined_usage_estimate_rub":str(PRIOR),"usage_estimate_complete":True,
            "actual_billing_rub":None,"attempts":[],"pairs":[],"stop_reason":None}
    write_new(ledger/"run-reserved.json",{"decision":"D89","packet_blobs":old.PACKET_BLOBS,"preflight":pre})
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

"""D88 isolated hybrid-dev Ideation/Validation pilot. NEVER an AI-02 exchange."""
import argparse
from copy import deepcopy
from decimal import Decimal
from hashlib import sha1,sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic
from uuid import uuid4

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/"v0.1.0"
CONTRACT=ROOT.parent.parent/"contracts"/"v0.2.0"
sys.path.insert(0,str(BASE))
from llm_adapter import strict_json
from yandex_adapter import MODELS,MAX_OUTPUT_TOKENS,request_payload,parse_response
from yandex_smoke import transport,write_new,estimate

MODEL=MODELS[0]
PAIR_ORDER=("COL-0472","COL-0001","COL-0005")
PACKET_BLOBS={"COL-0472":"9f764d6e178a9656bc33eea023d8a85290fcf824","COL-0001":"1ec5205c10d1152bb13f81ed19ee1d456317a969","COL-0005":"0900375d04d937c7705a64bfadf6942fcc8a375a"}
BUDGET=Decimal("50")
MAX_ATTEMPTS=9
MAX_WIRE_BYTES=40000
MAX_CONCEPT_BYTES=6000
MAX_OUTPUT_BYTES=24000
TARIFF_REF="https://aistudio.yandex.ru/ru/docs/ai-studio/pricing (2027-01-02)"
LABEL="D88_HYBRID_DEV_ONLY_NOT_AI02"
PAYER_JOURNAL=Path.home()/".collaborator"/"d88-ideation-review-v01"
BODY={"status","result","evidence","assumptions","warnings","errors"}
PROMPT_DIGESTS={"ideation":"49e5d8b754b430784b0499b28f97d78f9fe4e5c234c98208a627d133ee73f104","validation":"4baf95f49a8d8cd0b8a831e84a9ec70da243e30be274ef7aaac756c8b57aa39d"}
SCHEMA_BLOBS={"common":"6755dfe20d8eff294c0cc30c72731190a9ea611e","ideation":"acc068435797a8472fe90f65270e89b0a29eecbe","validation":"6a55c64d6276d717b774f325847b0cffbd3bbb83"}

class Rejected(ValueError):pass
def require(ok,code):
    if not ok:raise Rejected(code)
def canonical(obj):return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
def blob(raw):return sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
def pinned_text(path,expected,code):
    raw=path.read_bytes()
    # Windows Git checkout may convert LF to CRLF. Only normalize that transport change.
    if blob(raw)!=expected:raw=raw.replace(b"\r\n",b"\n")
    require(blob(raw)==expected,code)
    return raw.decode("utf-8")
def digest(text):return sha256(text.encode("utf-8")).hexdigest()
def jsonbytes(x):return len(canonical(x).encode("utf-8"))
def index(xs,k):
    out={x[k]:x for x in xs}
    require(len(out)==len(xs),"DUPLICATE_REF")
    return out
def read_json(path):return strict_json(path.read_text(encoding="utf-8"))

def load_packets(root=ROOT):
    packets=[]
    for pid in PAIR_ORDER:
        p=strict_json(pinned_text(root/(pid+".json"),PACKET_BLOBS[pid],"PACKET_HASH"))
        require(p["status"]=="REVIEW_ONLY_NOT_AI02_EXCHANGE" and p["execution_allowed"] is False and p["dataset_origin"]=="hybrid_dev" and p["ideas"] is None,"PACKET_STATUS")
        require([x["project_id"] for x in p["participants"]]==["COL-0012",pid],"PACKET_PAIR")
        attrs=index(p["admitted_research_attributes"],"attribute_id")
        es=index([x["stored_evidence"] for x in attrs.values()],"evidence_id")
        allowed=set(["COL-0012",pid])
        require(all(x["project_id"] in allowed and x["origin"]=="real_research" and x["admission_tier"] in ("strict","documented") and x["ai02_usable_in_original_snapshot"]==(x["admission_tier"]=="strict") and x["stored_evidence"]["evidence_status"] in ("official_verified","partner_verified") and x["stored_evidence"]["checked_at"] and x["stored_evidence"]["source_url"].startswith(("https://","http://")) for x in attrs.values()),"PACKET_EVIDENCE")
        require(set(p["matching_hypothesis"]["basis_ids"])<=set(attrs),"PACKET_BASIS")
        require(not set(x["attribute_id"] for x in p["excluded_attributes_audit"])&set(attrs),"PACKET_EXCLUDED")
        require({x["project_id"] for x in p["synthetic_intents"]}==allowed and all(x["origin"]=="synthetic" and all(d["origin"]=="synthetic" and d["kind"] in ("goal","format") for d in x["declarations"]) for x in p["synthetic_intents"]),"PACKET_ORIGIN")
        packets.append(p)
    return packets

def scoped_payload(packet):
    # No audit/excluded records or unverified profile description sent.
    attrs=[]
    for x in packet["admitted_research_attributes"]:
        e=x["stored_evidence"]
        attrs.append({"attribute_id":x["attribute_id"],"project_id":x["project_id"],"kind":x["kind"],"code":x["code"],"label":x["label"],
                      "source_claim":x["original_text"],"assurance":x["admission_tier"],"origin":"real_research",
                      "evidence_id":e["evidence_id"],"source_url":e["source_url"],"checked_at":e["checked_at"],"stored_status":e["evidence_status"],
                      "limitations":e["limitations"],"partner_availability":x["partner_availability"],"conditions":x["reported_conditions"]})
    synthetic=[]
    for x in packet["synthetic_intents"]:
        for d in x["declarations"]:
            synthetic.append({"ref_id":"SYN-"+x["project_id"]+"-"+d["kind"]+"-"+d["code"],"project_id":x["project_id"],"kind":d["kind"],"code":d["code"],"label_ru":d["label_ru"],"origin":"synthetic"})
    index(synthetic,"ref_id")
    return {"dataset":LABEL,"participants":[{"project_id":x["project_id"],"name":x["project_name"]} for x in packet["participants"]],
            "research_attributes":attrs,"synthetic_declarations":synthetic,"matching_hypothesis":packet["matching_hypothesis"],
            "constraints_note":packet["constraints_note"]}

def body_validator(stage):
    # Reuse only the approved response BODY structural vocabulary, not lineage or envelopes.
    common=strict_json(pinned_text(CONTRACT/"common.schema.json",SCHEMA_BLOBS["common"],"SCHEMA_HASH"))
    stage_schema=strict_json(pinned_text(CONTRACT/(stage+".schema.json"),SCHEMA_BLOBS[stage],"SCHEMA_HASH"))
    response=deepcopy(stage_schema["$defs"]["response"])
    envelope={"run_id","component","version","message_type"}
    for k in envelope:response["properties"].pop(k)
    response["required"]=[k for k in response["required"] if k not in envelope]
    if stage=="ideation":
        for x in response["properties"]["result"]["anyOf"]:
            if x.get("type")=="object":x["properties"]["concepts"]["maxItems"]=2
        response["allOf"][0]["then"]["properties"]["result"]["properties"]["concepts"]["maxItems"]=2
    registry=Registry().with_resource(common["$id"],Resource.from_contents(common))
    return Draft202012Validator(response,registry=registry)
VALIDATORS={k:body_validator(k) for k in ("ideation","validation")}

def verify_body(stage,body,scope,concept=None,*,concept_size_limit=MAX_CONCEPT_BYTES):
    require(isinstance(body,dict) and set(body)==BODY and jsonbytes(body)<=MAX_OUTPUT_BYTES,"OUTPUT_KEYS_OR_SIZE")
    require(VALIDATORS[stage].is_valid(body),"OUTPUT_SCHEMA")
    attrs=index(scope["research_attributes"],"attribute_id")
    evid={x["evidence_id"]:x["attribute_id"] for x in attrs.values()}
    decl=index(scope["synthetic_declarations"],"ref_id")
    pids={p["project_id"] for p in scope["participants"]}
    evidence=set(body["evidence"]);require(evidence<=set(evid),"EVIDENCE_SCOPE")
    known=set(attrs)|set(evid)|set(decl)|pids
    if stage=="validation" and concept:known.add(concept["concept_id"])
    if stage=="ideation" and body["status"]=="ok":known.update(x["concept_id"] for x in body["result"]["concepts"])
    require(all(set(x["object_refs"])<=known for x in body["warnings"]+body["errors"]),"ISSUE_SCOPE")
    if body["status"]!="ok":return
    def basis(b,need_both=False):
        ids=set(b["fact_refs"])
        require(ids<=set(attrs),"ATTRIBUTE_SCOPE")
        require(all(attrs[x]["evidence_id"] in evidence for x in ids),"EVIDENCE_LINK")
        if need_both:require({attrs[x]["project_id"] for x in ids}==pids,"BILATERAL_BASIS")
        require(set(b["intent_refs"])<={k for k,v in decl.items() if v["kind"]=="goal"} and set(b["preference_refs"])<={k for k,v in decl.items() if v["kind"]=="format"},"SYNTHETIC_REF_SCOPE")
        require(not b["constraint_refs"] and not b["interest_refs"],"INVENTED_DECLARATION")
    if stage=="ideation":
        cs=body["result"]["concepts"];index(cs,"concept_id")
        require(len({c["title"].casefold().strip() for c in cs})==len(cs) and len({c["description"].casefold().strip() for c in cs})==len(cs),"DUPLICATE_CONCEPT")
        for c in cs:
            require(concept_size_limit in (MAX_CONCEPT_BYTES, MAX_OUTPUT_BYTES),"CONCEPT_SIZE_POLICY")
            require(jsonbytes(c)<=concept_size_limit,"CONCEPT_SIZE")
            require(set(c["participant_ids"])==pids and all({x["project_id"] for x in c[k]}==pids for k in ("benefits","contributions")),"CONCEPT_SCOPE")
            require(c["basis"]["hypotheses"] and c["basis"]["unknowns"],"HYPOTHESES_AND_UNKNOWNS")
            basis(c["basis"],True)
            res=index(c["required_resources"],"claim_id")
            for k,r in res.items():
                require(k in attrs and attrs[k]["kind"]=="resource" and k in c["basis"]["fact_refs"],"RESOURCE_SCOPE")
                require(r["availability"]==attrs[k]["partner_availability"] and r["availability"]!="confirmed","AVAILABILITY_INVENTED")
    else:
        require(concept is not None,"VALIDATION_INPUT")
        r=body["result"];require(r["concept_id"]==concept["concept_id"],"CONCEPT_ID");basis(r["basis"])
        for f in r["findings"]:
            require(set(f["claim_refs"])<=set(attrs) and set(f["evidence_refs"])<=set(evid) and not f["constraint_refs"],"FINDING_SCOPE")
            require(all(evid[e] in f["claim_refs"] for e in f["evidence_refs"]),"FINDING_LINK")
        critical=any(f["severity"]=="critical" or f["type"] in ("constraint_violation","fabricated_consent") for f in r["findings"]) or any(w["severity"]=="critical" for w in body["warnings"])
        unavailable=any(x["material"] and x["availability"]=="unavailable" for x in concept["required_resources"])
        unknown=any(x["material"] and x["availability"]=="not_confirmed" for x in concept["required_resources"])
        require(not (critical or unavailable) or r["verdict"]=="reject","VALIDATION_REJECT")
        require(not (unknown or any(f["type"] in ("unsupported","unknown_availability") for f in r["findings"])) or r["verdict"]!="pass","MATERIAL_UNKNOWN_OR_UNSUPPORTED")
def critical(stage,body):
    return any(x["severity"]=="critical" for x in body["warnings"]+body["errors"]) or (stage=="validation" and body["status"]=="ok" and any(x["severity"]=="critical" or x["type"] in ("constraint_violation","fabricated_consent") for x in body["result"]["findings"]))

def prompts():
    return {k:(ROOT/(k+"-dev-v0.1.md")).read_text(encoding="utf-8") for k in ("ideation","validation")}
def payload(stage,scope,prompt,folder,concept=None):
    data=scope if concept is None else {**scope,"concept":concept}
    return request_payload(MODEL,folder,prompt,canonical(data))
def projected(wire):
    require(jsonbytes(wire)<=MAX_WIRE_BYTES,"WIRE_SIZE")
    return MODEL.cost(estimate(wire),MAX_OUTPUT_TOKENS)

def preflight(packets,ps):
    require({k:digest(v) for k,v in ps.items()}==PROMPT_DIGESTS,"PROMPT_HASH")
    require(MODEL.model_id=="qwen4-35b-a3b" and MODEL.input_rate==Decimal("0.10") and MODEL.output_rate==Decimal("0.30") and MAX_OUTPUT_TOKENS==4000,"MODEL_CONFIG")
    # Budget bound is a local heuristic, NOT a provider-enforced billed input ceiling.
    worst=MODEL.cost(MAX_WIRE_BYTES+1024,MAX_OUTPUT_TOKENS)*MAX_ATTEMPTS
    require(worst<=BUDGET,"PLAN_BUDGET")
    pairs=[]
    for p in packets:
        s=scoped_payload(p);folder="X"*128 # max admitted identifier length
        g=payload("ideation",s,ps["ideation"],folder)
        # JSON-escaping bound: each permitted concept byte can grow by at most 2
        # in the already-serialized input string; allow small framing overhead.
        v=payload("validation",s,ps["validation"],folder,concept={})
        vb=jsonbytes(v)+2*MAX_CONCEPT_BYTES+32
        require(jsonbytes(g)<=MAX_WIRE_BYTES and vb<=MAX_WIRE_BYTES,"PLAN_INPUT_SIZE")
        pairs.append({"project_id":s["participants"][1]["project_id"],"ideation_wire_bytes":jsonbytes(g),"validation_wire_upper_bytes":vb,
                      "projected_pair_rub":str(projected(g)+2*MODEL.cost(vb+1024,MAX_OUTPUT_TOKENS)),
                      "attribute_count":len(s["research_attributes"]),"synthetic_declaration_count":len(s["synthetic_declarations"])})
    return {"status":"PREFLIGHT_OK","dataset":LABEL,"model":MODEL.model_id,"max_attempts":MAX_ATTEMPTS,"max_output_tokens":MAX_OUTPUT_TOKENS,
            "budget_target_rub":str(BUDGET),"sum_local_worst_estimate_rub":str(worst),"pair_estimates":pairs,
            "provider_hard_cap":False,"actual_billing":"unverified","external_calls":0,"prompt_sha256":{k:digest(p) for k,p in ps.items()}}

def atomic_report(path,obj):
    temp=path.with_name(path.name+".tmp")
    with temp.open("x",encoding="utf-8") as f:
        f.write(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
    os.replace(temp,path)
def attempt(stage,scope,concept,ps,folder,ledger,report,output,send):
    projected_old=Decimal(report["observed_usage_estimate_rub"])
    wire=payload(stage,scope,ps[stage],folder,concept)
    reserve=projected(wire)
    n=len(report["attempts"])+1
    require(n<=MAX_ATTEMPTS and projected_old+reserve<=BUDGET,"BUDGET_OR_ATTEMPT_LIMIT")
    rec={"attempt":n,"run_id":str(uuid4()),"project_id":scope["participants"][1]["project_id"],"component":stage,
         "concept_id":None if concept is None else concept["concept_id"],"status":"RESERVED","input_sha256":digest(wire["input"]),"prompt_sha256":digest(ps[stage]),
         "estimated_input_tokens":estimate(wire),"reserved_estimate_rub":str(reserve),"input_tokens":None,"output_tokens":None,"cost_rub":None,
         "cost_basis":"uncached usage estimate, not billing","output":None,"error":None}
    write_new(ledger/f"{n:02d}-reserved.json",{k:v for k,v in rec.items() if k!="output"})
    report["attempts"].append(rec);atomic_report(output,report)
    start=monotonic()
    try:
        raw=send(wire)
        obj=strict_json(raw)
        usage=obj.get("usage",{}) if isinstance(obj,dict) else {}
        i,o=usage.get("input_tokens"),usage.get("output_tokens")
        require(type(i) is int and i>=0 and type(o) is int and o>=0,"UNKNOWN_USAGE")
        cost=MODEL.cost(i,o)
        rec.update(input_tokens=i,output_tokens=o,cost_rub=str(cost))
        report["observed_usage_estimate_rub"]=str(projected_old+cost)
        require(i<=estimate(wire) and o<=MAX_OUTPUT_TOKENS and projected_old+cost<=BUDGET and cost<=reserve,"USAGE_OVER_ESTIMATE")
        body,ii,oo=parse_response(raw)
        require((ii,oo)==(i,o),"USAGE_MISMATCH")
        verify_body(stage,body,scope,concept)
        rec["output"]=body
        rec["status"]="OK" if body["status"]=="ok" else body["status"].upper()
        if critical(stage,body):rec["error"]="CRITICAL_FINDING";rec["status"]="STOPPED"
        elif body["status"]!="ok":rec["error"]="MODEL_NON_OK"
    except subprocess.TimeoutExpired:rec["error"]="TIMEOUT";rec["status"]="STOPPED"
    except Rejected as e:rec["error"]=str(e);rec["status"]="STOPPED"
    except (Exception,KeyboardInterrupt) as e:
        # Never persist provider error content, raw responses, credentials, tracebacks.
        rec["error"]="INTERRUPTED" if isinstance(e,KeyboardInterrupt) else "PROVIDER_OR_OUTPUT_ERROR"
        rec["status"]="STOPPED"
    finally:
        rec["latency_ms"]=round((monotonic()-start)*1000,3)
        if rec["cost_rub"] is None:report["usage_estimate_complete"]=False
        write_new(ledger/f"{n:02d}-result.json",{k:v for k,v in rec.items() if k!="output"})
        atomic_report(output,report)
    return rec

def run(packets,ps,folder,ledger,output,send):
    pre=preflight(packets,ps)
    require(not output.exists() and not output.with_name(output.name+".tmp").exists(),"OUTPUT_EXISTS")
    ledger.parent.mkdir(parents=True,exist_ok=True)
    # Atomic single-run lease. No resume/retry flag; all subsequent launches fail closed.
    ledger.mkdir(exist_ok=False)
    report={"dataset":LABEL,"decision":"D88","status":"RUNNING","model":MODEL.model_id,"model_version":"alias-unpinned","tariff_ref":TARIFF_REF,
            "preflight":pre,"observed_usage_estimate_rub":"0","usage_estimate_complete":True,"actual_billing_rub":None,"attempts":[],"pairs":[],"stop_reason":None}
    write_new(ledger/"run-reserved.json",{"decision":"D88","packet_blobs":PACKET_BLOBS,"preflight":pre})
    write_new(output,report)
    try:
        for p in packets:
            scope=scoped_payload(p);pid=scope["participants"][1]["project_id"]
            pair={"project_id":pid,"ideation_attempt":None,"validation_attempts":[]}
            report["pairs"].append(pair)
            g=attempt("ideation",scope,None,ps,folder,ledger,report,output,send)
            pair["ideation_attempt"]=g["attempt"];atomic_report(output,report)
            if g["error"]:raise Rejected(g["error"])
            for c in g["output"]["result"]["concepts"]:
                v=attempt("validation",scope,c,ps,folder,ledger,report,output,send)
                pair["validation_attempts"].append(v["attempt"]);atomic_report(output,report)
                if v["error"]:raise Rejected(v["error"])
        report["status"]="COMPLETED_DEV_REVIEW"
    except Rejected as e:report["status"]="STOPPED";report["stop_reason"]=str(e)
    except KeyboardInterrupt:report["status"]="STOPPED";report["stop_reason"]="INTERRUPTED"
    except Exception:report["status"]="STOPPED";report["stop_reason"]="LOCAL_IO_OR_RUNTIME_ERROR"
    finally:atomic_report(output,report)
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
        packets=load_packets();ps=prompts();result=preflight(packets,ps)
        if args.preflight:
            print(json.dumps(result,ensure_ascii=False,indent=2));return 0
        require(args.confirm_rub_tariff and args.accept_estimate_risk,"CONFIRM_REQUIRED")
        require(args.output is not None,"OUTPUT_REQUIRED")
        folder=os.environ.get("YANDEX_FOLDER_ID","");key=os.environ.get("YANDEX_API_KEY","")
        require(bool(key.strip()) and bool(folder.strip()),"CREDENTIALS_MISSING")
        # Validate folder shape and exact wire preflight before reserving the run.
        request_payload(MODEL,folder,"preflight","{}")
        r=run(packets,ps,folder,PAYER_JOURNAL,args.output,transport)
        print(json.dumps({"status":r["status"],"attempts_reserved":len(r["attempts"]),"observed_usage_estimate_rub":r["observed_usage_estimate_rub"],"usage_estimate_complete":r["usage_estimate_complete"],"stop_reason":r["stop_reason"],"actual_billing":"unverified"},ensure_ascii=False))
        return 0 if r["status"]=="COMPLETED_DEV_REVIEW" else 2
    except Rejected as e:print("BLOCKED:",str(e));return 2
    except FileExistsError:print("BLOCKED: RUN_OR_OUTPUT_ALREADY_RESERVED");return 2
    except (OSError,ValueError,KeyError,TypeError):print("BLOCKED: PREFLIGHT_OR_IO_ERROR");return 2
if __name__=="__main__":raise SystemExit(main())

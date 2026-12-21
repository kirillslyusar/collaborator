"""D80 single first planned Qwen validation smoke; no retries or automatic continuation."""
import argparse
from copy import deepcopy
from decimal import Decimal
from hashlib import sha256
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic
from uuid import uuid4

from llm_adapter import strict_json
from runner import ROOT, canonical, call_stage, scope_data
from run_model_comparison import plan
from yandex_adapter import (MODELS, MAX_OUTPUT_TOKENS, MAX_RESPONSE_BYTES,
                            TIMEOUT_SECONDS, TARIFF_REF, request_payload, parse_response)

TARGET = Decimal("100")
CEILING = Decimal("300")
MODEL = MODELS[0]
CASE = "ID2-07"

def write_new(path, obj):
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())

def http_worker():
    """One HTTPS request, fixed endpoint, no redirects, no SDK retry."""
    payload = sys.stdin.buffer.read(100_001)
    if len(payload) > 100_000:
        raise ValueError("INPUT_SIZE")
    key = os.environ["YANDEX_API_KEY"]
    conn = http.client.HTTPSConnection("ai.api.cloud.yandex.net", timeout=TIMEOUT_SECONDS)
    try:
        conn.request("POST", "/v1/responses", body=payload,
                     headers={"Authorization":"Api-Key "+key, "Content-Type":"application/json",
                              "Accept":"application/json"})
        response = conn.getresponse()
        if response.status != 200:
            # Never emit raw error content; billing may be unknown.
            raise ValueError("HTTP_STATUS")
        raw = response.read(MAX_RESPONSE_BYTES+1)
        if len(raw)>MAX_RESPONSE_BYTES:
            raise ValueError("RESPONSE_SIZE")
        sys.stdout.buffer.write(raw)
    finally:
        conn.close()

def transport(payload):
    # Parent wall-clock deadline includes connection, read and worker startup.
    proc = subprocess.run([sys.executable, "-c", "from yandex_smoke import http_worker; http_worker()"],
                          cwd=ROOT, input=canonical(payload).encode(), capture_output=True,
                          timeout=TIMEOUT_SECONDS, check=False)
    if proc.returncode or len(proc.stdout)>MAX_RESPONSE_BYTES:
        raise ValueError("TRANSPORT_ERROR")
    return proc.stdout.decode("utf-8")

def estimate(payload):
    # Conservative heuristic, NOT provider-verified billed-token limit.
    return len(canonical(payload).encode("utf-8")) + 1024

class SmokeAdapter:
    def __init__(self, folder, journal):
        self.folder=folder
        self.journal=journal
        self.attempted=False

    def call(self, system, data, *, run_id, component, prompt_version):
        start=monotonic()
        log={"run_id":run_id,"component":component,"provider":"yandex",
             "model_id":MODEL.model_id,"model_version":"alias-unpinned",
             "prompt_version":prompt_version,"execution":"llm",
             "external_calls":0,"input_tokens":None,"output_tokens":None,
             "cost":None,"cost_basis":None,"currency":"RUB","tariff_ref":TARIFF_REF,
             "error":None}
        try:
            if self.attempted or component!="validation":
                raise ValueError("ONE_ATTEMPT_ONLY")
            payload=request_payload(MODEL,self.folder,system,data)
            n=estimate(payload)
            projected=MODEL.cost(n,MAX_OUTPUT_TOKENS)
            log.update(estimated_input_tokens=n,estimated_cost_rub=str(projected),
                       context_scenario_rub=str(MODEL.upper_cost))
            if projected>TARGET or MODEL.upper_cost>CEILING:
                raise ValueError("BUDGET_PREFLIGHT")
            # Reserve persistently before network; existing journal blocks repeats.
            write_new(self.journal,{"status":"ATTEMPT_RESERVED","case":CASE,
                                   "model":MODEL.model_id,"run_id":run_id,
                                   "reserve_rub":str(MODEL.upper_cost),
                                   "input_sha256":sha256(data.encode()).hexdigest(),
                                   "prompt_version":prompt_version})
            self.attempted=True
            log["external_calls"]=1 # attempted, not necessarily received/billed
            body=transport(payload)
            obj=strict_json(body)
            usage=obj.get("usage",{}) if isinstance(obj,dict) else {}
            i,o=usage.get("input_tokens"),usage.get("output_tokens")
            if all(type(t) is int and t>=0 for t in (i,o)):
                log.update(input_tokens=i,output_tokens=o,
                           cost=str(MODEL.cost(i,o)),cost_basis="uncached_rate_upper_estimate")
                if i>MODEL.context_upper or o>MAX_OUTPUT_TOKENS or MODEL.cost(i,o)>CEILING:
                    log["error"]="USAGE_LIMIT"
                    return None,log
            raw,_,_=parse_response(body)
            return raw,log
        except subprocess.TimeoutExpired:
            log["error"]="TIMEOUT"
        except FileExistsError:
            log["error"]="ATTEMPT_ALREADY_RESERVED"
        except (ValueError,KeyError,TypeError,AttributeError,UnicodeError,RecursionError,OSError):
            log["error"]="PREFLIGHT_OR_TRANSPORT_ERROR"
        finally:
            log["latency_ms"]=round((monotonic()-start)*1000,3)
        return None,log

def smoke(folder, journal):
    # Validate hashes and contracts for all frozen inputs before selecting first fixed case.
    plan()
    x=json.loads((ROOT/"reports"/"id04-dev-v0.1"/(CASE+".json")).read_text(encoding="utf-8"))
    matching=x["matching"]
    ide=x["scripted_ideation_exchange"]
    req=deepcopy(x["critique_requests"][0])
    req["run_id"]=str(uuid4())
    prompt=(ROOT/"prompts"/"validation-v0.1.0.md").read_text(encoding="utf-8")
    req["version"].update(execution_mode="llm",model_id=MODEL.model_id,
                          model_version="alias-unpinned",
                          prompt_version="v0.1.0:"+sha256(prompt.encode()).hexdigest())
    ctx=req["input"]["context"]
    pids=ide[0]["input"]["participant_ids"]
    scoped=scope_data(ctx,pids,"synthetic")
    payload={"mode":"exploration","dataset_mode":"synthetic",
             "candidate":matching[1]["result"]["candidates"][0],
             "pair":scoped,"concept":req["input"]["concept"]}
    res, log=call_stage(req,[matching,ide],SmokeAdapter(folder,journal),scoped,payload)
    return {"purpose":"dev/self_check","case_id":CASE,"input_sha256":x["input_sha256"],
            "exchange":[req,res],"usage":log,"semantic_evaluation":"NOT_EVALUATED",
            "automatic_continuation":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-rub-tariff",action="store_true",
                   help="I verified account currency RUB and current D79 uncached tariff.")
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    # No secret values printed. Output must be new, reserve fixed per local user.
    if not args.confirm_rub_tariff or not os.environ.get("YANDEX_API_KEY") or not os.environ.get("YANDEX_FOLDER_ID"):
        p.error("Confirm RUB tariff and set YANDEX_API_KEY / YANDEX_FOLDER_ID locally.")
    folder=os.environ["YANDEX_FOLDER_ID"]
    request_payload(MODEL,folder,"","")
    journal=Path.home()/".collaborator"/"id04-d80-first-attempt.json"
    journal.parent.mkdir(parents=True,exist_ok=True)
    if journal.exists():
        p.error("Attempt already reserved. Do not retry; reconcile usage with owner.")
    # Reserve output name before any API call; cannot overwrite an existing result.
    with args.output.open("x",encoding="utf-8") as f:
        result=smoke(folder,journal)
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    log=result["usage"]
    print("Attempt:",log["external_calls"],"status:",result["exchange"][1]["status"],
          "error:",log["error"],"cost estimate RUB:",log["cost"])
    return 0 if result["exchange"][1]["status"]=="ok" else 2

if __name__=="__main__":
    raise SystemExit(main())

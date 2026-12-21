"""Local D79 preflight; no paid requests until a verified cap exists."""
import argparse
import json
from pathlib import Path
from hashlib import sha256
from runner import ROOT, canonical, contract, nonok
from yandex_adapter import MODELS, preflight

FIXED=("ID2-07","ID2-08","ID2-12")
GENERATED=("ID2-09","ID2-10")
MANUAL=("ID2-11",)

def plan():
    result=preflight()
    cases=[]
    for cid in (*FIXED,*GENERATED,*MANUAL):
        file=ROOT/"reports"/"id04-dev-v0.1"/(cid+".json")
        x=json.loads(file.read_text(encoding="utf-8"))
        expected=x.pop("input_sha256")
        if sha256(canonical(x).encode()).hexdigest()!=expected or x["case_id"]!=cid or x["dataset_mode"]!="synthetic":
            raise ValueError("FIXTURE_INTEGRITY")
        mr,ms=x["matching"]
        contract.validate_exchange(mr,ms)
        if mr["version"]["dataset_mode"]!="synthetic":
            raise ValueError("DATASET_MODE")
        ir=x["ideation_request"]
        contract.validate_exchange(ir,nonok(ir,"needs_input","PREFLIGHT"),[x["matching"]])
        if cid in FIXED or cid in MANUAL:
            ide=x["scripted_ideation_exchange"]
            contract.validate_exchange(*ide,[x["matching"]])
            for vr in x["critique_requests"]:
                contract.validate_exchange(vr,nonok(vr,"needs_input","PREFLIGHT"),[x["matching"],ide])
        cases.append({"case_id":cid,"input_sha256":expected,
                      "role":"validation" if cid in FIXED else "ideation_and_validation" if cid in GENERATED else "manual",
                      "status":"NOT_EVALUATED"})
    result["cases"]=cases
    result["planned_attempts"]=len(MODELS)*(len(FIXED)+4*len(GENERATED))
    result["prompt_sha256"]={p.name:sha256(p.read_text(encoding="utf-8").encode()).hexdigest() for p in sorted((ROOT/"prompts").glob("*.md"))}
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    result=plan()
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False);f.write("\n")
    print("BLOCKED: no verified billed input cap; 0 external calls")
    return 2

if __name__=="__main__":
    raise SystemExit(main())

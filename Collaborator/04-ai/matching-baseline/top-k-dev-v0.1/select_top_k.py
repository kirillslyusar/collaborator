"""D92 dev-only selection of already-ranked D87 partners. No LLM or real actions."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parent
DATA=ROOT.parent/"ms03-functional-separation-dev-v0.1"/"expanded_exp.json"
PROFILES=ROOT.parents[2]/"02-research"/"data"/"structured-profiles"/"projects.csv"
DATA_BLOB="247b6ef4e9c2079da8d302ed48b2f55c289ad9d8"
PROFILES_BLOB="2f4de8d7485bf831e958f85fcf1bfd0982b501b8"
SOURCE="COL-0012"

def pinned_text(path,expected):
    raw=path.read_bytes()
    def blob(b):return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
    if blob(raw)!=expected:raw=raw.replace(b"\r\n",b"\n")
    if blob(raw)!=expected:raise ValueError("INPUT_BLOB_MISMATCH")
    return raw.decode("utf-8")

def score_valid(x):
    return type(x) in (int,float) and math.isfinite(x) and 0<x<=100

def select(pairs,names,k=3):
    """Keep ranked conditional dev candidates only. No score recalculation, no padding."""
    if type(k) is not int or not 3<=k<=5:raise ValueError("K_RANGE")
    seen=set();eligible=[];excluded=[]
    for p in pairs:
        pid=p["project_id"]
        if pid==SOURCE or pid in seen:raise ValueError("PAIR_ID")
        seen.add(pid)
        if pid not in names:raise ValueError("PROJECT_ID_UNKNOWN")
        s=p.get("rank_score");primary=p.get("primary")
        if s is None:
            excluded.append({"project_id":pid,"reason":"NO_NUMERIC_RANK"});continue
        if not score_valid(s) or not isinstance(primary,dict) or primary.get("rank_score")!=s:
            raise ValueError("INCONSISTENT_RANK")
        if primary.get("blocked") is not False or p.get("reason") is not None:
            excluded.append({"project_id":pid,"reason":"BLOCKED_OR_NOT_ADMITTED"});continue
        matches=[o for o in p["opportunities"] if o["id"]==primary["opportunity_id"]]
        if len(matches)!=1:raise ValueError("OPPORTUNITY_REFERENCE")
        o=matches[0]
        if not score_valid(o.get("functional_a")) or not score_valid(o.get("functional_b")):
            excluded.append({"project_id":pid,"reason":"UNKNOWN_OR_ZERO_FUNCTIONAL"});continue
        eligible.append({"project_id":pid,"project_name":names[pid],"source_rank":p["rank"],
                         "rank_score":s,"rule_id":o["rule_id"],"format_hypothesis":primary["format_id"],
                         "functional_a":o["functional_a"],"functional_b":o["functional_b"],
                         "readiness":p["readiness"],"confirmed_eligible":p["confirmed_eligible"],
                         "generation_allowed":False})
    eligible.sort(key=lambda x:(-x["rank_score"],x["project_id"]))
    selected=eligible[:k]
    return {"dataset":"D92_HYBRID_DEV_ONLY_NOT_AI02","source_project_id":SOURCE,
            "rank_snapshot":"D87_expanded_exp_sensitivity","source_blob":DATA_BLOB,
            "profiles_blob":PROFILES_BLOB,"k":k,"candidate_count":len(pairs),
            "ranked_candidate_count":len(eligible),"excluded":sorted(excluded,key=lambda x:x["project_id"]),
            "selected":selected,"not_selected_ranked_count":len(eligible)-len(selected),
            "confirmed_readiness_count":sum(x["confirmed_eligible"] is True for x in selected),
            "external_llm_calls":0,"actual_generation_allowed":False,
            "tie_policy":"exact_score_desc_then_stable_project_id",
            "cutoff_tie":bool(selected and len(eligible)>k and eligible[k]["rank_score"]==selected[-1]["rank_score"])}

def load():
    d=json.loads(pinned_text(DATA,DATA_BLOB))
    rows=csv.DictReader(io.StringIO(pinned_text(PROFILES,PROFILES_BLOB)))
    names={}
    for r in rows:
        pid=r["project_id"]
        if pid in names:raise ValueError("PROFILE_DUPLICATE")
        names[pid]=r["project_name"]
    if len(d["pairs"])!=18:raise ValueError("D87_SCOPE")
    return d["pairs"],names

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--k",type=int,choices=(3,4,5),default=3)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    pairs,names=load()
    text=json.dumps(select(pairs,names,args.k),ensure_ascii=False,indent=2,allow_nan=False)+"\n"
    if args.output:
        with args.output.open("x",encoding="utf-8",newline="\n") as f:f.write(text)
    else:print(text,end="")

if __name__=="__main__":main()

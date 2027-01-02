"""MS-03 offline product experiment; not Matching Engine v0.2 or AI-02 response."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

SCALE = {"direct": 100, "indirect": 50, "none": 0, "unknown": None}
FUNCTIONAL = {"ENABLES", "COMPLEMENTS"}

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def unique(items, key):
    result = {item[key]: item for item in items}
    if len(result) != len(items):
        raise ValueError("duplicate " + key)
    return result

def blob_sha(path):
    raw = Path(path).read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()

def harmonic(a, b):
    return None if a is None or b is None else (0 if a == 0 or b == 0 else 2*a*b/(a+b))

def score(f, i):
    return None if f is None or i is None else .6*f + .4*i

def intent(declarations, fmt, matrix, categories):
    goals = sorted({d["code"] for d in declarations if d["kind"] == "goal"})
    prefs = sorted({d["code"] for d in declarations if d["kind"] == "format"})
    g = sum(matrix[x][fmt] for x in goals)/len(goals) if goals else None
    p = (100 if any(fmt == x or fmt in categories.get(x, ()) for x in prefs) else 0) if prefs else None
    return {"goal_fit": g, "format_fit": p, "intent_fit": None if g is None or p is None else .4*g+.6*p,
            "goal_cells": {x: matrix[x][fmt] for x in goals}, "preferred_format_ids": prefs}

def gate(fa, fb, confirmed_hard):
    if confirmed_hard: return "excluded_hard"
    if fa == 0 or fb == 0: return "excluded_no_benefit"
    if fa is None or fb is None: return "unknown"
    return "potential_only"

def tests():
    matrix={"goal":{"fmt":100}}; cats={"group":{"fmt"}}
    decl=lambda kind, code: {"kind":kind,"code":code}
    assert intent([decl("goal","goal"),decl("format","group")],"fmt",matrix,cats)["intent_fit"]==100
    assert intent([decl("goal","goal"),decl("format","other")],"fmt",matrix,cats)["intent_fit"]==40
    assert intent([decl("goal","goal")],"fmt",matrix,cats)["intent_fit"] is None
    assert intent([decl("format","fmt")],"fmt",matrix,cats)["intent_fit"] is None
    assert harmonic(100,0)==0 and harmonic(100,None) is None
    assert abs(harmonic(100,92)-95.83333333333333)<1e-9
    assert score(None,100) is None and score(100,0)==60
    assert gate(100,100,True)=="excluded_hard"
    assert gate(0,100,False)=="excluded_no_benefit"
    assert gate(None,100,False)=="unknown"
    assert gate(100,100,False)=="potential_only"

def run(args):
    tests()
    base=load(args.request); ov=load(args.overlay); rel=load(args.relations); old=load(args.old_relations)
    d=load(args.dictionaries); mx=load(args.matrix)
    if blob_sha(args.request)!=ov["base_blob_sha"] or blob_sha(args.projects)!="2f4de8d7485bf831e958f85fcf1bfd0982b501b8":
        raise ValueError("source snapshot mismatch")
    assert base["version"]["dataset_mode"]=="real" and base["input"]["mode"]=="exploration"
    assert ov["dataset_mode"]=="hybrid" and ov["purpose"]=="dev"
    a=base["input"]["requester_id"]; ids=base["input"]["candidate_ids"]; ctx=base["input"]["context"]
    assert len(ids)==18 and len(set(ids))==18 and a not in ids and ov["requester_id"]==a
    assert not any(ctx[k] for k in ("intents","preferences","constraints"))
    profiles=unique(ctx["profiles"],"project_id"); decls=unique(ov["projects"],"project_id")
    assert set(profiles)==set(decls)=={a,*ids}
    evidence=unique(ctx["evidence"],"evidence_id"); sources=unique(ctx["sources"],"source_id")
    claims=unique(ctx["claims"],"claim_id")
    goal_labels={x["id"]:x["label"] for group in d["goals"] for x in group["items"]}
    fmt_labels={x["id"]:x["label"] for group in d["formats"] for x in group["items"]}
    cats={g["id"]:{x["id"] for x in g["items"]} for g in d["formats"]}
    known_formats=fmt_labels|{g["id"]:g["label"] for g in d["formats"]}
    matrix={r["goal_id"]:r["scores"] for r in mx["rows"]}
    assert set(matrix)==set(goal_labels) and all(set(v)==set(fmt_labels) and set(v.values())<={0,50,100} for v in matrix.values())
    for entry in decls.values():
        assert entry["origin"]=="synthetic"
        seen=set()
        for x in entry["declarations"]:
            assert x["origin"]=="synthetic" and x["kind"] in {"goal","format"} and x["source_refs"]
            assert (x["kind"],x["code"]) not in seen
            seen.add((x["kind"],x["code"]))
            assert x["label_ru"]==(goal_labels if x["kind"]=="goal" else known_formats)[x["code"]]
    oldr=unique(old["relations"],"id"); newr=unique(rel["relations"],"id")
    assert set(oldr)==set(newr) and len(newr)==34
    for rid,row in newr.items():
        assert {k:v for k,v in row.items() if k!="benefit_strength_by_format"}==oldr[rid]
        if row["type"] in FUNCTIONAL:
            assert set(row["benefit_strength_by_format"])==set(row["format_ids"])
            for strength in row["benefit_strength_by_format"].values():
                assert set(strength)=={"source","target"}
                assert all(x["strength"] in SCALE and x["basis"] for x in strength.values())
    assert sum("benefit_strength_by_format" in r for r in newr.values())==26
    index={}
    for cid,c in claims.items():
        p=profiles[c["project_id"]]
        assert p["origin"]=="real" and p["identity_status"]=="confirmed" and (p["qa"]["status"]=="PASS" or (p["qa"]["status"]=="NEEDS_REVIEW" and all(i["code"]=="LEGACY_QA_NEEDS_REVIEW" and i["severity"]=="warning" for i in p["qa"]["issues"])))
        review=p["gate"]["review"]; assert review["decision"]=="approved" and review["subject_version"]==p["gate"]["current_version"]
        assert cid in p["claim_ids"] and c["origin"]=="real" and c["nature"]=="fact"
        assert c["knowledge"]=="known" and c["verification"]=="verified" and c["temporal"]=="current" and c["classification_status"]=="active" and c["qa"]["status"]=="PASS"
        assert c["evidence_ids"] and all(evidence[e]["claim_id"]==cid and evidence[e]["project_id"]==c["project_id"] and evidence[e]["relation"]=="supports" and sources[evidence[e]["source_id"]]["origin"]=="real" for e in c["evidence_ids"])
        index.setdefault((c["project_id"],c["kind"],c["code"]),[]).append(cid)
    with open(args.projects, encoding="utf-8",newline="") as f:
        projects=unique(list(csv.DictReader(f)),"project_id")
    assert set(projects)==set(profiles)
    pairs=[]
    for b in ids:
        scenarios=[]; signals=[]
        for rule in newr.values():
            src,tgt=rule["source"],rule["target"]
            for left,right in ((a,b),(b,a)):
                c1=index.get((left,src["kind"],src["code"]),[])
                c2=index.get((right,tgt["kind"],tgt["code"]),[])
                if not c1 or not c2: continue
                refs=sorted(set(c1+c2))
                if rule["type"] not in FUNCTIONAL:
                    signals.append({"rule_id":rule["id"],"type":rule["type"],"claim_refs":refs})
                    continue
                for fmt in rule["format_ids"]:
                    strengths=rule["benefit_strength_by_format"][fmt]
                    sidea,sideb=("source","target") if left==a else ("target","source")
                    fa,fb=SCALE[strengths[sidea]["strength"]],SCALE[strengths[sideb]["strength"]]
                    ia=intent(decls[a]["declarations"],fmt,matrix,cats); ib=intent(decls[b]["declarations"],fmt,matrix,cats)
                    sa,sb=score(fa,ia["intent_fit"]),score(fb,ib["intent_fit"])
                    state=gate(fa,fb,False)
                    scenarios.append({"scenario_id":f"{b}:{rule['id']}:{fmt}","rule_id":rule["id"],"format_id":fmt,"format_ru":fmt_labels[fmt],
                        "title":rule["rationale"],"claim_refs":refs,"evidence_refs":sorted({e for c in refs for e in claims[c]["evidence_ids"]}),
                        "benefit_a":rule["potential_benefit"][sidea],"benefit_b":rule["potential_benefit"][sideb],
                        "conditions":[c["description"] for c in rule["conditions"]],"condition_state":"unknown",
                        "functional_a":fa,"functional_b":fb,"intent_a":ia,"intent_b":ib,"direction_a":sa,"direction_b":sb,
                        "rank_score":harmonic(sa,sb) if state=="potential_only" else None,
                        "recommendation_state":state,"readiness":"unknown","status":"HYPOTHESIS"})
        scenarios.sort(key=lambda x:(x["rank_score"] is None,-(x["rank_score"] or 0),x["scenario_id"]))
        best=next((s for s in scenarios if s["rank_score"] is not None),None)
        pairs.append({"project_id":b,"project_name":projects[b]["project_name"],"description":projects[b]["description"],
                      "rank_score":best["rank_score"] if best else None,"primary":best,"scenarios":scenarios,
                      "signals":signals,"shared_tags":sorted({c["code"] for c in claims.values() if c["project_id"]==a and c["kind"]=="tag"} & {c["code"] for c in claims.values() if c["project_id"]==b and c["kind"]=="tag"}),
                      "same_product_codes":sorted({c["code"] for c in claims.values() if c["project_id"]==a and c["kind"]=="product"} & {c["code"] for c in claims.values() if c["project_id"]==b and c["kind"]=="product"}),
                      "synthetic_declarations":decls[b]["declarations"],"hard_competitor_status":"unknown","confirmed_eligible":False})
    pairs.sort(key=lambda x:(x["rank_score"] is None,-(x["rank_score"] or 0),x["project_id"]))
    for i,p in enumerate(pairs,1):
        p["rank"]=i if p["rank_score"] is not None else None
    assert len(pairs)==18 and all(p["rank"] is None for p in pairs if p["rank_score"] is None)
    assert all(p["primary"] in p["scenarios"] for p in pairs if p["primary"])
    return {"decision":"D85","purpose":"dev","mode":"hybrid","status":"experimental_only","run_id":"ms03-d85-pure-sense-v1",
            "input_blobs":{k:blob_sha(getattr(args,k)) for k in ("request","overlay","relations","old_relations","dictionaries","matrix","projects")},
            "requester_id":a,"requester_synthetic_declarations":decls[a]["declarations"],
            "summary":{"pairs":len(pairs),"ranked_potential":sum(p["rank"] is not None for p in pairs),"unranked":sum(p["rank"] is None for p in pairs),"scenarios":sum(len(p["scenarios"]) for p in pairs),"confirmed_eligible":0},
            "negative_control":{"origin":"synthetic","description":"Explicit hard no-competitors rule plus hypothetical confirmed direct competition; not a finding about any real brand.","state":gate(100,100,True),"rank_score":None},
            "pairs":pairs}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("request","overlay","relations","old_relations","dictionaries","matrix","projects"):
        parser.add_argument("--"+name.replace("_","-"),required=True)
    parser.add_argument("--output",required=True)
    args=parser.parse_args()
    Path(args.output).write_text(json.dumps(run(args),ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")

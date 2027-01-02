"""MS-03 expanded discovery experiment. Read-only legacy CSV projection; NOT AI-02 input/output."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED = {
    "attributes.csv":"bba37e969e3fb704508c6a328018c6d55c341488",
    "evidence.csv":"33d24dae0f7b3fdb9f93df47194815ca0aeeca44",
    "taxonomy.csv":"bf74eae4fc63a6679331dc6d14d16b3404b4c076",
    "projects.csv":"2f4de8d7485bf831e958f85fcf1bfd0982b501b8",
    "request.json":"8fc57e47145335a6f971407f5a945c51bc9c93c8",
    "prior-result.json":"7e9c1e7aca00e23ddc2c4727bc62aa1691c3ae75",
    "intent-overlay.json":"da9cbb1d9d79456bf3000e2fb7d7f226740a03a8",
    "relations.json":"180bf49b3376acbcee3d65199cc0e4c57153b7c1",
    "matrix.json":"30d31bb365a06591334896820204a725ab363f41",
    "dictionaries.json":"839d1e9b1cbe7bd34deeb0b39f2b275e30842dcd",
    "candidate-rules.json":"fbd8da7a14360325d7e92ee9e01dd22a397befe1",
    "experiment-policy.json":"ad467fc45d92a9b54d07210b596c5baa12a4f1c9",
}
SCALE = {"direct":100,"indirect":50,"none":0,"unknown":None}
ACTIVE_TAX = {"pilot_proposed","pilot_agent_created","pilot_reconciled"}
ALLOWED = {"official_verified","partner_verified"}
TIER_ORDER={"strict":0,"documented":1,"discovery_only":2,"excluded":3}

def blob(p):
    raw=p.read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
def read_csv(p):
    with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def ix(rows,key):
    out={r[key]:r for r in rows}
    if len(out)!=len(rows):raise ValueError("duplicate "+key)
    return out
def mkey(x):return x["kind"],x["code"]
def rank(a,b):
    return None if a is None or b is None else (0 if not a or not b else 2*a*b/(a+b))
def directional(f,i):
    return None if f is None or i is None else .6*f+.4*i
def intent(ds,fmt,mat,groups):
    g=sorted({x["code"] for x in ds if x["kind"]=="goal"})
    p=sorted({x["code"] for x in ds if x["kind"]=="format"})
    a=sum(mat[x][fmt] for x in g)/len(g) if g else None
    b=100 if any(fmt==x or fmt in groups.get(x,set()) for x in p) else (0 if p else None)
    return {"goal_fit":a,"format_fit":b,"intent_fit":.4*a+.6*b if a is not None and b is not None else None}
def classify(r,e,p,tax,strict):
    if not p or p["owner_review_status"]!="Принято":
        return "excluded","profile_gate"
    if not e or not r["project_id"]==e["project_id"] or e["claim_ref"]!=r["attribute_id"] or not e["source_url"].startswith(("https://","http://")) or not e["source_locator"] or not e["checked_at"] or r["evidence_status"]!=e["evidence_status"]:
        return "excluded","invalid_evidence_link"
    if r["evidence_status"] not in ALLOWED:
        return "excluded","historical_or_unverified"
    if tax not in ACTIVE_TAX:
        return "excluded","inactive_taxonomy_code"
    if r["classification_status"]=="needs_owner_review":
        return "discovery_only","classification_pending"
    if r["classification_status"]!="ready_for_owner_review":
        return "excluded","classification_not_ready"
    return ("strict","existing_snapshot") if strict else ("documented","stored_source_backed_not_fresh_verified")
def run(root):
    files={n:root/n for n in EXPECTED}
    for n,p in files.items():
        if blob(p)!=EXPECTED[n]:raise ValueError("source blob mismatch: "+n)
    j=lambda n:json.loads(files[n].read_text(encoding="utf-8"))
    attr=ix(read_csv(files["attributes.csv"]),"attribute_id")
    ev=ix(read_csv(files["evidence.csv"]),"evidence_id")
    pro=ix(read_csv(files["projects.csv"]),"project_id")
    taxrows=read_csv(files["taxonomy.csv"]);tax={mkey(x):x["status"] for x in taxrows}
    assert len(tax)==len(taxrows)
    req=j("request.json"); prior=j("prior-result.json"); overlay=j("intent-overlay.json")
    strict=ix(req["input"]["context"]["claims"],"claim_id"); a=req["input"]["requester_id"]; ids=req["input"]["candidate_ids"]
    assert len(attr)==150 and len(strict)==25 and len(ev)==150 and len(ids)==18 and set(pro)=={a,*ids}
    assert req["version"]["dataset_mode"]=="real" and not req["input"]["context"]["intents"] and not req["input"]["context"]["constraints"]
    assert overlay["dataset_mode"]=="hybrid" and overlay["purpose"]=="dev"
    declarations=ix(overlay["projects"],"project_id")
    assert set(declarations)==set(pro) and all(x["origin"]=="synthetic" for d in declarations.values() for x in d["declarations"])
    rows=[]
    for aid,r in attr.items():
        e=ev.get(r["evidence_id"])
        if aid in strict:
            c=strict[aid]
            assert c["project_id"]==r["project_id"] and mkey(c)==mkey(r) and c["verification"]=="verified" and c["qa"]["status"]=="PASS" and c["knowledge"]=="known"
        tier,reason=classify(r,e,pro.get(r["project_id"]),tax.get(mkey(r)),aid in strict)
        rows.append({"attribute_id":aid,"project_id":r["project_id"],"kind":r["kind"],"code":r["code"],"label":r["label"],"tier":tier,"reason":reason,"evidence_id":r["evidence_id"],"source_url":e["source_url"] if e else None,"stored_checked_at":e["checked_at"] if e else None,"stored_evidence_status":r["evidence_status"],"classification_status":r["classification_status"],"availability":r["partner_availability"]})
    tiers=Counter(x["tier"] for x in rows); assert tiers["strict"]==25 and sum(tiers.values())==150
    # Fail closed if any known excluded records have become scoreable; no new records are verified.
    assert {r["attribute_id"] for r in rows if r["tier"] in {"strict","documented"}}.isdisjoint({r["attribute_id"] for r in rows if r["classification_status"].startswith("excluded") or r["stored_evidence_status"] not in ALLOWED})
    assert not any(x["availability"]=="confirmed" for x in rows)
    dd=j("dictionaries.json"); mat={r["goal_id"]:r["scores"] for r in j("matrix.json")["rows"]}
    groups={x["id"]:{v["id"] for v in x["items"]} for x in dd["formats"]}
    fmt_labels={v["id"]:v["label"] for x in dd["formats"] for v in x["items"]}
    assert len(mat)==16 and all(len(v)==30 for v in mat.values())
    base=j("relations.json")["relations"]; draft=j("candidate-rules.json")["rules"]
    assert len(base)==34 and len(draft)==4 and len({x["id"] for x in base+draft})==38
    for r in draft:
        assert all(tax.get(mkey(x)) in ACTIVE_TAX for x in [r["source"],r["target"]]) and all(f in fmt_labels for f in r["format_ids"])
    def variant(name,allowed,rules,include_draft=False):
        index=defaultdict(list)
        for x in rows:
            if x["tier"] in allowed:index[(x["project_id"],*mkey(x))].append(x)
        pairs=[]
        for b in ids:
            candidates=[]
            for r in rules:
                if r["type"] not in {"COMPLEMENTS","ENABLES"}:continue
                for left,right in ((a,b),(b,a)):
                    aa=index.get((left,*mkey(r["source"])),[]);bb=index.get((right,*mkey(r["target"])),[])
                    if not aa or not bb:continue
                    a_best=min(aa,key=lambda x:(TIER_ORDER[x["tier"]],x["attribute_id"]))
                    b_best=min(bb,key=lambda x:(TIER_ORDER[x["tier"]],x["attribute_id"]))
                    refs=[a_best,b_best];tier=max((x["tier"] for x in refs),key=TIER_ORDER.get)
                    sa,sb=("source","target") if left==a else ("target","source")
                    for fmt in r["format_ids"]:
                        rubric=r["benefit_strength_by_format"][fmt]
                        fa,fb=SCALE[rubric[sa]["strength"]],SCALE[rubric[sb]["strength"]]
                        ia=intent(declarations[a]["declarations"],fmt,mat,groups);ib=intent(declarations[b]["declarations"],fmt,mat,groups)
                        value=rank(directional(fa,ia["intent_fit"]),directional(fb,ib["intent_fit"])) if tier!="discovery_only" and fa not in (0,None) and fb not in (0,None) else None
                        candidates.append({"scenario_id":f"{b}:{r['id']}:{fmt}","rule_id":r["id"],"rule_status":"PROPOSED_NEW_RULE" if r["id"].startswith("EXP-") else "EXISTING_HYPOTHESIS","format_id":fmt,"format_ru":fmt_labels[fmt],"title":r["rationale"],"basis":refs,"evidence_tier":tier,"benefit_a":r["potential_benefit"][sa],"benefit_b":r["potential_benefit"][sb],"conditions":[z["description"] for z in r["conditions"]],"functional_a":fa if tier!="discovery_only" else None,"functional_b":fb if tier!="discovery_only" else None,"intent_a":ia,"intent_b":ib,"rank_score":value,"readiness":"unknown"})
            candidates.sort(key=lambda x:(x["rank_score"] is None,-(x["rank_score"] or 0),x["scenario_id"]))
            primary=next((x for x in candidates if x["rank_score"] is not None),None)
            overlap=sorted({x["code"] for x in rows if x["project_id"]==a and x["tier"] in allowed and x["kind"]=="product"} & {x["code"] for x in rows if x["project_id"]==b and x["tier"] in allowed and x["kind"]=="product"})
            pairs.append({"project_id":b,"project_name":pro[b]["project_name"],"description":pro[b]["description"],"primary":primary,"scenarios":candidates,"rank_score":primary["rank_score"] if primary else None,"same_product_codes":overlap,"confirmed_eligible":False,"hard_competition_status":"unknown"})
        pairs.sort(key=lambda x:(x["rank_score"] is None,-(x["rank_score"] or 0),x["project_id"]))
        for i,p in enumerate(pairs,1):p["rank"]=i if p["rank_score"] is not None else None
        assert len(pairs)==18 and all(not p["confirmed_eligible"] for p in pairs)
        assert all(s["rank_score"] is None for p in pairs for s in p["scenarios"] if s["evidence_tier"]=="discovery_only")
        return {"name":name,"ranked":sum(p["rank"] is not None for p in pairs),"scenarios":sum(len(p["scenarios"]) for p in pairs),"pairs":pairs}
    strict_run=variant("strict_reproduction",{"strict"},base)
    old=ix(prior["pairs"],"project_id")
    for p in strict_run["pairs"]:
        pp=old[p["project_id"]];assert p["rank_score"]==pp["rank_score"] and p["rank"]==pp["rank"] and {s["scenario_id"] for s in p["scenarios"]}=={s["scenario_id"] for s in pp["scenarios"]}
    wide=variant("expanded_existing_rules",{"strict","documented","discovery_only"},base)
    explore=variant("expanded_proposed_rules_sensitivity",{"strict","documented","discovery_only"},[r for r in base if r["id"]!="REL-027"]+draft,True)
    # Negative controls: fail closed on invalid/missing evidence, unsupported/needs review, inactive codes.
    x=next(r for r in attr.values() if r["classification_status"]=="ready_for_owner_review")
    e=ev[x["evidence_id"]];p=pro[x["project_id"]];t=tax[mkey(x)]
    assert classify(x,None,p,t,False)[0]=="excluded"
    assert classify({**x,"evidence_status":"unverified"},e,p,t,False)[0]=="excluded"
    assert classify({**x,"classification_status":"needs_owner_review"},e,p,t,False)[0]=="discovery_only"
    assert classify(x,e,p,"pilot_deprecated_overclaim",False)[0]=="excluded"
    assert classify(x,e,{**p,"owner_review_status":"not_accepted"},t,False)[0]=="excluded"
    assert rank(None,100) is None and rank(0,100)==0
    return {"purpose":"dev","status":"PROPOSED_EXPERIMENT","input_blobs":EXPECTED,"attribute_count":len(rows),"tiers":dict(tiers),"tiers_by_kind":{k:dict(Counter(x["tier"] for x in rows if x["kind"]==k)) for k in sorted({x["kind"] for x in rows})},"admission":rows,"strict_reproduction":True,"variants":[strict_run,wide,explore],"negative_control":{"hypothetical_confirmed_hard_competition":"exclude before scoring; actual competition unknown","rank_score":None},"confirmed_eligible":0}
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--inputs",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    args.output.write_text(json.dumps(run(args.inputs),ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")

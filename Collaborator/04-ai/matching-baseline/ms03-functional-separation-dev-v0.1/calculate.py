"""D87 isolated dev comparison. Not runtime, not an AI-02 exchange."""
import argparse,json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as Q

EXPECTED={"rubric.json":"e091ef86938ceb57980121a75ded20aa3c2c256e","relations.json":"34c9c79834edc2aa4b86fffedf25835dfd55b92c","admission.json":"9637af2eb8d33e47940c44c0d154244e04969b29","overlay.json":"da9cbb1d9d79456bf3000e2fb7d7f226740a03a8","dictionaries.json":"839d1e9b1cbe7bd34deeb0b39f2b275e30842dcd","matrix.json":"30d31bb365a06591334896820204a725ab363f41","request.json":"8fc57e47145335a6f971407f5a945c51bc9c93c8"}
TIERS={"strict":0,"documented":1,"discovery_only":2}
def blob(path):
    d=path.read_bytes()
    return hashlib.sha1(f"blob {len(d)}\0".encode()+d).hexdigest()
def read(root):
    for n,sha in EXPECTED.items():
        if blob(root/n)!=sha: raise ValueError("input mismatch: "+n)
    return {n:json.loads((root/n).read_text(encoding="utf-8")) for n in EXPECTED}
def num(x):return None if x is None else float(x)
def intent(declarations,fmt,mat,groups):
    g={x["code"] for x in declarations if x["kind"]=="goal"}
    f={x["code"] for x in declarations if x["kind"]=="format"}
    assert g<=set(mat) and all(x in groups or x in next(iter(mat.values())) for x in f)
    G=Q(sum(mat[x][fmt] for x in g),len(g)) if g else None
    F=(100 if any(fmt==x or fmt in groups.get(x,[]) for x in f) else 0) if f else None
    I=None if G is None or F is None else Q(3,5)*F+Q(2,5)*G
    return {"goal":num(G),"format":F,"intent":num(I)},I
def score(fa,fb,ia,ib,blocked=False):
    if blocked or fa in (None,0) or fb in (None,0) or ia is None or ib is None:return None,None,None
    a=Q(3,5)*fa+Q(2,5)*ia;b=Q(3,5)*fb+Q(2,5)*ib
    return num(a),num(b),num(2*a*b/(a+b))
def key(x):return x["kind"],x["code"]
def opportunities(a,b,index,rules,rubric):
    out=[]
    for r in rules:
        if r["type"] not in ("ENABLES","COMPLEMENTS"):continue
        for left,right,orientation in ((a,b,"source"),(b,a,"target")):
            aa=index.get((left,*key(r["source"])),[]);bb=index.get((right,*key(r["target"])),[])
            if not aa or not bb:continue
            ref1=min(aa,key=lambda x:(TIERS[x["tier"]],x["attribute_id"]))
            ref2=min(bb,key=lambda x:(TIERS[x["tier"]],x["attribute_id"]))
            tier=max([ref1["tier"],ref2["tier"]],key=TIERS.get)
            akey,bkey=("source","target") if orientation=="source" else ("target","source")
            refa,refb=(ref1,ref2) if orientation=="source" else (ref2,ref1)
            rr=rubric.get(r["id"],{})
            sa,sb=(rr.get(x,{}).get("score") for x in (akey,bkey))
            if tier=="discovery_only":sa=sb=None
            if sa is not None and sb is not None:assert sa in (0,50,100) and sb in (0,50,100)
            out.append({"id":r["id"]+":"+orientation,"rule_id":r["id"],"mechanism":r["mechanism"],"orientation":orientation,
                        "functional_a":sa,"functional_b":sb,"benefit_a":r["potential_benefit"][akey],"benefit_b":r["potential_benefit"][bkey],
                        "basis_a":rr.get(akey,{}).get("basis"),"basis_b":rr.get(bkey,{}).get("basis"),
                        "refs":[refa,refb],"tier":tier,"endpoint_codes":[r["source"]["code"],r["target"]["code"]],
                        "status":"SENSITIVITY_HYPOTHESIS" if r["id"].startswith("EXP-") else "EXPERT_HYPOTHESIS"})
    assert len({x["id"] for x in out})==len(out)
    return sorted(out,key=lambda x:x["id"])
def formats_for(opp,config):
    formats=config["mechanism_format_candidates"].get(opp["mechanism"],[])
    return sorted(f for f in formats if all(
        g["mechanism"]!=opp["mechanism"] or g["format_id"]!=f or bool(set(g["requires_any_endpoint_code"])&set(opp["endpoint_codes"]))
        for g in config["format_guards"]))
def evaluate(opps,da,db,config,mat,groups,blocked_formats=(),block_pair=False):
    results=[]
    for opp in opps:
        opp_results=[]
        for fmt in formats_for(opp,config):
            ia,ia_q=intent(da,fmt,mat,groups);ib,ib_q=intent(db,fmt,mat,groups)
            blocked=block_pair or fmt in blocked_formats
            sa,sb,rank=score(opp["functional_a"],opp["functional_b"],ia_q,ib_q,blocked)
            opp_results.append({"format_id":fmt,"intent_a":ia,"intent_b":ib,"directional_a":sa,"directional_b":sb,"rank_score":rank,"blocked":blocked,"soft_mismatch":ia["format"]==0 or ib["format"]==0})
        results.append({**opp,"formats":opp_results})
    candidates=[(o,f) for o in results for f in o["formats"] if f["rank_score"] is not None]
    best=min(candidates,key=lambda x:(-x[1]["rank_score"],x[0]["id"],x[1]["format_id"])) if candidates else None
    return results,({"opportunity_id":best[0]["id"],**best[1]} if best else None)
def variant(a,ids,idx,rules,rubric,ds,config,mat,groups,name):
    pairs=[]
    for b in ids:
        opp=opportunities(a,b,idx,rules,rubric)
        results,primary=evaluate(opp,ds[a],ds[b],config,mat,groups)
        same=sorted({c for p,k,c in idx if p==a and k=="product" and any(t["tier"]!="discovery_only" for t in idx[p,k,c])}&{c for p,k,c in idx if p==b and k=="product" and any(t["tier"]!="discovery_only" for t in idx[p,k,c])})
        pairs.append({"project_id":b,"opportunities":results,"primary":primary,"rank_score":primary["rank_score"] if primary else None,"same_product_codes":same,"competition_status":"unknown","readiness":"unknown","confirmed_eligible":False,
                      "reason":None if primary else ("NO_FUNCTIONAL_LINK" if not results else "FUNCTIONAL_OR_INTENT_UNKNOWN_OR_BLOCKED")})
    pairs.sort(key=lambda p:(p["rank_score"] is None,-(p["rank_score"] or 0),p["project_id"]))
    for i,p in enumerate(pairs,1):p["rank"]=i if p["rank_score"] is not None else None
    counts=Counter(p["rank_score"] for p in pairs if p["rank_score"] is not None)
    ties={str(k):v for k,v in sorted(counts.items()) if v>1}
    metrics={"pairs_with_matched_functional_link":sum(bool(p["opportunities"]) for p in pairs),
             "pairs_with_known_positive_bilateral_F":sum(any(o["functional_a"] in (50,100) and o["functional_b"] in (50,100) for o in p["opportunities"]) for p in pairs),
             "pairs_with_known_I_for_compatible_format":sum(any(f["intent_a"]["intent"] is not None and f["intent_b"]["intent"] is not None for o in p["opportunities"] for f in o["formats"]) for p in pairs),
             "ranked_pairs":sum(counts.values()),"equal_rank_groups":len(ties),"ties":ties,"largest_tie":max(ties.values(),default=0),
             "candidate_counts":{"opportunities":sum(len(p["opportunities"]) for p in pairs),"formats":sum(len(o["formats"]) for p in pairs for o in p["opportunities"]),"ranked_formats":sum(f["rank_score"] is not None for p in pairs for o in p["opportunities"] for f in o["formats"])},
             "confirmed_eligible":0}
    return {"name":name,"metrics":metrics,"pairs":pairs}
def run(data):
    req=data["request.json"];a=req["input"]["requester_id"];ids=req["input"]["candidate_ids"]
    assert len(ids)==18 and not req["input"]["context"]["constraints"] and not req["input"]["context"]["intents"]
    rows=data["admission.json"]; assert Counter(x["tier"] for x in rows)=={"strict":25,"documented":111,"discovery_only":9,"excluded":5}
    config=data["rubric.json"];rules=data["relations.json"]["rules"];rubric={x["rule_id"]:x for x in config["functional_rubric"]}
    assert len(rubric)==9 and len(rules)==30 and len({r["id"] for r in rules})==30
    assert all(not any("format" in k or "idea" in k for k in r) for r in rules)
    overlay=data["overlay.json"]; assert overlay["dataset_mode"]=="hybrid" or overlay["dataset_mode"]=="synthetic"
    ds={p["project_id"]:p["declarations"] for p in overlay["projects"]}; assert set(ds)=={a,*ids}
    assert all(p["origin"]=="synthetic" and all(x["origin"]=="synthetic" for x in p["declarations"]) for p in overlay["projects"])
    mat={r["goal_id"]:r["scores"] for r in data["matrix.json"]["rows"]};groups={g["id"]:[f["id"] for f in g["items"]] for g in data["dictionaries.json"]["formats"]}
    assert len(mat)==16 and all(len(x)==30 for x in mat.values())
    assert all(f in next(iter(mat.values())) for fs in config["mechanism_format_candidates"].values() for f in fs)
    variants=[]
    for expanded in (False,True):
        idx=defaultdict(list)
        for x in rows:
            if x["tier"]=="strict" or expanded and x["tier"] in ("documented","discovery_only"):
                idx[(x["project_id"],*key(x))].append(x)
        for exp in (False,True):
            selected=[r for r in rules if exp or not r["id"].startswith("EXP-")]
            name=("expanded" if expanded else "strict")+"_"+("exp" if exp else "existing")
            variants.append(variant(a,ids,idx,selected,rubric,ds,config,mat,groups,name))
    # Dev assertions; source snapshot contains no actual constraints.
    sample=next(p for p in variants[-1]["pairs"] if p["primary"])
    opps=sample["opportunities"];b=sample["project_id"]
    original=[(o["id"],o["functional_a"],o["functional_b"]) for o in opps]
    mutation=[{"kind":"goal","code":"sales"},{"kind":"format","code":"media_marketing"}]
    changed,_=evaluate(opps,mutation,mutation,config,mat,groups)
    assert original==[(o["id"],o["functional_a"],o["functional_b"]) for o in changed]
    _,missing=evaluate(opps,[],ds[b],config,mat,groups);assert missing is None
    group,_=intent([{"kind":"goal","code":"sales"},{"kind":"format","code":"media_marketing"}],"cross_promotion",mat,groups)
    leaf,_=intent([{"kind":"goal","code":"sales"},{"kind":"format","code":"cross_promotion"}],"cross_promotion",mat,groups)
    soft,_=intent([{"kind":"goal","code":"sales"},{"kind":"format","code":"joint_event"}],"cross_promotion",mat,groups)
    assert group==leaf and soft["format"]==0 and soft["intent"] is not None
    _,hard=evaluate(opps,ds[a],ds[b],config,mat,groups,block_pair=True);assert hard is None
    h,_=evaluate(opps,ds[a],ds[b],config,mat,groups,blocked_formats=[sample["primary"]["format_id"]]);assert all(f["rank_score"] is None for o in h for f in o["formats"] if f["format_id"]==sample["primary"]["format_id"])
    assert score(0,100,Q(100),Q(100))[2] is None and score(None,100,Q(100),Q(100))[2] is None
    assert formats_for({"mechanism":"distribution_access","endpoint_codes":["product:books"]},config).count("gift_set")==0
    assert "gift_set" in formats_for({"mechanism":"distribution_access","endpoint_codes":["service:corporate_gifts_turnkey"]},config)
    direction_test=next(o for p in variants[-1]["pairs"] for o in p["opportunities"] if o["rule_id"]=="EXP-004")
    assert direction_test["orientation"]=="target" and direction_test["functional_a"]==50 and direction_test["functional_b"]==100
    for v in variants:
        assert len(v["pairs"])==18
        for p in v["pairs"]:
            for o in p["opportunities"]:
                assert o["rule_id"] not in ["REL-027","REL-028","REL-029","REL-030","REL-031","REL-032","REL-033","REL-034"]
                if o["tier"]=="discovery_only":assert o["functional_a"] is None and all(f["rank_score"] is None for f in o["formats"])
            scored=[f["rank_score"] for o in p["opportunities"] for f in o["formats"] if f["rank_score"] is not None]
            assert p["rank_score"]==(max(scored) if scored else None)
    return {"decision":"D87","status":"DEV_SELF_CHECK","synthetic_intent":True,"input_blobs":EXPECTED,"checks":["goal/format mutation preserves F","unknown intent null","group/leaf parity","soft mismatch not rejection","synthetic pair and format hard blocks","zero/unknown F no rank","mechanism guards","direction reversal","semantic only no F","discovery only no numerical rank","max coherent candidate","18 pairs each"],"variants":variants}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--inputs",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    result=run(read(a.inputs))
    a.output.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")

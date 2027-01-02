"""Prepare D87 review packets. No transport, no AI-02 exchange creation from hybrid data."""
import argparse, csv, hashlib, json, sys
from pathlib import Path
from collections import Counter

EXPECTED={"handoff.json":"6ba7b3ca7bb0d2e6ec95c68a847e16e298ebb0f5","rank.json":"247b6ef4e9c2079da8d302ed48b2f55c289ad9d8","admission.json":"9637af2eb8d33e47940c44c0d154244e04969b29","overlay.json":"da9cbb1d9d79456bf3000e2fb7d7f226740a03a8","attributes.csv":"bba37e969e3fb704508c6a328018c6d55c341488","evidence.csv":"33d24dae0f7b3fdb9f93df47194815ca0aeeca44","projects.csv":"2f4de8d7485bf831e958f85fcf1bfd0982b501b8","request.json":"8fc57e47145335a6f971407f5a945c51bc9c93c8","response.json":"82878afe5161d821f990f6231b7cf8bd0325ed8f"}
def gitblob(path):
    raw=path.read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
def checked(root):
    for name,sha in EXPECTED.items():
        if gitblob(root/name)!=sha:raise ValueError("INPUT_BLOB_MISMATCH:"+name)
    return {name: (list(csv.DictReader((root/name).open(encoding="utf-8",newline=""))) if name.endswith(".csv") else json.loads((root/name).read_text(encoding="utf-8"))) for name in EXPECTED}
def ix(rows,key):
    r={x[key]:x for x in rows}
    if len(r)!=len(rows):raise ValueError("DUPLICATE:"+key)
    return r
def prepare(data,runner):
    mr,ms=data["request.json"],data["response.json"]
    runner.contract.validate_exchange(mr,ms)
    req=data["handoff.json"];a=req["requester_id"]
    assert a==mr["input"]["requester_id"]
    ranks=ix(data["rank.json"]["pairs"],"project_id")
    att=ix(data["attributes.csv"],"attribute_id");ev=ix(data["evidence.csv"],"evidence_id");pro=ix(data["projects.csv"],"project_id")
    overlay=ix(data["overlay.json"]["projects"],"project_id")
    admiss=ix(data["admission.json"],"attribute_id")
    ctx=mr["input"]["context"]
    assert not ctx["constraints"] and not ctx["intents"]
    allowed={"strict","documented"};packets=[];preflights=[]
    for h in req["candidates"]:
        pid=h["project_id"];pair=[a,pid];rank=ranks[pid];primary=rank["primary"]
        opp=next(o for o in rank["opportunities"] if o["id"]==primary["opportunity_id"])
        assert h["rank_score"]==rank["rank_score"] and h["matched_rule"]==opp["rule_id"]
        scoped=runner.scope_data(ctx,pair,"real"); strict_ids={x["claim_id"] for x in scoped["claims"]}
        prior=next((x for x in ms["result"]["candidates"] if x["project_id"]==pid),None)
        results={}
        for mode in ("exploration","intent_based"):
            ir=runner.request(mr,"ideation",{"context":ctx,"participant_ids":pair,"matching_run_id":mr["run_id"],"mode":mode})
            try:runner.contract.validate_exchange(ir,runner.nonok(ir,"needs_input","PREFLIGHT"),[[mr,ms]])
            except ValueError as e:
                if str(e)!="MATCHING_SCOPE":raise
                results[mode]="BLOCKED_MATCHING_SCOPE"
            else:
                declared=all(any(x["project_id"]==p and x["state"]=="declared" for x in scoped["intents"]) for p in pair)
                results[mode]="PREFLIGHT_OK" if mode=="exploration" or declared else "NEEDS_DECLARED_INTENTS"
        rows=[];excluded=[]
        for r in admiss.values():
            if r["project_id"] not in pair:continue
            x=att[r["attribute_id"]];e=ev[x["evidence_id"]]
            assert r["evidence_id"]==e["evidence_id"] and e["claim_ref"]==x["attribute_id"] and e["project_id"]==x["project_id"]==r["project_id"]
            if r["tier"] not in allowed:
                excluded.append({"attribute_id":x["attribute_id"],"tier":r["tier"],"reason":r["reason"]});continue
            strict=x["attribute_id"] in strict_ids
            assert strict==(r["tier"]=="strict")
            rows.append({"attribute_id":x["attribute_id"],"project_id":x["project_id"],"kind":x["kind"],"code":x["code"],"label":x["label"],"original_text":x["original_text"],"stored_evidence":{"evidence_id":e["evidence_id"],"claim_text":e["claim_text"],"source_url":e["source_url"],"source_locator":e["source_locator"],"checked_at":e["checked_at"],"evidence_status":e["evidence_status"],"limitations":e["limitations"]},"origin":"real_research","admission_tier":r["tier"],"ai02_usable_in_original_snapshot":strict,"partner_availability":x["partner_availability"],"reported_conditions":x["constraints"]})
        rows.sort(key=lambda x:x["attribute_id"])
        admitted={x["attribute_id"] for x in rows}
        assert set(x["attribute_id"] for x in h["evidence_refs"])<=admitted
        assert set(x["project_id"] for x in rows)==set(pair)
        intents=[]
        for p in pair:
            x=overlay[p];assert x["origin"]=="synthetic" and all(d["origin"]=="synthetic" for d in x["declarations"])
            intents.append({"project_id":p,"origin":"synthetic","declarations":x["declarations"]})
        counts=dict(Counter(x["admission_tier"] for x in rows))
        packet={"status":"REVIEW_ONLY_NOT_AI02_EXCHANGE","execution_allowed":False,"dataset_origin":"hybrid_dev","purpose":"dev business review","participants":[{"project_id":p,"project_name":pro[p]["project_name"],"description_unverified_metadata":pro[p]["description"]} for p in pair],
                "admitted_research_attributes":rows,"excluded_attributes_audit":excluded,"synthetic_intents":intents,
                "matching_hypothesis":{"rank_score":rank["rank_score"],"not_probability":True,"rule_id":opp["rule_id"],"rule_status":opp["status"],"functional_a":opp["functional_a"],"functional_b":opp["functional_b"],"potential_benefit_a":opp["benefit_a"],"potential_benefit_b":opp["benefit_b"],"basis_ids":[x["attribute_id"] for x in opp["refs"]],"format_hypotheses":[{"format_id":f["format_id"],"intent_a":f["intent_a"]["intent"],"intent_b":f["intent_b"]["intent"],"soft_mismatch":f["soft_mismatch"]} for f in opp["formats"]],"best_format_for_rank_only":primary["format_id"],"readiness":"unknown","competition":"unknown"},
                "constraints_note":"No declared hard constraints in frozen request; not proof that restrictions do not exist. Resource access, rights, commercial terms and consent unknown. Stored evidence not freshly verified. The format with highest rank is not a mandatory idea.",
                "ideas":None}
        assert all(x["stored_evidence"]["source_url"].startswith(("https://","http://")) for x in rows)
        assert not set(x["attribute_id"] for x in excluded)&admitted
        # No synthetic declarations in original real exchange; audit packet never passes as prior.
        assert "version" not in packet and "component" not in packet and "run_id" not in packet
        preflights.append({"project_id":pid,"project_name":pro[pid]["project_name"],"strict_claims":sorted(strict_ids),"candidate_in_real_prior":prior is not None,"legacy_fact_refs":prior["basis"]["fact_refs"] if prior else [],"preflight":results,"packet_tiers":counts,"excluded_count":len(excluded),"packet_bytes":len(json.dumps(packet,ensure_ascii=False,separators=(",",":")).encode("utf-8"))})
        packets.append(packet)
    assert len(packets)==3 and all(p["ideas"] is None for p in packets)
    return {"status":"OFFLINE_PREPARED_PROVIDER_BLOCKED","source_blobs":EXPECTED,"contract_prior_valid":True,"external_calls":0,"preflights":preflights,"packets":packets}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--inputs",type=Path,required=True);p.add_argument("--runner-dir",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    sys.path.insert(0,str(a.runner_dir.resolve()));import runner
    result=prepare(checked(a.inputs),runner)
    a.output.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")

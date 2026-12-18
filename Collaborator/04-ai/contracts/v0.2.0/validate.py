"""Offline deterministic structure and cross-object checks. Not AI or semantic verification."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
ROOT=Path(__file__).parent
NAMES=("common","research","matching","ideation","validation")
SCHEMAS={n:json.loads((ROOT/(n+".schema.json")).read_text()) for n in NAMES}
REG=Registry().with_resources((s["$id"],Resource.from_contents(s)) for s in SCHEMAS.values())
def require(ok,code):
    if not ok: raise ValueError(code)
def index(items,key):
    out={x[key]:x for x in items}
    require(len(out)==len(items),"DUPLICATE_ID:"+key)
    return out
def refs(values,items,code):
    require(set(values)<=set(items),code)
def qa(q):
    critical=any(i["severity"]=="critical" for i in q["issues"])
    require(not(critical and q["status"]=="PASS"),"CRITICAL_PASS")
    require((q["method"]=="not_evaluated")== (q["status"]=="NOT_EVALUATED"),"QA_METHOD")
    return critical
def approved(g,stage,project_id):
    r=g["review"]; eq=g["technical_equivalence"]
    require(r["project_id"]==project_id and r["stage"]==stage,"GATE_SUBJECT")
    require(r["decision"]=="approved" and r["actor"]=="owner","GATE_APPROVAL")
    require(r["subject_version"]==g["current_version"] or (eq and eq["previous_version"]==r["subject_version"] and eq["semantic_unchanged"]),"STALE_GATE")
def shape(msg):
    component=msg.get("component")
    require(component in NAMES[1:],"COMPONENT")
    Draft202012Validator(SCHEMAS[component],registry=REG,format_checker=FormatChecker()).validate(msg)
    v=msg["version"]
    require((v["execution_mode"]=="deterministic" and all(v[k] is None for k in ("model_id","model_version","prompt_version"))) or (v["execution_mode"]!="deterministic" and all(v[k] for k in ("model_id","model_version","prompt_version"))),"EXECUTION_VERSION")
def context(c,version,check_snapshot=True):
    if check_snapshot: require(c["snapshot_id"]==version["input_snapshot_id"],"SNAPSHOT_VERSION")
    ps=index(c["profiles"],"project_id"); cs=index(c["claims"],"claim_id"); ss=index(c["sources"],"source_id"); es=index(c["evidence"],"evidence_id"); ns=index(c["network_assessments"],"assessment_id")
    tax={(x["kind"],x["code"]):x for x in c["taxonomy_entries"]}; require(len(tax)==len(c["taxonomy_entries"]),"DUPLICATE_TAXONOMY")
    if version["dataset_mode"]=="real": require(all(x["origin"]=="real" for x in [*ps.values(),*cs.values(),*ss.values()]),"SYNTHETIC_REAL_MIX")
    if version["dataset_mode"]=="synthetic": require(all(x["origin"]=="synthetic" for x in [*ps.values(),*cs.values(),*ss.values()]),"REAL_SYNTHETIC_MIX")
    for e in es.values():
        require(e["claim_id"] in cs and e["source_id"] in ss and e["project_id"]==cs[e["claim_id"]]["project_id"],"EVIDENCE_FK")
        require(ss[e["source_id"]]["origin"]==cs[e["claim_id"]]["origin"],"EVIDENCE_ORIGIN")
    for a in cs.values():
        require(a["project_id"] in ps and a["origin"]==ps[a["project_id"]]["origin"],"CLAIM_PROJECT")
        qa(a["qa"]); refs(a["evidence_ids"],es,"CLAIM_EVIDENCE_FK")
        require(all(es[e]["claim_id"]==a["claim_id"] for e in a["evidence_ids"]),"WRONG_CLAIM_EVIDENCE")
        require(set(a["evidence_ids"])=={e["evidence_id"] for e in es.values() if e["claim_id"]==a["claim_id"]},"CLAIM_EVIDENCE_SCOPE")
        require((a["nature"]=="synthetic")==(a["origin"]=="synthetic") or a["nature"] in ("hypothesis","user_statement"),"CLAIM_NATURE")
        if a["verification"]=="verified":
            require(any(es[i]["relation"]=="supports" and es[i]["checked_at"] for i in a["evidence_ids"]),"MISSING_CHECKED_SUPPORT")
            if a["nature"]=="fact": require(any(es[i]["relation"]=="supports" and es[i]["checked_at"] and ss[es[i]["source_id"]]["type"] not in ("user_statement","synthetic_fixture") for i in a["evidence_ids"]),"DECLARATION_NOT_FACT")
        if a["kind"] in ("competency","resource","product","service","tag") and a["classification_status"]=="active" and a["knowledge"]=="known":
            require(a["code"]=="OTHER" and a["taxonomy_proposal_id"] is not None or (a["kind"],a["code"]) in tax and tax[(a["kind"],a["code"])]["status"]!="deprecated","TAXONOMY_CODE")
        if a["partner_availability"] in ("confirmed","unavailable"):
            b=cs.get(a["availability_claim_id"])
            require(a["kind"]=="resource" and b is not None and b["kind"]=="partner_availability" and b["project_id"]==a["project_id"] and b["value"]==a["partner_availability"] and usable(b,es,version["dataset_mode"]),"AVAILABILITY_SEPARATE_EVIDENCE")
        else: require(a["availability_claim_id"] is None,"AVAILABILITY_REF_STATE")
        if a["kind"]=="segment" and a["knowledge"]=="known" and a["classification_status"]=="active":
            require(a["code"] in c["segment_codes"],"SEGMENT_CODE")
    for p in ps.values():
        qa(p["qa"]); refs(p["claim_ids"],cs,"PROFILE_CLAIM_FK")
        require(set(p["claim_ids"])=={a["claim_id"] for a in cs.values() if a["project_id"]==p["project_id"]},"PROFILE_CLAIM_SCOPE")
        require(p["gate"]["current_version"]==p["snapshot_id"],"PROFILE_VERSION")
        if p["network_assessment_id"] is not None:
            require(p["network_assessment_id"] in ns and ns[p["network_assessment_id"]]["project_id"]==p["project_id"],"ASSESSMENT_FK")
        if p["research_readiness"] is not None:
            rr=p["research_readiness"]; refs(rr["source_refs"],ss,"READINESS_SOURCE")
            require(all(ss[i]["origin"]==p["origin"] for i in rr["source_refs"]),"READINESS_ORIGIN")
            if rr["level"]!="not_evaluated": require(rr["source_refs"] and rr["checked_at"],"READINESS_BASIS")
        if p["icp"] is not None:
            ic=p["icp"]; require(len({x["criterion"] for x in ic["criteria"]})==4,"ICP_CRITERIA")
            vals=[x["value"] for x in ic["criteria"] if x["value"] is not None]
            require(ic["coverage"]==len(vals) and ic["score"]==(sum(vals) if len(vals)==4 else None),"ICP_UNKNOWN")
            for x in ic["criteria"]:
                refs(x["claim_refs"],cs,"ICP_CLAIM")
                require(all(cs[i]["project_id"]==p["project_id"] for i in x["claim_refs"]),"ICP_SCOPE")
                require(x["value"] is None or bool(x["claim_refs"]),"ICP_BASIS")
    for a in ns.values():
        require(a["project_id"] in ps,"ASSESSMENT_PROJECT")
        refs(a["claim_refs"],cs,"ASSESSMENT_BASIS")
        require(all(cs[i]["project_id"]==a["project_id"] for i in a["claim_refs"]),"ASSESSMENT_SCOPE")
        if not a["inherited"] and a["level"]!="not_evaluated": require(a["network_snapshot_id"] and a["assessed_at"] and a["claim_refs"],"ASSESSMENT_PROVENANCE")
        if a["previous_assessment_id"] is not None:
            require(a["previous_assessment_id"] in ns and a["previous_assessment_id"]!=a["assessment_id"] and ns[a["previous_assessment_id"]]["project_id"]==a["project_id"],"ASSESSMENT_LINEAGE")
    events=index(c["behavior_events"],"event_id")
    for n,key in [("intents","intent_id"),("interests","interest_id"),("preferences","preference_id"),("constraints","constraint_id"),("behavior_events","event_id"),("behavior_inferences","inference_id")]:
        for x in index(c[n],key).values():
            require(x["project_id"] in ps,"BEHAVIOR_OR_INTENT_PROJECT")
            if "origin" in x: require(x["origin"]==ps[x["project_id"]]["origin"],"BEHAVIOR_OR_INTENT_ORIGIN")
            if "source_ref" in x and x["source_ref"] is not None: require(x["source_ref"] in ss and ss[x["source_ref"]]["origin"]==x["origin"],"DECLARATION_SOURCE")
            if n=="intents": require((x["state"]=="declared" and x["goal"] and x["source_ref"]) or (x["state"]=="unknown" and x["goal"] is None),"INTENT_STATE")
            if n=="behavior_inferences":
                refs(x["event_refs"],events,"BEHAVIOR_EVENT_FK")
                require(all(events[i]["project_id"]==x["project_id"] for i in x["event_refs"]),"BEHAVIOR_SCOPE")
    return ps,cs,es
def eligible(p):
    require(p["identity_status"]=="confirmed" and p["qa"]["status"] in ("PASS","NEEDS_REVIEW") and not qa(p["qa"]),"PROFILE_BLOCKED")
    approved(p["gate"],"structured_profiles",p["project_id"])
def usable(a,es,mode):
    return (a["knowledge"]=="known" and a["nature"]==("synthetic" if a["origin"]=="synthetic" else "fact") and (mode!="real" or a["origin"]=="real") and a["verification"]=="verified" and a["temporal"]=="current" and a["classification_status"]=="active" and a["qa"]["status"]=="PASS" and not qa(a["qa"]) and any(es[i]["relation"]=="supports" and es[i]["checked_at"] for i in a["evidence_ids"]) and not any(es[i]["relation"]=="refutes" for i in a["evidence_ids"]))
def declaration_refs(b,c,participants,needed=()):
    for field,collection,key in (("intent_refs","intents","intent_id"),("interest_refs","interests","interest_id"),("preference_refs","preferences","preference_id"),("constraint_refs","constraints","constraint_id")):
        objects=index(c[collection],key)
        refs(b[field],objects,"DECLARATION_REF:"+field)
        require(all(objects[i]["project_id"] in participants for i in b[field]),"DECLARATION_SCOPE:"+field)
        if field=="intent_refs":
            require(all(objects[i]["state"]=="declared" for i in b[field]),"UNKNOWN_INTENT_REF")
            require(set(needed)<={objects[i]["project_id"] for i in b[field]},"INTENT_BASIS")
def basis(b,cs,es,version,participants,c,needed=()):
    refs(b["fact_refs"],cs,"FACT_REF")
    require(all(cs[i]["project_id"] in participants and usable(cs[i],es,version["dataset_mode"]) for i in b["fact_refs"]),"INADMISSIBLE_FACT")
    declaration_refs(b,c,participants,needed)
def concept(co,cs,es,version,participants,c,needed=()):
    require(set(co["participant_ids"])==set(participants),"CONCEPT_SCOPE")
    require({b["project_id"] for b in co["benefits"]}==set(participants),"CONCEPT_BENEFITS")
    require({b["project_id"] for b in co["contributions"]}==set(participants),"CONCEPT_CONTRIBUTIONS")
    basis(co["basis"],cs,es,version,participants,c,needed)
    for r in co["required_resources"]:
        require(r["claim_id"] in cs and cs[r["claim_id"]]["project_id"] in participants and cs[r["claim_id"]]["kind"]=="resource","RESOURCE_REF")
        require(r["availability"]==cs[r["claim_id"]]["partner_availability"],"AVAILABILITY_INVENTED")
        if r["availability"]=="confirmed": require(usable(cs[r["claim_id"]],es,version["dataset_mode"]),"AVAILABILITY_UNVERIFIED")
def validate_exchange(req,res,prior=None):
    """prior is a trusted caller-supplied ordered list of full (request,response) exchanges.
    Replay is deterministic contract validation, not authentication of stored runs."""
    history=[] if prior is None else prior
    require(isinstance(history,list),"PRIOR_HISTORY")
    shape(req); shape(res)
    require(req["message_type"]=="request" and res["message_type"]=="response","MESSAGE_TYPE")
    require(all(req[k]==res[k] for k in ("component","run_id","version")),"RESPONSE_VERSION")
    i=req["input"]; v=req["version"]; name=req["component"]; ps,cs,es=context(i["context"],v)
    if name=="research":
        require(not history,"UNEXPECTED_HISTORY")
        refs(i["source_refs"],{s["source_id"] for s in i["context"]["sources"]},"RESEARCH_SOURCE")
        if i["stage"]!="discovery":
            require(i["previous_gate"] is not None,"MISSING_GATE")
            approved(i["previous_gate"],"discovery" if i["stage"]=="research" else "research",i["project_id"])
            require(i["project_id"] in ps,"RESEARCH_PROJECT")
            p=ps[i["project_id"]]
            require(i["previous_gate"]["current_version"]==p["snapshot_id"] and i["previous_gate"]==p["gate"],"RESEARCH_GATE_VERSION")
            require(p["identity_status"]=="confirmed" and p["qa"]["status"] in ("PASS","NEEDS_REVIEW") and not qa(p["qa"]),"RESEARCH_BLOCKED")
    else:
        participants=([i["requester_id"],*i["candidate_ids"]] if name=="matching" else i["participant_ids"] if name=="ideation" else i["concept"]["participant_ids"])
        refs(participants,ps,"PARTICIPANT_ID")
        require(len(set(participants))==len(participants),"DUPLICATE_PARTICIPANT")
        for pid in participants: eligible(ps[pid])
        require(len({ps[pid]["origin"] for pid in participants})==1,"MIXED_PARTICIPANTS")
        if name in ("ideation","validation"):
            require(len(history)==(1 if name=="ideation" else 2),"PRIOR_HISTORY")
            require(all(isinstance(pair,(list,tuple)) and len(pair)==2 for pair in history),"PRIOR_HISTORY")
            prev_req,prior=history[-1]
            validate_exchange(prev_req,prior,history[:-1])
            require(prior["status"]=="ok","PRIOR_NOT_OK")
            require(all(prior["version"][k]==v[k] for k in ("schema_version","input_snapshot_id","dataset_mode","taxonomy_version","segment_version")),"PRIOR_CONTEXT_VERSION")
            require(prev_req["input"]["context"]==i["context"],"PRIOR_CONTEXT_CONTENT")
            require(req["run_id"] not in {r[0]["run_id"] for r in history},"REUSED_RUN_ID")
        else:
            require(not history,"UNEXPECTED_HISTORY")
        if name=="ideation":
            require(prior is not None and prior["component"]=="matching" and prior["status"]=="ok" and prior["run_id"]==i["matching_run_id"] and prior["version"]["input_snapshot_id"]==v["input_snapshot_id"],"MATCHING_LINEAGE")
            require(set(participants)<={prior["result"]["requester_id"],*[a["project_id"] for a in prior["result"]["candidates"]]} and prior["result"]["requester_id"] in participants,"MATCHING_SCOPE")
        if name=="validation":
            require(prior is not None and prior["component"]=="ideation" and prior["status"]=="ok" and prior["run_id"]==i["ideation_run_id"] and prior["version"]["input_snapshot_id"]==v["input_snapshot_id"] and i["concept"] in prior["result"]["concepts"],"IDEATION_LINEAGE")
            concept(i["concept"],cs,es,v,participants,i["context"])
        if name in ("matching","ideation") and i["mode"]=="intent_based":
            needed=[i["requester_id"]] if name=="matching" else participants
            if not all(any(t["project_id"]==pid and t["state"]=="declared" for t in i["context"]["intents"]) for pid in needed): require(res["status"]=="needs_input","MISSING_INTENT")
    if res["status"]!="ok":
        refs(res["evidence"],es,"RESULT_EVIDENCE")
        return
    o=res["result"]
    require(not any(x["severity"]=="critical" for x in res["warnings"]) or name=="validation" and o["verdict"]=="reject","CRITICAL_OUTPUT")
    if name=="research":
        require(o["project_id"]==i["project_id"] and o["stage"]==i["stage"],"RESEARCH_SCOPE")
        pp,cc,ee=context(o["context"],v,False); require(set(pp)=={i["project_id"]},"RESEARCH_OUTPUT_SCOPE")
        require(all(p["gate"]["review"]["decision"]=="pending" and p["gate"]["review"]["actor"]=="none" and p["gate"]["review"]["stage"]==i["stage"] and p["gate"]["review"]["project_id"]==p["project_id"] for p in pp.values()),"AI_OWNER_APPROVAL")
        require(all(p["gate"]["review"]["subject_version"]==p["snapshot_id"] and p["gate"]["technical_equivalence"] is None for p in pp.values()),"REVIEW_VERSION")
        require(o["qa"]==pp[i["project_id"]]["qa"],"RESEARCH_QA_MISMATCH")
        qa(o["qa"]); refs(res["evidence"],ee,"RESULT_EVIDENCE")
        for r in o["review_items"]:
            require(r["project_id"]==i["project_id"] and r["stage"]==i["stage"] and r["subject_version"]==pp[i["project_id"]]["snapshot_id"],"REVIEW_VERSION")
            require(r["owner_decision"] is None,"AI_OWNER_APPROVAL"); refs(r["evidence_refs"],ee,"REVIEW_EVIDENCE")
    else:
        refs(res["evidence"],es,"RESULT_EVIDENCE")
        factual_refs = [f for b in ([a["basis"] for a in o["candidates"]] if name=="matching" else [a["basis"] for a in o["concepts"]] if name=="ideation" else [o["basis"]]) for f in b["fact_refs"]]
        source_types={s["source_id"]:s["type"] for s in i["context"]["sources"]}
        require(all(f in cs and any(e in res["evidence"] and es[e]["relation"]=="supports" and es[e]["checked_at"] and (cs[f]["nature"]!="fact" or source_types[es[e]["source_id"]] not in ("user_statement","synthetic_fixture")) for e in cs[f]["evidence_ids"]) for f in factual_refs),"OUTPUT_EVIDENCE_LINK")
        if name=="matching":
            require(o["requester_id"]==i["requester_id"],"REQUESTER_SCOPE")
            candidates=index(o["candidates"],"project_id"); refs(candidates,i["candidate_ids"],"CANDIDATE_SCOPE")
            require([a["rank"] for a in o["candidates"]]==list(range(1,len(candidates)+1)),"RANK_ORDER")
            for a in candidates.values(): basis(a["basis"],cs,es,v,[i["requester_id"],a["project_id"]],i["context"],[i["requester_id"]] if i["mode"]=="intent_based" else [])
        elif name=="ideation":
            index(o["concepts"],"concept_id")
            for a in o["concepts"]: concept(a,cs,es,v,participants,i["context"],participants if i["mode"]=="intent_based" else [])
        else:
            require(o["concept_id"]==i["concept"]["concept_id"],"CONCEPT_ID")
            basis(o["basis"],cs,es,v,participants,i["context"])
            constraints=index(i["context"]["constraints"],"constraint_id")
            for f in o["findings"]:
                refs(f["claim_refs"],cs,"FINDING_REF")
                require(all(cs[x]["project_id"] in participants for x in f["claim_refs"]),"FINDING_SCOPE")
                refs(f["constraint_refs"],constraints,"FINDING_CONSTRAINT_REF")
                require(all(constraints[x]["project_id"] in participants for x in f["constraint_refs"]),"FINDING_CONSTRAINT_SCOPE")
                refs(f["evidence_refs"],es,"FINDING_EVIDENCE_REF")
                require(all(es[x]["claim_id"] in f["claim_refs"] for x in f["evidence_refs"]),"FINDING_EVIDENCE_SCOPE")
            reject=any(f["type"] in ("constraint_violation","fabricated_consent") for f in o["findings"]) or any(r["material"] and r["availability"]=="unavailable" for r in i["concept"]["required_resources"])
            revise=any(r["material"] and r["availability"]=="not_confirmed" for r in i["concept"]["required_resources"]) or any(f["type"] in ("unsupported","unknown_availability") or f["severity"]=="critical" for f in o["findings"])
            require(not reject or o["verdict"]=="reject","VALIDATION_REJECT")
            require(not revise or o["verdict"]!="pass","VALIDATION_UNSUPPORTED")

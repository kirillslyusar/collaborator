import json
from pathlib import Path
P=Path(__file__).parent
ver="0.1.0"
base="urn:collaborator:ai-02:"
draft="https://json-schema.org/draft/2020-12/schema"
def S(**kw): return {"type":"string","minLength":1,**kw}
def E(*v):return {"enum":list(v)}
def A(x,**kw):return {"type":"array","items":x,**kw}
def O(p,optional=()):return {"type":"object","properties":p,"required":[k for k in p if k not in optional],"additionalProperties":False}
def R(n):return {"$ref":base+"common:"+ver+"#/$defs/"+n}
def N(x):return {"anyOf":[x,{"type":"null"}]}
def C(v):return {"const":v}
def ids():return A(S(),uniqueItems=True)
date=S(format="date-time")
D={}
D["version"]=O({"schema_version":C(ver),"input_snapshot_id":S(),"algorithm_version":S(),"model_id":N(S()),"model_version":N(S()),"prompt_version":N(S()),"execution_mode":E("deterministic","llm","hybrid"),"dataset_mode":E("real","synthetic","hybrid"),"taxonomy_version":S(),"segment_version":S()})
D["issue"]=O({"code":S(),"message":S(),"severity":E("info","warning","critical"),"object_refs":ids()})
D["qa"]=O({"status":E("PASS","NEEDS_REVIEW","BLOCKED","NOT_EVALUATED"),"method":E("self_check","independent","not_evaluated"),"issues":A(R("issue"))})
D["review"]=O({"review_id":S(),"project_id":S(),"stage":E("discovery","research","structured_profiles"),"subject_version":S(),"decision":E("pending","approved","revise","deferred","excluded"),"reviewed_at":N(date),"comment":N(S()),"actor":E("owner","none")})
D["gate"]=O({"review":R("review"),"current_version":S(),"technical_equivalence":N(O({"previous_version":S(),"reason":S(),"semantic_unchanged":C(True)}))})
D["source"]=O({"source_id":S(),"origin":E("real","synthetic"),"type":E("official","partner","third_party","user_statement","synthetic_fixture"),"uri":S(),"name":N(S()),"legacy_source_type":N(S())},optional=("legacy_source_type",))
D["evidence"]=O({"evidence_id":S(),"claim_id":S(),"project_id":S(),"source_id":S(),"locator":S(),"relation":E("supports","refutes","context"),"observed_at":N(date),"checked_at":N(date),"legacy_status":N(S()),"limitations":A(S()),"observed_stage":N(E("discovery","research","structured_profiles"))},optional=("observed_stage",))
D["claim"]=O({"claim_id":S(),"project_id":S(),"kind":E("identity","city","segment","description","audience","activity","channel","partner_availability","competency","resource","product","service","tag","case"),"code":N(S()),"label":S(),"value":{}, "knowledge":E("known","unknown","conflicting","not_applicable"),"nature":E("fact","user_statement","hypothesis","synthetic"),"origin":E("real","synthetic"),"verification":E("verified","unverified","disputed","not_applicable"),"temporal":E("current","historical","unknown"),"classification_status":E("active","excluded","historical"),"qa":R("qa"),"evidence_ids":ids(),"partner_availability":E("confirmed","not_confirmed","unavailable","not_applicable"),"availability_claim_id":N(S()),"constraints":A(S()),"legacy_status":N(S()),"taxonomy_proposal_id":N(S())})
D["claim"]["allOf"]=[{"if":{"properties":{"knowledge":C("known")}},"then":{"properties":{"value":{"not":{"type":"null"}}}},"else":{"properties":{"value":{"type":"null"}}}},{"if":{"properties":{"verification":C("verified")}},"then":{"properties":{"knowledge":C("known"),"evidence_ids":{"minItems":1}}}}]
D["claim"]["allOf"].append({"if":{"properties":{"kind":C("case"),"knowledge":C("known")}},"then":{"properties":{"value":O({"participants":A(S(),minItems=2,uniqueItems=True),"project_role":S(),"event_date":N(S()),"result":N(S())})}}})
D["claim"]["allOf"].append({"if":{"properties":{"kind":C("partner_availability"),"knowledge":C("known")}},"then":{"properties":{"value":E("confirmed","unavailable")}}})
D["assessment"]=O({"assessment_id":S(),"project_id":S(),"stage":E("discovery","research"),"level":E("high","medium","low","not_evaluated"),"reason":S(),"claim_refs":ids(),"network_snapshot_id":N(S()),"assessed_at":N(date),"previous_assessment_id":N(S()),"inherited": {"type":"boolean"}})
D["icp"]=O({"criteria":A(O({"criterion":E("C1","C2","C3","C4"),"value":N({"type":"integer","minimum":0,"maximum":2}),"claim_refs":ids(),"reason":S()}),minItems=4,maxItems=4),"coverage":{"type":"integer","minimum":0,"maximum":4},"score":N({"type":"integer","minimum":0,"maximum":8})})
D["intent"]=O({"intent_id":S(),"project_id":S(),"goal":N(S()),"state":E("declared","unknown"),"origin":E("real","synthetic"),"source_ref":N(S())})
for n in ("interest","preference","constraint"):
 D[n]=O({n+"_id":S(),"project_id":S(),"description":S(),"origin":E("real","synthetic"),"source_ref":S(),**({"hard":{"type":"boolean"}} if n=="constraint" else {})})
D["behavior_event"]=O({"event_id":S(),"project_id":S(),"event_type":S(),"occurred_at":date,"origin":E("real","synthetic"),"source_ref":S()})
D["behavior_inference"]=O({"inference_id":S(),"project_id":S(),"hypothesis":S(),"event_refs":ids()})
D["readiness"]=O({"level":E("high","medium","low","not_evaluated"),"reason":S(),"source_refs":ids(),"checked_at":N(date)})
D["profile"]=O({"project_id":S(),"snapshot_id":S(),"origin":E("real","synthetic"),"identity_status":E("confirmed","uncertain","conflicting"),"qa":R("qa"),"gate":R("gate"),"claim_ids":ids(),"network_assessment_id":N(S()),"research_readiness":N(R("readiness")),"icp":N(R("icp"))})
D["context"]=O({"snapshot_id":S(),"profiles":A(R("profile")),"claims":A(R("claim")),"sources":A(R("source")),"evidence":A(R("evidence")),"network_assessments":A(R("assessment")),"intents":A(R("intent")),"interests":A(R("interest")),"preferences":A(R("preference")),"constraints":A(R("constraint")),"behavior_events":A(R("behavior_event")),"behavior_inferences":A(R("behavior_inference")),"taxonomy_entries":A(O({"kind":E("competency","resource","product","service","tag"),"code":S(),"status":E("active","pilot","deprecated")})),"segment_codes":ids()})
D["basis"]=O({"fact_refs":ids(),"hypotheses":A(S()),"unknowns":A(S())})
D["candidate"]=O({"project_id":S(),"rank":{"type":"integer","minimum":1},"basis":R("basis"),"explanation":S(),"status":C("potential")})
D["concept"]=O({"concept_id":S(),"participant_ids":A(S(),minItems=2,uniqueItems=True),"title":S(),"description":S(),"benefits":A(O({"project_id":S(),"hypothesis":S()}),minItems=2),"basis":R("basis"),"required_resources":A(O({"claim_id":S(),"availability":E("confirmed","not_confirmed","unavailable"),"material":{"type":"boolean"}})),"status":C("draft_hypothesis")})
D["finding"]=O({"code":S(),"severity":E("info","warning","critical"),"message":S(),"claim_refs":ids(),"type":E("unsupported","constraint_violation","fabricated_consent","unknown_availability","other")})
D["review_item"]=O({"review_id":S(),"project_id":S(),"stage":E("discovery","research","structured_profiles"),"subject_version":S(),"execution_status":E("open","waiting_owner","researching","rechecking","closed","historical_example"),"issue":R("issue"),"evidence_refs":ids(),"owner_decision":N(E("unchanged","research_more","new_source","recheck"))})
(P/"common.schema.json").write_text(json.dumps({"$schema":draft,"$id":base+"common:"+ver,"$defs":D},indent=2,ensure_ascii=False)+"\n")
contracts={
"research":(O({"stage":E("discovery","research","structured_profiles"),"project_id":S(),"source_refs":ids(),"previous_gate":N(R("gate")),"context":R("context")}),O({"project_id":S(),"stage":E("discovery","research","structured_profiles"),"context":R("context"),"qa":R("qa"),"review_items":A(R("review_item"))})),
"matching":(O({"context":R("context"),"requester_id":S(),"candidate_ids":ids(),"mode":E("exploration","intent_based")}),O({"requester_id":S(),"candidates":A(R("candidate"))})),
"ideation":(O({"context":R("context"),"participant_ids":A(S(),minItems=2,uniqueItems=True),"matching_run_id":S(),"mode":E("exploration","intent_based")}),O({"concepts":A(R("concept"))})),
"validation":(O({"context":R("context"),"concept":R("concept"),"ideation_run_id":S()}),O({"concept_id":S(),"verdict":E("pass","revise","reject"),"findings":A(R("finding")),"basis":R("basis")}))}
for name,(inp,out) in contracts.items():
 common={"run_id":S(),"component":C(name),"version":R("version")}
 request=O({**common,"message_type":C("request"),"input":inp})
 response=O({**common,"message_type":C("response"),"status":E("ok","needs_input","error"),"result":N(out),"evidence":ids(),"assumptions":A(S()),"warnings":A(R("issue")),"errors":A(R("issue"))})
 response["allOf"]=[{"if":{"properties":{"status":C("ok")}},"then":{"properties":{"result":out,"errors":{"maxItems":0}}},"else":{"properties":{"result":{"type":"null"}}}},{"if":{"properties":{"status":C("error")}},"then":{"properties":{"errors":{"minItems":1}}}},{"if":{"properties":{"status":C("needs_input")}},"then":{"properties":{"warnings":{"minItems":1},"errors":{"maxItems":0}}}}]
 schema={"$schema":draft,"$id":base+name+":"+ver,"$defs":{"request":request,"response":response},"oneOf":[{"$ref":"#/$defs/request"},{"$ref":"#/$defs/response"}]}
 (P/(name+".schema.json")).write_text(json.dumps(schema,indent=2,ensure_ascii=False)+"\n")

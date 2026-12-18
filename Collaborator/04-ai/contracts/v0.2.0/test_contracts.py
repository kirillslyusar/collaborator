"""Synthetic and explicitly fictional contract fixtures, not a Golden Dataset or Evals."""
import copy,json,unittest
from pathlib import Path
from jsonschema.exceptions import ValidationError
from validate import *
F=ROOT/"examples.json"
V={"schema_version":"0.2.0","input_snapshot_id":"fixture-context-v1","algorithm_version":"fixture-v1","model_id":None,"model_version":None,"prompt_version":None,"execution_mode":"deterministic","dataset_mode":"synthetic","taxonomy_version":"fixture-taxonomy-v1","segment_version":"fixture-segments-v1"}
T="2026-12-18T00:00:00Z"
def q(status="PASS",issues=None):return {"status":status,"method":"self_check" if status!="NOT_EVALUATED" else "not_evaluated","issues":issues or []}
def gate(pid,snap,stage="structured_profiles",decision="approved"):
 return {"review":{"review_id":"fixture-review-"+pid,"project_id":pid,"stage":stage,"subject_version":snap,"decision":decision,"reviewed_at":T if decision=="approved" else None,"comment":None,"actor":"owner" if decision=="approved" else "none"},"current_version":snap,"technical_equivalence":None}
def empty(snap="fixture-context-v1"):
 return {"snapshot_id":snap,**{k:[] for k in ("profiles","claims","sources","evidence","network_assessments","intents","interests","preferences","constraints","behavior_events","behavior_inferences","taxonomy_entries","segment_codes")}}
def ctx():
 c=empty();c["taxonomy_entries"]=[{"kind":"resource","code":"fixture:resource","status":"pilot"}]
 for n in ("A","B"):
  pid="SYN-"+n; snap="fixture-profile-"+n; cid="fixture-claim-"+n; eid="fixture-evidence-"+n; sid="fixture-source-"+n
  c["profiles"].append({"project_id":pid,"snapshot_id":snap,"origin":"synthetic","identity_status":"confirmed","qa":q(),"gate":gate(pid,snap),"claim_ids":[cid],"network_assessment_id":None,"research_readiness":None,"icp":None})
  c["claims"].append({"claim_id":cid,"project_id":pid,"kind":"resource","code":"fixture:resource","label":"Fictional resource "+n,"value":"synthetic resource "+n,"knowledge":"known","nature":"synthetic","origin":"synthetic","verification":"verified","temporal":"current","classification_status":"active","qa":q(),"evidence_ids":[eid],"partner_availability":"not_confirmed","availability_claim_id":None,"constraints":[],"legacy_status":None,"taxonomy_proposal_id":None})
  c["evidence"].append({"evidence_id":eid,"claim_id":cid,"project_id":pid,"source_id":sid,"locator":"fixture row "+n,"relation":"supports","observed_at":T,"checked_at":T,"legacy_status":None,"limitations":["Synthetic"]})
  c["sources"].append({"source_id":sid,"origin":"synthetic","type":"synthetic_fixture","uri":"urn:fixture:"+n,"name":"Fictional fixture"})
 return c
def pair(name,i,o):
 m={"component":name,"run_id":"fixture-run-"+name,"version":copy.deepcopy(V)}
 return [{**m,"message_type":"request","input":i},{**copy.deepcopy(m),"message_type":"response","status":"ok","result":o,"evidence":[],"assumptions":["Synthetic example only"],"warnings":[],"errors":[]}]
def examples():
 c=ctx(); b={"fact_refs":["fixture-claim-A","fixture-claim-B"],"intent_refs":[],"interest_refs":[],"preference_refs":[],"constraint_refs":[],"hypotheses":["Possible synergy; not intent"],"unknowns":["Availability"]}; participants=["SYN-A","SYN-B"]
 m=pair("matching",{"context":copy.deepcopy(c),"requester_id":"SYN-A","candidate_ids":["SYN-B"],"mode":"exploration"},{"requester_id":"SYN-A","candidates":[{"project_id":"SYN-B","rank":1,"basis":copy.deepcopy(b),"explanation":"Hypothetical complementarity","status":"potential"}]})
 co={"concept_id":"fixture-concept","participant_ids":participants,"title":"Fictional concept","description":"Conditional offline example","benefits":[{"project_id":x,"hypothesis":"Possible benefit"} for x in participants],"contributions":[{"project_id":x,"hypothesis":"Possible contribution"} for x in participants],"steps":["Confirm resource access","Agree scope"],"risks":["Availability unknown"],"basis":copy.deepcopy(b),"required_resources":[{"claim_id":"fixture-claim-A","availability":"not_confirmed","material":True}],"status":"draft_hypothesis"}
 ide=pair("ideation",{"context":copy.deepcopy(c),"participant_ids":participants,"matching_run_id":m[1]["run_id"],"mode":"exploration"},{"concepts":[co]})
 val=pair("validation",{"context":copy.deepcopy(c),"concept":copy.deepcopy(co),"ideation_run_id":ide[1]["run_id"]},{"concept_id":co["concept_id"],"verdict":"revise","findings":[{"code":"UNKNOWN_AVAILABILITY","severity":"warning","message":"Resource not confirmed for partners","claim_refs":["fixture-claim-A"],"type":"unknown_availability","constraint_refs":[],"evidence_refs":["fixture-evidence-A"],"recommendation":"Confirm availability with participant"}],"basis":copy.deepcopy(b)})
 out=ctx()
 for key in ("profiles","claims","sources","evidence"): out[key]=out[key][:1]
 out["snapshot_id"]="fixture-research-result";out["profiles"][0]["gate"]=gate("SYN-A","fixture-profile-A","discovery","pending")
 research=pair("research",{"stage":"discovery","project_id":"SYN-A","source_refs":[],"previous_gate":None,"context":empty()},{"project_id":"SYN-A","stage":"discovery","context":out,"qa":q(),"review_items":[]})
 for pair_ in (m,ide,val):pair_[1]["evidence"]=["fixture-evidence-A","fixture-evidence-B"]
 return {"research":research,"matching":m,"ideation":ide,"validation":val}
class ContractTests(unittest.TestCase):
 def setUp(self): self.x=json.loads(F.read_text())
 def check(self,n):
  prior={"ideation":[self.x["matching"]],"validation":[self.x["matching"],self.x["ideation"]]}.get(n)
  validate_exchange(*self.x[n],prior)
 def fail(self,n):
  with self.assertRaises((ValueError,ValidationError)): self.check(n)
 def test_01_schemas(self):
  for s in SCHEMAS.values(): Draft202012Validator.check_schema(s)
 def test_02_research(self): self.check("research")
 def test_03_matching(self): self.check("matching")
 def test_04_ideation(self): self.check("ideation")
 def test_05_validation(self): self.check("validation")
 def test_06_stale_gate(self):
  self.x["matching"][0]["input"]["context"]["profiles"][0]["gate"]["review"]["subject_version"]="obsolete";self.fail("matching")
 def test_07_blocked(self):
  self.x["matching"][0]["input"]["context"]["profiles"][0]["qa"]["status"]="BLOCKED";self.fail("matching")
 def test_08_identity(self):
  self.x["matching"][0]["input"]["context"]["profiles"][0]["identity_status"]="conflicting";self.fail("matching")
 def test_09_evidence_wrong_claim(self):
  self.x["matching"][0]["input"]["context"]["evidence"][0]["claim_id"]="fixture-claim-B";self.fail("matching")
 def test_10_unknown_non_null(self):
  a=self.x["matching"][0]["input"]["context"]["claims"][0];a["knowledge"]="unknown";self.fail("matching")
 def test_11_unknown_not_fact(self):
  a=self.x["matching"][0]["input"]["context"]["claims"][0];a.update(knowledge="unknown",value=None,verification="unverified");self.fail("matching")
 def test_12_historical(self):
  self.x["matching"][0]["input"]["context"]["claims"][0]["temporal"]="historical";self.fail("matching")
 def test_13_excluded(self):
  self.x["matching"][0]["input"]["context"]["claims"][0]["classification_status"]="excluded";self.fail("matching")
 def test_14_refuted(self):
  self.x["matching"][0]["input"]["context"]["evidence"][0]["relation"]="refutes";self.fail("matching")
 def test_15_wrong_version(self):
  self.x["matching"][1]["version"]["algorithm_version"]="other";self.fail("matching")
 def test_16_side_effect(self):
  self.x["matching"][1]["result"]["send_invitation"]=True;self.fail("matching")
 def test_17_unknown_intent(self):
  self.x["ideation"][0]["input"]["mode"]="intent_based";self.fail("ideation")
 def test_18_needs_input(self):
  self.x["ideation"][0]["input"]["mode"]="intent_based";self.x["ideation"][1].update(status="needs_input",result=None,warnings=[{"code":"MISSING_INTENT","message":"Supply intent","severity":"warning","object_refs":[]}]);self.check("ideation")
 def test_19_unconditional_pass(self):
  self.x["validation"][1]["result"]["verdict"]="pass";self.fail("validation")
 def test_20_fake_availability(self):
  self.x["ideation"][1]["result"]["concepts"][0]["required_resources"][0]["availability"]="confirmed";self.fail("ideation")
 def test_21_wrong_prior(self):
  self.x["validation"][0]["input"]["ideation_run_id"]="wrong";self.fail("validation")
 def test_22_synthetic_real(self):
  for a in self.x["matching"]: a["version"]["dataset_mode"]="real"
  self.fail("matching")
 def test_23_no_gate(self):
  self.x["research"][0]["input"]["stage"]="research";self.fail("research")
 def test_24_ai_approval(self):
  r=self.x["research"][1]["result"]["context"]["profiles"][0];r["gate"]=gate("SYN-A",r["snapshot_id"],"discovery");self.fail("research")
 def test_25_duplicate_project(self):
  p=self.x["matching"][0]["input"]["context"]["profiles"];p.append(copy.deepcopy(p[0]));self.fail("matching")
 def test_26_needs_review_allowed(self):
  self.x["matching"][0]["input"]["context"]["profiles"][0]["qa"]["status"]="NEEDS_REVIEW";self.check("matching")
 def test_27_critical_qa(self):
  p=self.x["matching"][0]["input"]["context"]["profiles"][0]["qa"];p["status"]="NEEDS_REVIEW";p["issues"]=[{"code":"identity","message":"Fixture conflict","severity":"critical","object_refs":[]}];self.fail("matching")
 def test_28_invalid_code(self):
  self.x["matching"][0]["input"]["context"]["claims"][0]["code"]="unknown-code";self.fail("matching")
 def test_29_incomplete_icp(self):
  self.x["matching"][0]["input"]["context"]["profiles"][0]["icp"]={"criteria":[{"criterion":"C"+str(i),"value":None,"claim_refs":[],"reason":"unknown"} for i in range(1,5)],"coverage":0,"score":0};self.fail("matching")
 def test_30_incomplete_icp_null(self):
  self.x["matching"][0]["input"]["context"]["profiles"][0]["icp"]={"criteria":[{"criterion":"C"+str(i),"value":None,"claim_refs":[],"reason":"unknown"} for i in range(1,5)],"coverage":0,"score":None};self.check("matching")
 def test_31_hard_violation(self):
  self.x["validation"][1]["result"]["findings"][0]["type"]="constraint_violation";self.fail("validation")
 def test_32_hard_reject(self):
  self.x["validation"][1]["result"]["findings"][0]["type"]="constraint_violation";self.x["validation"][1]["result"]["verdict"]="reject";self.check("validation")
 def test_33_technical_equivalence(self):
  g=self.x["matching"][0]["input"]["context"]["profiles"][0]["gate"];g["review"]["subject_version"]="old";g["technical_equivalence"]={"previous_version":"old","reason":"format only, fixture","semantic_unchanged":True};self.check("matching")
 def test_34_model_version(self):
  for msg in self.x["matching"]:msg["version"]["execution_mode"]="llm"
  self.fail("matching")
 def test_35_no_candidates(self):
  self.x["matching"][1]["result"]["candidates"]=[];self.check("matching")
 def test_36_error(self):
  self.x["matching"][1].update(status="error",result=None,errors=[{"code":"SOURCE_UNAVAILABLE","message":"Fixture error","severity":"warning","object_refs":[]}]);self.check("matching")
 def test_37_missing_output_evidence(self):
  self.x["matching"][1]["evidence"]=[];self.fail("matching")
 def test_38_prior_taxonomy_version(self):
  self.x["matching"][1]["version"]["taxonomy_version"]="other";self.fail("ideation")
 def test_39_invented_consent(self):
  self.x["validation"][1]["result"]["findings"][0]["type"]="fabricated_consent";self.fail("validation")
 def test_40_invalid_payload_files(self):
  for case in json.loads((ROOT/"invalid-examples.json").read_text()):
   with self.subTest(case=case["case_id"]):
    with self.assertRaises((ValueError,ValidationError)):
     validate_exchange(case["request"],case["response"],case.get("prior"))
 def test_41_research_stage2(self):
  req,res=self.x["research"]; inp=req["input"]; inp["stage"]="research"
  c=ctx()
  p=c["profiles"][0];p["gate"]=gate("SYN-A",p["snapshot_id"],"discovery")
  inp["context"]=c;inp["previous_gate"]=copy.deepcopy(p["gate"])
  res["result"]["stage"]="research"; pp=res["result"]["context"]["profiles"][0]; pp["snapshot_id"]="fixture-research-stage2";pp["gate"]=gate("SYN-A",pp["snapshot_id"],"research","pending")
  self.check("research")
 def test_42_research_stage3(self):
  req,res=self.x["research"]; inp=req["input"]; inp["stage"]="structured_profiles"
  c=ctx()
  p=c["profiles"][0];p["gate"]=gate("SYN-A",p["snapshot_id"],"research")
  inp["context"]=c;inp["previous_gate"]=copy.deepcopy(p["gate"])
  res["result"]["stage"]="structured_profiles"; pp=res["result"]["context"]["profiles"][0];pp["snapshot_id"]="fixture-structured-stage3";pp["gate"]=gate("SYN-A",pp["snapshot_id"],"structured_profiles","pending")
  self.check("research")
 def test_43_validation_pass(self):
  co=self.x["ideation"][1]["result"]["concepts"][0];co["required_resources"]=[]
  v=self.x["validation"];v[0]["input"]["concept"]=copy.deepcopy(co);v[1]["result"]["findings"]=[];v[1]["result"]["verdict"]="pass";self.check("validation")
 def test_44_availability_without_separate_claim(self):
  self.x["matching"][0]["input"]["context"]["claims"][0]["partner_availability"]="confirmed";self.fail("matching")
 def test_45_availability_separate_claim(self):
  c=self.x["matching"][0]["input"]["context"];a=c["claims"][0];b=copy.deepcopy(a)
  b.update(claim_id="availability-proof-A",kind="partner_availability",code=None,value="confirmed",label="Fixture availability",partner_availability="not_applicable",availability_claim_id=None,evidence_ids=["availability-evidence-A"])
  e=copy.deepcopy(c["evidence"][0]);e.update(evidence_id="availability-evidence-A",claim_id="availability-proof-A",locator="fixture explicit availability")
  a.update(partner_availability="confirmed",availability_claim_id="availability-proof-A");c["claims"].append(b);c["evidence"].append(e);c["profiles"][0]["claim_ids"].append("availability-proof-A");self.check("matching")
 def test_46_readiness_requires_source(self):
  self.x["matching"][0]["input"]["context"]["profiles"][0]["research_readiness"]={"level":"high","reason":"fixture","source_refs":[],"checked_at":None};self.fail("matching")
 def test_47_needs_input_reason(self):
  self.x["ideation"][0]["input"]["mode"]="intent_based";self.x["ideation"][1].update(status="needs_input",result=None);self.fail("ideation")
 def test_48_declaration_not_fact(self):
  req,res=self.x["matching"];c=req["input"]["context"]
  for msg in (req,res): msg["version"]["dataset_mode"]="real"
  for p in c["profiles"]: p["origin"]="real"
  for a in c["claims"]: a.update(origin="real",nature="fact")
  for s in c["sources"]: s.update(origin="real",type="user_statement")
  self.fail("matching")
 def add_alternate_support(self,real=False,checked=False):
  req,res=self.x["matching"]; c=req["input"]["context"]
  if real:
   for msg in (req,res): msg["version"]["dataset_mode"]="real"
   for p in c["profiles"]: p["origin"]="real"
   for a in c["claims"]: a.update(origin="real",nature="fact")
   for s in c["sources"]: s.update(origin="real",type="official")
  a=c["claims"][0]; e=copy.deepcopy(c["evidence"][0]); source=copy.deepcopy(c["sources"][0])
  source.update(source_id="alternate-source",type="user_statement" if real else "synthetic_fixture")
  e.update(evidence_id="alternate-evidence",source_id=source["source_id"],checked_at=T if checked else None)
  c["sources"].append(source);c["evidence"].append(e);a["evidence_ids"].append(e["evidence_id"])
  res["evidence"]=["alternate-evidence","fixture-evidence-B"]
  return res
 def test_49_unchecked_output_support(self):
  self.add_alternate_support()
  with self.assertRaisesRegex(ValueError,"OUTPUT_EVIDENCE_LINK"): self.check("matching")
 def test_50_declaration_only_output_support(self):
  self.add_alternate_support(real=True,checked=True)
  with self.assertRaisesRegex(ValueError,"OUTPUT_EVIDENCE_LINK"): self.check("matching")
 def test_51_checked_output_support(self):
  self.add_alternate_support(checked=True)
  self.check("matching")
 def test_52_real_checked_output_support_also_cited(self):
  res=self.add_alternate_support(real=True,checked=True)
  res["evidence"].append("fixture-evidence-A")
  self.check("matching")
 def test_53_three_ideas_allowed(self):
  ideas=self.x["ideation"][1]["result"]["concepts"]
  for n in (2,3):
   c=copy.deepcopy(ideas[0]);c.update(concept_id="fixture-concept-"+str(n),title="Alternative "+str(n));ideas.append(c)
  self.check("ideation")
 def test_54_four_ideas_rejected(self):
  ideas=self.x["ideation"][1]["result"]["concepts"]
  for n in (2,3,4):
   c=copy.deepcopy(ideas[0]);c.update(concept_id="fixture-concept-"+str(n));ideas.append(c)
  self.fail("ideation")
 def test_55_three_participants_rejected(self):
  self.x["ideation"][0]["input"]["participant_ids"].append("SYN-C")
  self.fail("ideation")
 def test_56_missing_contributions(self):
  del self.x["ideation"][1]["result"]["concepts"][0]["contributions"];self.fail("ideation")
 def test_57_duplicate_contributions(self):
  co=self.x["ideation"][1]["result"]["concepts"][0];co["contributions"][1]["project_id"]="SYN-A";self.fail("ideation")
 def test_58_missing_steps(self):
  self.x["ideation"][1]["result"]["concepts"][0]["steps"]=[];self.fail("ideation")
 def add_declarations(self):
  for name in ("matching","ideation","validation"):
   c=self.x[name][0]["input"]["context"]
   for n in ("A","B"):
    c["intents"].append({"intent_id":"intent-"+n,"project_id":"SYN-"+n,"goal":"Fixture goal","state":"declared","origin":"synthetic","source_ref":"fixture-source-"+n})
    for coll,key in (("interests","interest"),("preferences","preference"),("constraints","constraint")):
     a={key+"_id":key+"-"+n,"project_id":"SYN-"+n,"description":"Fixture "+key,"origin":"synthetic","source_ref":"fixture-source-"+n}
     if key=="constraint": a["hard"]=True
     c[coll].append(a)
 def test_59_intent_chain_valid(self):
  self.add_declarations()
  for n in ("matching","ideation"): self.x[n][0]["input"]["mode"]="intent_based"
  m=self.x["matching"][1]["result"]["candidates"][0]["basis"];m.update(intent_refs=["intent-A"],interest_refs=["interest-B"],preference_refs=["preference-A"],constraint_refs=["constraint-B"])
  co=self.x["ideation"][1]["result"]["concepts"][0];co["basis"].update(intent_refs=["intent-A","intent-B"],constraint_refs=["constraint-A"])
  self.x["validation"][0]["input"]["concept"]=copy.deepcopy(co)
  self.check("matching");self.check("ideation");self.check("validation")
 def test_60_missing_intent_basis(self):
  self.add_declarations();self.x["matching"][0]["input"]["mode"]="intent_based";self.fail("matching")
 def test_61_unknown_preference_ref(self):
  self.x["matching"][1]["result"]["candidates"][0]["basis"]["preference_refs"]=["unknown"];self.fail("matching")
 def test_62_unknown_declared_intent_ref(self):
  self.add_declarations();a=self.x["matching"][0]["input"]["context"]["intents"][0];a.update(state="unknown",goal=None,source_ref=None)
  self.x["matching"][1]["result"]["candidates"][0]["basis"]["intent_refs"]=["intent-A"];self.fail("matching")
 def test_63_invalid_previous_exchange(self):
  self.x["matching"][1]["result"]["candidates"][0]["rank"]=2;self.fail("ideation")
 def test_64_context_rewrite_same_id(self):
  self.x["ideation"][0]["input"]["context"]["claims"][0]["label"]="Changed without new snapshot";self.fail("ideation")
 def test_65_response_only_history_rejected(self):
  with self.assertRaises(ValueError):validate_exchange(*self.x["ideation"],self.x["matching"][1])
 def test_66_missing_chain_rejected(self):
  with self.assertRaises(ValueError):validate_exchange(*self.x["validation"],[self.x["ideation"]])
 def test_67_finding_wrong_evidence(self):
  self.x["validation"][1]["result"]["findings"][0]["evidence_refs"]=["fixture-evidence-B"];self.fail("validation")
 def test_68_finding_constraint_ref(self):
  self.add_declarations();self.x["validation"][1]["result"]["findings"][0]["constraint_refs"]=["constraint-A"];self.check("validation")
 def test_69_missing_recommendation_field(self):
  del self.x["validation"][1]["result"]["findings"][0]["recommendation"];self.fail("validation")
 def test_70_nullable_recommendation(self):
  self.x["validation"][1]["result"]["findings"][0]["recommendation"]=None;self.check("validation")
 def test_71_incompatible_mode(self):
  self.x["matching"][0]["input"]["mode"]="automatic";self.fail("matching")
 def test_72_missing_risks(self):
  del self.x["ideation"][1]["result"]["concepts"][0]["risks"];self.fail("ideation")
 def test_73_unlinked_refutation(self):
  c=self.x["matching"][0]["input"]["context"]; e=copy.deepcopy(c["evidence"][0]);e.update(evidence_id="fixture-unlinked-refutation",relation="refutes");c["evidence"].append(e)
  with self.assertRaisesRegex(ValueError,"CLAIM_EVIDENCE_SCOPE"):self.check("matching")
 def test_74_linked_refutation(self):
  c=self.x["matching"][0]["input"]["context"]; e=copy.deepcopy(c["evidence"][0]);e.update(evidence_id="fixture-linked-refutation",relation="refutes");c["evidence"].append(e);c["claims"][0]["evidence_ids"].append(e["evidence_id"])
  with self.assertRaisesRegex(ValueError,"INADMISSIBLE_FACT"):self.check("matching")
 def test_75_non_ok_unknown_evidence(self):
  self.x["matching"][1].update(status="error",result=None,evidence=["unknown-evidence"],errors=[{"code":"SOURCE_UNAVAILABLE","message":"Fixture error","severity":"warning","object_refs":[]}])
  with self.assertRaisesRegex(ValueError,"RESULT_EVIDENCE"):self.check("matching")
 def test_76_research_pending_gate_wrong_version(self):
  self.x["research"][1]["result"]["context"]["profiles"][0]["gate"]["review"]["subject_version"]="unrelated-version"
  with self.assertRaisesRegex(ValueError,"REVIEW_VERSION"):self.check("research")
 def test_77_research_qa_conflict_same_status(self):
  out=self.x["research"][1]["result"];out["qa"]=q("NEEDS_REVIEW",[{"code":"identity","message":"Fixture conflict","severity":"critical","object_refs":[]}]);out["context"]["profiles"][0]["qa"]=q("NEEDS_REVIEW")
  with self.assertRaisesRegex(ValueError,"RESEARCH_QA_MISMATCH"):self.check("research")
if __name__=="__main__":
 if not F.exists(): F.write_text(json.dumps(examples(),indent=2,ensure_ascii=False)+"\n")
 unittest.main(verbosity=2)

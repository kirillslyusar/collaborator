"""D90 regression tests: all provider responses injected, no external calls."""
import json
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from unittest.mock import patch
import live_review_v03 as d
import compact_dto as dto
from test_live_review import wire_reply

def basis(ids=(),goals=(),formats=()):
    return {"attribute_ids":list(ids),"goal_ids":list(goals),"format_ids":list(formats),
            "hypotheses":["Test hypothesis"],"unknowns":["Test unknown"]}
def good(scope,material=False):
    a,b=[next(x for x in scope["research_attributes"] if x["project_id"]==p["project_id"])
         for p in scope["participants"]]
    refs=[a["attribute_id"],b["attribute_id"]];resources=[]
    if material:
        r=next(x for x in scope["research_attributes"] if x["kind"]=="resource")
        if r["attribute_id"] not in refs:refs.append(r["attribute_id"])
        resources=[{"attribute_id":r["attribute_id"],"material":True}]
    return {"status":"ok","reason":None,"issues":[],"result":{
        "title":"Test title","description":"Test proposal","benefit_a":"Test benefit A","benefit_b":"Test benefit B",
        "contribution_a":"Test A","contribution_b":"Test B","steps":["Test step"],"risks":["Test risk"],
        "resources":resources,"basis":basis(refs)}}
def verdict(kind="revise",findings=None):
    return {"status":"ok","reason":None,"issues":[],"result":{"verdict":kind,"findings":findings or [],"basis":basis()}}
def no_idea():
    return {"status":"ok","reason":"No supported idea","issues":[],"result":None}

class D90Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets=d.load_packets();cls.ps=d.prompts();cls.scope=d.scoped_payload(cls.packets[0])
    def test_preflight(self):
        r=d.preflight(self.packets,self.ps)
        self.assertEqual(r,json.loads((d.ROOT/"preflight-d90.json").read_text()))
        self.assertEqual(r["max_attempts"],2);self.assertEqual(r["combined_local_worst_estimate_rub"],"15.7961")
        self.assertEqual(r["external_calls"],0);self.assertEqual(len(r["pair_estimates"]),1)
    def test_scope_only_one(self):
        with self.assertRaisesRegex(d.Rejected,"PAIR_SCOPE"):d.preflight(d.load_all_packets(),self.ps)
    def test_prompt_tamper(self):
        with self.assertRaisesRegex(d.Rejected,"PROMPT_HASH"):d.preflight(self.packets,{**self.ps,"ideation":"changed"})
    def test_assemble_maps_ids_evidence(self):
        x=good(self.scope)
        goal=next(z["ref_id"] for z in self.scope["synthetic_declarations"] if z["kind"]=="goal")
        x["result"]["basis"]["goal_ids"]=[goal]
        b=dto.assemble("ideation",x,self.scope)
        c=b["result"]["concepts"][0]
        self.assertEqual(c["participant_ids"],[p["project_id"] for p in self.scope["participants"]])
        self.assertEqual(c["benefits"][0]["hypothesis"],x["result"]["benefit_a"])
        self.assertEqual(c["basis"]["intent_refs"],[goal])
        refs=c["basis"]["fact_refs"]
        self.assertEqual(set(b["evidence"]),{a["evidence_id"] for a in self.scope["research_attributes"] if a["attribute_id"] in refs})
        self.assertEqual(c["concept_id"],dto.assemble("ideation",x,self.scope)["result"]["concepts"][0]["concept_id"])
        self.assertEqual(c["status"],"draft_hypothesis")
    def test_resource_availability_from_input(self):
        x=good(self.scope,True);c=dto.assemble("ideation",x,self.scope)["result"]["concepts"][0]
        res=c["required_resources"][0];a=next(a for a in self.scope["research_attributes"] if a["attribute_id"]==res["claim_id"])
        self.assertEqual(res["availability"],a["partner_availability"])
        self.assertNotEqual(res["availability"],"confirmed")
        with self.assertRaisesRegex(d.Rejected,"MATERIAL_UNKNOWN"):dto.assemble("validation",verdict("pass"),self.scope,c)
    def test_missing_field_diagnostic(self):
        x=good(self.scope);del x["result"]["benefit_a"]
        with self.assertRaises(dto.SchemaRejected) as caught:dto.assemble("ideation",x,self.scope)
        self.assertTrue(any("benefit_a" in e.get("missing_fields",[]) and e["path"]=="/result" for e in caught.exception.details))
    def test_type_diagnostic_no_values(self):
        x=good(self.scope);x["result"]["benefit_b"]={"SECRET_SENTINEL":"SECRET_SENTINEL"}
        with self.assertRaises(dto.SchemaRejected) as caught:dto.assemble("ideation",x,self.scope)
        self.assertIn("/result/benefit_b",str(caught.exception.details));self.assertNotIn("SECRET_SENTINEL",str(caught.exception.details))
    def test_wrong_enum(self):
        x=verdict("SECRET_SENTINEL");c=dto.assemble("ideation",good(self.scope),self.scope)["result"]["concepts"][0]
        with self.assertRaises(dto.SchemaRejected) as caught:dto.assemble("validation",x,self.scope,c)
        self.assertNotIn("SECRET_SENTINEL",str(caught.exception.details))
        self.assertTrue(any(e["keyword"]=="enum" for e in caught.exception.details))
    def test_extra_key_redacted(self):
        x=good(self.scope);x["result"]["SECRET_SENTINEL"]="SECRET_SENTINEL"
        with self.assertRaises(dto.SchemaRejected) as caught:dto.assemble("ideation",x,self.scope)
        self.assertNotIn("SECRET_SENTINEL",str(caught.exception.details))
        self.assertTrue(any(e["keyword"]=="additionalProperties" for e in caught.exception.details))
    def test_blank_semantic(self):
        x=good(self.scope);x["result"]["description"]=" "
        with self.assertRaises(dto.SchemaRejected):dto.assemble("ideation",x,self.scope)
    def test_attribute_scope(self):
        x=good(self.scope);x["result"]["basis"]["attribute_ids"].append("UNRELATED")
        with self.assertRaisesRegex(d.Rejected,"ATTRIBUTE_SCOPE"):dto.assemble("ideation",x,self.scope)
    def test_bilateral(self):
        x=good(self.scope);x["result"]["basis"]["attribute_ids"].pop()
        with self.assertRaisesRegex(d.Rejected,"BILATERAL_BASIS"):dto.assemble("ideation",x,self.scope)
    def test_wrong_intent_kind(self):
        x=good(self.scope);x["result"]["basis"]["goal_ids"]=[next(z["ref_id"] for z in self.scope["synthetic_declarations"] if z["kind"]=="format")]
        with self.assertRaisesRegex(d.Rejected,"SYNTHETIC_REF_SCOPE"):dto.assemble("ideation",x,self.scope)
    def test_fabricated_resource_field(self):
        x=good(self.scope,True);x["result"]["resources"][0]["availability"]="confirmed"
        with self.assertRaises(dto.SchemaRejected):dto.assemble("ideation",x,self.scope)
    def test_unknown_issue_ref(self):
        x=good(self.scope);x["issues"]=[{"severity":"warning","message":"test","refs":["UNRELATED"]}]
        with self.assertRaisesRegex(d.Rejected,"ISSUE_SCOPE"):dto.assemble("ideation",x,self.scope)
    def test_no_idea(self):
        b=dto.assemble("ideation",no_idea(),self.scope);self.assertEqual(b["result"]["concepts"],[])
        self.assertEqual(b["assumptions"],["No supported idea"])
        x=no_idea();x["reason"]=None
        with self.assertRaisesRegex(d.Rejected,"EMPTY_IDEATION_REASON"):dto.assemble("ideation",x,self.scope)
    def test_non_ok(self):
        x={"status":"needs_input","reason":"Missing information","issues":[{"severity":"warning","message":"Test","refs":[]}],"result":None}
        b=dto.assemble("ideation",x,self.scope);self.assertEqual(b["status"],"needs_input");self.assertEqual(b["warnings"][0]["message"],"Test")
        x["issues"]=[]
        with self.assertRaisesRegex(d.Rejected,"DTO_NON_OK_DETAILS"):dto.assemble("ideation",x,self.scope)
    def test_validation_evidence(self):
        c=dto.assemble("ideation",good(self.scope),self.scope)["result"]["concepts"][0];a=self.scope["research_attributes"][0]
        f={"type":"unsupported","severity":"warning","message":"test","attribute_ids":[a["attribute_id"]],"recommendation":"test"}
        b=dto.assemble("validation",verdict("revise",[f]),self.scope,c)
        self.assertEqual(b["result"]["concept_id"],c["concept_id"])
        self.assertEqual(b["result"]["findings"][0]["evidence_refs"],[a["evidence_id"]])
        self.assertIn(a["evidence_id"],b["evidence"])
        with self.assertRaisesRegex(d.Rejected,"MATERIAL_UNKNOWN_OR_UNSUPPORTED"):dto.assemble("validation",verdict("pass",[f]),self.scope,c)
    def execute(self,send,check):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);j=p/"ledger";o=p/"report.json"
            r=d.run(self.packets,self.ps,"test_folder",j,o,send)
            self.assertEqual(json.loads(o.read_text()),r);check(r,j,o)
    def test_two_calls_lease(self):
        calls=[]
        def send(w):
            s=json.loads(w["input"]);calls.append(s)
            self.assertEqual(s["dataset"],d.LABEL);self.assertEqual(w["max_output_tokens"],6000)
            self.assertNotIn("reasoning",w);self.assertNotIn("text",w)
            return wire_reply(verdict() if "concept" in s else good(s))
        def check(r,j,o):
            self.assertEqual(r["status"],"COMPLETED_DEV_REVIEW");self.assertEqual(len(calls),2)
            self.assertEqual(Decimal(r["combined_usage_estimate_rub"]),d.PRIOR+Decimal(r["observed_usage_estimate_rub"]))
            with self.assertRaises(FileExistsError):d.run(self.packets,self.ps,"test_folder",j,o.with_name("other.json"),send)
            self.assertEqual(len(calls),2)
        self.execute(send,check)
    def test_zero_one_call(self):
        self.execute(lambda w:wire_reply(no_idea()),lambda r,*_:self.assertEqual(len(r["attempts"]),1))
    def test_schema_failure_diagnostic_persisted(self):
        def send(w):
            x=good(json.loads(w["input"]));del x["result"]["benefit_a"];x["result"]["SECRET_SENTINEL"]="SECRET_SENTINEL";return wire_reply(x)
        def check(r,j,o):
            self.assertEqual(r["stop_reason"],"DTO_SCHEMA");self.assertEqual(len(r["attempts"]),1)
            a=r["attempts"][0];self.assertTrue(a["schema_diagnostics"]);self.assertIsNotNone(a["cost_rub"]);self.assertIsNone(a["output"])
            self.assertNotIn("SECRET_SENTINEL",o.read_text());self.assertNotIn("SECRET_SENTINEL",(j/"01-result.json").read_text())
        self.execute(send,check)
    def test_critical_stop(self):
        def send(w):
            s=json.loads(w["input"])
            if "concept" not in s:return wire_reply(good(s))
            f={"type":"fabricated_consent","severity":"critical","message":"test","attribute_ids":[],"recommendation":"remove"}
            return wire_reply(verdict("reject",[f]))
        def check(r,*_):
            self.assertEqual(r["stop_reason"],"CRITICAL_FINDING");self.assertEqual(len(r["attempts"]),2)
        self.execute(send,check)
    def test_usage_missing(self):
        self.execute(lambda w:json.dumps({"status":"completed"}),lambda r,*_:self.assertEqual(r["stop_reason"],"UNKNOWN_USAGE"))
    def test_incomplete_stops(self):
        self.execute(lambda w:json.dumps({"status":"incomplete","incomplete_details":{"reason":"max_output_tokens"},"usage":{"input_tokens":50,"output_tokens":6000}}),
                     lambda r,*_:self.assertEqual(r["stop_reason"],"INCOMPLETE_MAX_OUTPUT"))
    def test_over_cap(self):
        self.execute(lambda w:wire_reply(no_idea(),t=6001),lambda r,*_:self.assertEqual(r["stop_reason"],"USAGE_OVER_ESTIMATE"))
    def test_no_live_without_flags(self):
        with patch("sys.argv",["live_review_v03.py","--live"]),patch.object(d,"transport",side_effect=AssertionError("live")):
            self.assertEqual(d.main(),2)
if __name__=="__main__":unittest.main()

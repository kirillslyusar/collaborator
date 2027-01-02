"""D91 offline tests on pinned dev pair and fake network replies."""
import json
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from unittest.mock import patch
import live_review_v04 as d
import compact_dto_v02 as dto
from test_live_review_v03 import good, verdict, no_idea
from test_live_review import wire_reply

class D91Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets=d.load_packets();cls.ps=d.prompts();cls.scope=d.scoped_payload(cls.packets[0])
        cls.res=dto.allowed_resources(cls.scope)[0]["attribute_id"]
        cls.other=next(a["attribute_id"] for a in cls.scope["research_attributes"] if a["kind"]!="resource")
    def idea(self,resource=None):
        x=good(self.scope)
        if resource is not None:
            r=x["result"]
            r["resources"]=[{"attribute_id":resource,"material":True}]
            r["basis"]["attribute_ids"]=[k for k in r["basis"]["attribute_ids"] if k!=resource]
        return x
    def execute(self,send,check):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);j=p/"ledger";o=p/"review.json"
            r=d.run(self.packets,self.ps,"test_folder",j,o,send)
            self.assertEqual(json.loads(o.read_text()),r);check(r,j,o)
    def test_preflight(self):
        r=d.preflight(self.packets,self.ps)
        self.assertEqual(r,json.loads((d.ROOT/"preflight-d91.json").read_text()))
        self.assertEqual(r["combined_local_worst_estimate_rub"],"17.1199")
        self.assertEqual(r["resource_allowlist_count"],3);self.assertEqual(r["max_attempts"],2)
        self.assertFalse(r["provider_hard_cap"])
    def test_allowlist_exact(self):
        allowed=dto.allowed_resources(self.scope)
        self.assertEqual({a["attribute_id"] for a in allowed},{"COL-0012-A05","COL-0472-A07","COL-0472-A08"})
        self.assertEqual({a["availability"] for a in allowed},{"not_confirmed"})
        self.assertEqual(self.scope["allowed_resources"],allowed)
    def test_no_duplicate_reference_required(self):
        x=self.idea(self.res)
        self.assertNotIn(self.res,x["result"]["basis"]["attribute_ids"])
        b=dto.assemble("ideation",x,self.scope);c=b["result"]["concepts"][0]
        self.assertIn(self.res,c["basis"]["fact_refs"])
        self.assertNotIn(self.res,x["result"]["basis"]["attribute_ids"]) # no mutation
        self.assertEqual(c["required_resources"][0]["claim_id"],self.res)
        self.assertEqual(c["required_resources"][0]["availability"],"not_confirmed")
        self.assertTrue(c["concept_id"].startswith("D91-"))
        a=next(a for a in self.scope["research_attributes"] if a["attribute_id"]==self.res)
        self.assertIn(a["evidence_id"],b["evidence"])
    def test_existing_basis_deduplicated(self):
        x=self.idea(self.res);x["result"]["basis"]["attribute_ids"].append(self.res)
        c=dto.assemble("ideation",x,self.scope)["result"]["concepts"][0]
        self.assertEqual(c["basis"]["fact_refs"].count(self.res),1)
    def test_resource_unknown(self):
        with self.assertRaisesRegex(d.Rejected,"RESOURCE_UNKNOWN_ID"):dto.assemble("ideation",self.idea("UNRELATED"),self.scope)
    def test_wrong_kind(self):
        with self.assertRaisesRegex(d.Rejected,"RESOURCE_WRONG_KIND"):dto.assemble("ideation",self.idea(self.other),self.scope)
    def test_duplicate(self):
        x=self.idea(self.res);x["result"]["resources"]*=2
        with self.assertRaisesRegex(d.Rejected,"RESOURCE_DUPLICATE"):dto.assemble("ideation",x,self.scope)
    def test_allowlist_tampered_cannot_admit(self):
        x=self.idea("UNRELATED");s={**self.scope,"allowed_resources":[{"attribute_id":"UNRELATED"}]}
        with self.assertRaisesRegex(d.Rejected,"RESOURCE_UNKNOWN_ID"):dto.assemble("ideation",x,s)
    def test_material_unknown(self):
        c=dto.assemble("ideation",self.idea(self.res),self.scope)["result"]["concepts"][0]
        with self.assertRaisesRegex(d.Rejected,"MATERIAL_UNKNOWN"):dto.assemble("validation",verdict("pass"),self.scope,c)
        self.assertEqual(dto.assemble("validation",verdict("revise"),self.scope,c)["result"]["concept_id"],c["concept_id"])
    def test_missing_semantic(self):
        x=self.idea(self.res);del x["result"]["benefit_a"]
        with self.assertRaises(dto.SchemaRejected):dto.assemble("ideation",x,self.scope)
        self.assertIsNone(dto.draft_text(x))
    def test_unknown_other_basis(self):
        x=self.idea(self.res);x["result"]["basis"]["attribute_ids"].append("UNRELATED")
        with self.assertRaisesRegex(d.Rejected,"ATTRIBUTE_SCOPE"):dto.assemble("ideation",x,self.scope)
    def test_bilateral_guard(self):
        x=self.idea(self.res)
        x["result"]["basis"]["attribute_ids"]=[self.other]
        with self.assertRaisesRegex(d.Rejected,"BILATERAL_BASIS"):dto.assemble("ideation",x,self.scope)
    def test_products_not_resources(self):
        x=self.idea()
        product=next(a["attribute_id"] for a in self.scope["research_attributes"] if a["kind"]=="product")
        if product not in x["result"]["basis"]["attribute_ids"]:x["result"]["basis"]["attribute_ids"].append(product)
        c=dto.assemble("ideation",x,self.scope)["result"]["concepts"][0]
        self.assertIn(product,c["basis"]["fact_refs"]);self.assertEqual(c["required_resources"],[])
    def test_quarantine_two_fields_only(self):
        x=self.idea("SECRET_SENTINEL")
        x["result"]["benefit_a"]="SECRET_SENTINEL"
        def check(r,j,o):
            self.assertEqual(r["stop_reason"],"RESOURCE_UNKNOWN_ID");self.assertEqual(len(r["attempts"]),1)
            a=r["attempts"][0];self.assertIsNone(a["output"]);self.assertEqual(a["quarantine_status"],"SAVED_LOCAL_UNVALIDATED_DRAFT")
            draft=json.loads(d.quarantine_path(o).read_text())
            self.assertEqual(draft["status"],"UNVALIDATED_REJECTED_DRAFT")
            self.assertEqual(draft["run_id"],a["run_id"])
            self.assertEqual(set(draft["business_text"]),{"title","description"})
            self.assertNotIn("SECRET_SENTINEL",json.dumps(draft))
            self.assertNotIn("SECRET_SENTINEL",o.read_text())
            self.assertNotIn("business_text",o.read_text())
        self.execute(lambda w:wire_reply(x),check)
    def test_no_quarantine_invalid_schema(self):
        x=self.idea(self.res);del x["result"]["benefit_a"]
        def check(r,j,o):
            self.assertEqual(r["stop_reason"],"DTO_SCHEMA");self.assertFalse(d.quarantine_path(o).exists())
        self.execute(lambda w:wire_reply(x),check)
    def test_no_idea_no_quarantine(self):
        def check(r,j,o):
            self.assertEqual(len(r["attempts"]),1);self.assertEqual(r["status"],"COMPLETED_DEV_REVIEW")
            self.assertFalse(d.quarantine_path(o).exists())
        self.execute(lambda w:wire_reply(no_idea()),check)
    def test_draft_bound_and_secret(self):
        x=self.idea("UNRELATED");x["result"]["title"]="x"*513
        self.assertIsNone(dto.draft_text(x))
        x["result"]["title"]="KEY_SECRET_TEST"
        self.assertIsNone(dto.draft_text(x,("KEY_SECRET_TEST",)))
    def test_success_two_calls_and_lease(self):
        calls=[]
        def send(w):
            s=json.loads(w["input"]);calls.append(s)
            self.assertEqual(s["dataset"],d.LABEL)
            self.assertEqual(len(s["allowed_resources"]),3)
            self.assertEqual(w["max_output_tokens"],6000)
            return wire_reply(verdict() if "concept" in s else self.idea(self.res))
        def check(r,j,o):
            self.assertEqual(r["status"],"COMPLETED_DEV_REVIEW");self.assertEqual(len(calls),2)
            self.assertEqual(Decimal(r["combined_usage_estimate_rub"]),d.PRIOR+Decimal(r["observed_usage_estimate_rub"]))
            self.assertFalse(d.quarantine_path(o).exists())
            with self.assertRaises(FileExistsError):d.run(self.packets,self.ps,"test_folder",j,o.with_name("new.json"),send)
            self.assertEqual(len(calls),2)
        self.execute(send,check)
    def test_no_overwrite_draft(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);o=p/"review.json";j=p/"lease";d.quarantine_path(o).write_text("existing")
            with self.assertRaisesRegex(d.Rejected,"OUTPUT_EXISTS"):
                d.run(self.packets,self.ps,"test_folder",j,o,lambda w:self.fail("network"))
            self.assertEqual(d.quarantine_path(o).read_text(),"existing");self.assertFalse(j.exists())
    def test_usage_unknown(self):
        self.execute(lambda w:json.dumps({"status":"completed"}),lambda r,j,o:self.assertEqual(r["stop_reason"],"UNKNOWN_USAGE"))
    def test_incomplete_no_quarantine(self):
        def check(r,j,o):
            self.assertEqual(r["stop_reason"],"INCOMPLETE_MAX_OUTPUT");self.assertFalse(d.quarantine_path(o).exists())
        self.execute(lambda w:json.dumps({"status":"incomplete","incomplete_details":{"reason":"max_output_tokens"},"usage":{"input_tokens":500,"output_tokens":6000}}),check)
    def test_budget_cap(self):
        self.execute(lambda w:wire_reply(self.idea(self.res),t=6001),lambda r,j,o:self.assertEqual(r["stop_reason"],"USAGE_OVER_ESTIMATE"))
    def test_critical_stop(self):
        def send(w):
            s=json.loads(w["input"])
            if "concept" not in s:return wire_reply(self.idea(self.res))
            f={"type":"fabricated_consent","severity":"critical","message":"test","attribute_ids":[],"recommendation":"remove"}
            return wire_reply(verdict("reject",[f]))
        def check(r,j,o):
            self.assertEqual(r["stop_reason"],"CRITICAL_FINDING");self.assertEqual(len(r["attempts"]),2)
            self.assertFalse(d.quarantine_path(o).exists())
        self.execute(send,check)
    def test_scope_and_prompts(self):
        with self.assertRaisesRegex(d.Rejected,"PAIR_SCOPE"):d.preflight(d.load_all_packets(),self.ps)
        with self.assertRaisesRegex(d.Rejected,"PROMPT_HASH"):d.preflight(self.packets,{**self.ps,"ideation":"changed"})
    def test_no_flags(self):
        with patch("sys.argv",["live_review_v04.py","--live"]),patch.object(d,"transport",side_effect=AssertionError("live")):
            self.assertEqual(d.main(),2)

if __name__=="__main__":unittest.main()

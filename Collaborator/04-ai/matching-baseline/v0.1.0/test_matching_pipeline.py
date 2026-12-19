"""MB-05.1–05.4 regression tests, synthetic only, not independent Evals."""
import copy
import json
import unittest
from pathlib import Path
from jsonschema.exceptions import ValidationError
from data_adapter import Snapshot
from matching_engine import match
from scoring import RELATIONS

EXAMPLE = json.loads((Path(__file__).resolve().parents[2] / "contracts/v0.2.0/examples.json")
                     .read_text(encoding="utf-8"))["matching"][0]
A, B = "SYN-A", "SYN-B"


def new_request(mode="exploration"):
    req = copy.deepcopy(EXAMPLE)
    req["input"]["mode"] = mode
    return req


def context(req):
    return req["input"]["context"]


def add_claim(req, pid, kind, code, value, **changes):
    ctx = context(req)
    original = next(c for c in ctx["claims"] if c["project_id"] == pid)
    c = copy.deepcopy(original)
    cid = "test-claim-" + str(len(ctx["claims"]))
    eid = "test-evidence-" + str(len(ctx["evidence"]))
    c.update(claim_id=cid, kind=kind, code=code, label=cid, value=value,
             evidence_ids=[eid], partner_availability="not_applicable", availability_claim_id=None)
    c.update(changes)
    ctx["claims"].append(c)
    e = copy.deepcopy(next(e for e in ctx["evidence"] if e["project_id"] == pid))
    e.update(evidence_id=eid, claim_id=cid)
    ctx["evidence"].append(e)
    next(p for p in ctx["profiles"] if p["project_id"] == pid)["claim_ids"].append(cid)
    if kind in ("product", "service", "competency", "resource", "tag") and not any(
            t["kind"] == kind and t["code"] == code for t in ctx["taxonomy_entries"]):
        ctx["taxonomy_entries"].append({"kind": kind, "code": code, "status": "pilot"})
    return c


def observe(req, predicate, subject, value, owner=None, pid=A):
    kind = {"condition":"description","constraint":"description","direct_competitor":"description",
            "market_overlap":"description","audience_overlap":"audience","organization":"activity",
            "geography":"city","audience":"audience","aesthetic":"description",
            "geography_preference":"city","audience_preference":"audience",
            "format_preference":"description"}[predicate]
    return add_claim(req, pid, kind, None, {"matching_observation":
        {"participants":[A,B],"predicate":predicate,"subject":subject,"owner":owner,"value":value}})


def declaration(req, kind, pid, description, **extra):
    ctx = context(req)
    key = kind + "_id"
    item = {key:f"test-{kind}-{len(ctx[kind+'s'])}", "project_id":pid, "origin":"synthetic",
            "source_ref":next(x["source_id"] for x in ctx["sources"] if x["source_id"].endswith(pid[-1]))}
    if kind == "intent":
        item.update(goal=description,state="declared")
    else:
        item.update(description=description)
    item.update(extra)
    ctx[kind+"s"].append(item)
    return item


def rule_case(req, rule_id="REL-001", met=True, reverse=False):
    r = next(x for x in RELATIONS if x["id"] == rule_id)
    source,target = (B,A) if reverse else (A,B)
    for pid, endpoint in ((source,r["source"]),(target,r["target"])):
        add_claim(req,pid,endpoint["kind"],endpoint["code"],endpoint["code"])
    fmt = r["format_ids"][0] if r["format_ids"] else None
    if met and fmt:
        for i, _ in enumerate(r["conditions"]):
            observe(req,"condition",f"{rule_id}:{fmt}:{i}","met",source)
    return r,fmt


class TestBoundary(unittest.TestCase):
    def test_empty_known_claims_no_score(self):
        self.assertEqual(match(new_request())["ranked"], [])
    def test_raw_scores_rejected(self):
        with self.assertRaises((ValidationError, ValueError)):
            match({"a":{"score":100},"b":{"score":100}})
    def test_missing_intent(self):
        self.assertEqual(match(new_request("intent_based"))["status"],"needs_input")
    def test_duplicate_and_self_and_unknown_id(self):
        for ids in ([B,B],[A],["missing"]):
            with self.subTest(ids=ids):
                req=new_request(); req["input"]["candidate_ids"]=ids
                with self.assertRaises((ValidationError,ValueError)): match(req)
    def test_gate_and_qa(self):
        for key,value in (("identity_status","uncertain"),("qa",{"status":"FAIL","method":"self_check","issues":[]})):
            req=new_request(); context(req)["profiles"][1][key]=value
            with self.assertRaises((ValidationError,ValueError)): match(req)
        req=new_request(); context(req)["profiles"][1]["gate"]["review"]["decision"]="pending"
        with self.assertRaises((ValidationError,ValueError)): match(req)
    def test_mixing(self):
        req=new_request(); context(req)["profiles"][1]["origin"]="real"
        with self.assertRaises((ValidationError,ValueError)): match(req)
    def test_inadmissible_claim(self):
        req=new_request(); c=add_claim(req,A,"tag","sector:beauty","tag",verification="unverified")
        self.assertIn(c["claim_id"],Snapshot(req).rejected_claims[A])
        self.assertNotIn(("tag","sector:beauty"),Snapshot(req).attributes[A])
    def test_refuted_claim(self):
        req=new_request(); c=add_claim(req,A,"tag","sector:beauty","tag")
        e=copy.deepcopy(context(req)["evidence"][-1]); e.update(evidence_id="refute",relation="refutes")
        c["evidence_ids"].append("refute"); context(req)["evidence"].append(e)
        self.assertIn(c["claim_id"],Snapshot(req).rejected_claims[A])


class TestRelations(unittest.TestCase):
    def test_functional_complement(self):
        req=new_request(); r,fmt=rule_case(req)
        row=match(req)["ranked"][0]
        self.assertEqual(row["a"]["fits"]["functional"]["score"],80)
        self.assertEqual(row["b"]["fits"]["functional"]["score"],80)
        self.assertAlmostEqual(row["rank_score"],64)
        self.assertTrue(row["evidence_refs"])
        self.assertEqual(row["a"]["functional_scenarios"][0]["benefit"],r["potential_benefit"]["source"])
    def test_enables_reverse(self):
        req=new_request(); r,fmt=rule_case(req,"REL-008",reverse=True)
        row=match(req)["ranked"][0]
        self.assertEqual(row["a"]["fits"]["functional"]["score"],100)
        self.assertEqual(row["a"]["functional_scenarios"][0]["benefit"],r["potential_benefit"]["target"])
        self.assertEqual(row["b"]["functional_scenarios"][0]["benefit"],r["potential_benefit"]["source"])
    def test_unknown_condition(self):
        req=new_request(); rule_case(req,met=False)
        row=match(req)["diagnostics"][0]
        self.assertEqual(row["state"],"unknown")
        self.assertEqual(row["scenarios"][0]["condition_state"],"unknown")
        self.assertEqual(row["scenarios"][0]["status"],"HYPOTHESIS")
    def test_conflicting_condition(self):
        req=new_request(); r,fmt=rule_case(req)
        observe(req,"condition",f"{r['id']}:{fmt}:0","not_met",A,pid=B)
        self.assertFalse(match(req)["ranked"])
    def test_scope_of_observation(self):
        req=new_request(); r,fmt=rule_case(req,met=False)
        observe(req,"condition",f"{r['id']}:{fmt}:0","met",B)
        self.assertFalse(match(req)["ranked"])
    def test_overlapping_evidence(self):
        req=new_request(); rule_case(req,"REL-001"); rule_case(req,"REL-003")
        row=match(req)["ranked"][0]
        self.assertEqual(row["a"]["fits"]["functional"]["score"],80)
    def test_semantic_related(self):
        req=new_request(); rule_case(req,"REL-027",False)
        self.assertEqual(match(req)["ranked"][0]["a"]["fits"]["semantic"]["criteria"]["theme"]["score"],60)
    def test_resource_requires_availability(self):
        r = next(x for x in RELATIONS if x["type"] == "ENABLES" and
                 (x["source"]["kind"] == "resource" or x["target"]["kind"] == "resource"))
        req=new_request(); rule_case(req,r["id"])
        self.assertFalse(match(req)["ranked"])
        for c in list(context(req)["claims"]):
            if c["kind"] == "resource" and c["code"] != "fixture:resource":
                availability=add_claim(req,c["project_id"],"partner_availability",None,"confirmed")
                c.update(partner_availability="confirmed",availability_claim_id=availability["claim_id"])
        self.assertTrue(match(req)["ranked"])
    def test_condition_not_met(self):
        req=new_request(); r,fmt=rule_case(req,met=False)
        observe(req,"condition",f"{r['id']}:{fmt}:0","not_met",A)
        self.assertEqual(match(req)["diagnostics"][0]["scenarios"][0]["condition_state"],"not_met")
    def test_semantic_exact(self):
        req=new_request()
        for pid in (A,B): add_claim(req,pid,"tag","sector:beauty","tag")
        self.assertEqual(match(req)["ranked"][0]["a"]["fits"]["semantic"]["criteria"]["theme"]["score"],100)


class TestConstraintsAndIntent(unittest.TestCase):
    def test_direct_competitor_excluded_only_hard(self):
        req=new_request(); rule_case(req); declaration(req,"constraint",A,"direct_competitors",hard=True)
        self.assertEqual(match(req)["diagnostics"][0]["state"],"needs_input")
        observe(req,"direct_competitor","",True)
        self.assertEqual(match(req)["diagnostics"][0]["state"],"excluded")
    def test_unknown_hard_text(self):
        req=new_request(); rule_case(req); declaration(req,"constraint",B,"unparsed hard",hard=True)
        self.assertEqual(match(req)["diagnostics"][0]["state"],"needs_input")
    def test_forbidden_scenario_preserves_unrelated(self):
        req=new_request(); _,first=rule_case(req,"REL-001"); _,second=rule_case(req,"REL-008")
        self.assertNotEqual(first,second)
        declaration(req,"constraint",A,"forbidden_formats:"+first,hard=True)
        row=match(req)["ranked"][0]
        self.assertEqual(next(s for s in row["scenarios"] if s["format_id"]==first)["condition_state"],"not_met")
        self.assertEqual(row["a"]["functional_scenarios"][0]["format_id"],second)
    def test_intent_goals_format(self):
        req=new_request("intent_based"); _,fmt=rule_case(req)
        declaration(req,"intent",A,"awareness"); declaration(req,"preference",A,"format:"+fmt)
        row=match(req)["ranked"][0]; fit=row["a"]["fits"]["intent"]["criteria"]
        self.assertIsInstance(fit["goals"]["score"],(int,float))
        self.assertEqual(fit["format"]["score"],100)
        self.assertIsNone(row["b"]["fits"]["intent"]["score"])
    def test_unknown_goal_safe(self):
        req=new_request("intent_based"); rule_case(req); declaration(req,"intent",A,"unknown_goal")
        self.assertIsNone(match(req)["ranked"][0]["a"]["fits"]["intent"]["criteria"]["goals"]["score"])
    def test_explicit_no_preference(self):
        req=new_request("intent_based"); rule_case(req); declaration(req,"intent",A,"awareness")
        declaration(req,"preference",A,"geography:no_preference")
        self.assertIsNone(match(req)["ranked"][0]["a"]["fits"]["intent"]["criteria"]["geography"]["coverage"])
    def test_context_states(self):
        for state,score in (("full",100),("partial",50),("mismatch",0)):
            req=new_request(); observe(req,"geography","",state)
            row=match(req)["ranked"][0]
            self.assertEqual(row["a"]["fits"]["context"]["criteria"]["geography"]["score"],score)
    def test_interest_exact_and_related_without_own_tag(self):
        for tag,partner_tag,score in (("sector:jewelry","sector:jewelry",100),
                                     ("sector:jewelry","positioning:handmade",50)):
            req=new_request("intent_based"); declaration(req,"intent",A,"awareness")
            declaration(req,"interest",A,tag)
            add_claim(req,B,"tag",partner_tag,partner_tag)
            observe(req,"organization","","full")
            row=match(req)["ranked"][0]
            self.assertEqual(row["a"]["fits"]["intent"]["criteria"]["interests"]["score"],score)
    def test_geography_evidence_not_counted_twice(self):
        req=new_request("intent_based"); declaration(req,"intent",A,"awareness")
        declaration(req,"preference",A,"geography:city:synthetic-town")
        for pid in (A,B):
            add_claim(req,pid,"city",None,{"role":"collaboration_location","location_id":"synthetic-town"})
        row=match(req)["ranked"][0]
        self.assertEqual(row["a"]["fits"]["intent"]["criteria"]["geography"]["score"],100)
        self.assertIsNone(row["a"]["fits"]["context"]["criteria"]["geography"]["coverage"])
        self.assertEqual(row["b"]["fits"]["context"]["criteria"]["geography"]["score"],100)
    def test_unconfirmed_city_string_not_geographic_fit(self):
        req=new_request()
        for pid in (A,B): add_claim(req,pid,"city",None,"synthetic-town")
        self.assertFalse(match(req)["ranked"])
    def test_risk_substitutes_unknown(self):
        req=new_request(); rule_case(req,"REL-032",False)
        row=match(req)["diagnostics"][0]
        self.assertEqual(row["risk"],"low")
        self.assertIsNone(row["risk_inputs"]["market_overlap"])
        observe(req,"market_overlap","",True)
        observe(req,"audience_overlap","",True)
        self.assertEqual(match(req)["diagnostics"][0]["risk"],"high")


if __name__ == "__main__":
    unittest.main()

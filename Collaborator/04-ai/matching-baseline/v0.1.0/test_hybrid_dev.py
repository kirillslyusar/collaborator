"""D74 dev tests, not Evals. Frozen Sheet snapshot and actual AI-02 real projection."""
import copy
import json
import unittest
from pathlib import Path
from jsonschema.exceptions import ValidationError
from hybrid_dev import HybridSnapshot, run, validate_result
from matching_engine import match
from data_adapter import contract
from provenance import canonical_digest

ROOT=Path(__file__).parent
BASE=json.loads((ROOT/"reports/mb06-pure-sense-2026-12-20/request.json").read_text(encoding="utf-8"))
REPORT=ROOT/"reports/d74-hybrid-dev-v0.1"
A=json.loads((REPORT/"intent_only-overlay.json").read_text(encoding="utf-8"))
B=json.loads((REPORT/"what_if-overlay.json").read_text(encoding="utf-8"))
def reseal(o):
    o["source_sha256"]=canonical_digest(o["source"])
    return o

class HybridDev(unittest.TestCase):
    def test_intent_only_fail_closed(self):
        r=run(BASE,A)
        self.assertEqual(r["ranked"],[])
        self.assertEqual({x["state"] for x in r["diagnostics"]},{"needs_input"})
        self.assertEqual(r["scenario_observations"],{})
    def test_what_if(self):
        r=run(BASE,B)
        self.assertEqual([x["project_id"] for x in r["ranked"]],["COL-0472","COL-0018"])
        self.assertEqual(next(x["state"] for x in r["diagnostics"] if x["project_id"]=="COL-0006"),"excluded")
        self.assertTrue(all(x["scenario_observation_refs"] for x in r["ranked"]))
        self.assertAlmostEqual(r["ranked"][0]["rank_score"],82.7552847336977)
        self.assertAlmostEqual(r["ranked"][1]["rank_score"],77.70460969375215)
    def test_repeat_and_immutability(self):
        b,o=copy.deepcopy(BASE),copy.deepcopy(B);bd,od=canonical_digest(b),canonical_digest(o)
        self.assertEqual(run(b,o),run(b,o))
        self.assertEqual((canonical_digest(b),canonical_digest(o)),(bd,od))
    def test_actual_boundary(self):
        r=copy.deepcopy(BASE);r["version"]["dataset_mode"]="hybrid";r["input"]["mode"]="intent_based"
        c=r["input"]["context"]
        c["sources"].append(dict(source_id="test-synth",origin="synthetic",type="synthetic_fixture",uri="urn:fixture:synthetic",name="test"))
        c["intents"].append(dict(intent_id="test-intent",project_id="COL-0012",origin="synthetic",source_ref="test-synth",goal="new_audience",state="declared"))
        with self.assertRaisesRegex(ValueError,"BEHAVIOR_OR_INTENT_ORIGIN"):match(r)
    def test_not_ai02_exchange(self):
        with self.assertRaises((ValidationError,ValueError)): contract.shape(run(BASE,B))
    def test_scope_and_provenance(self):
        r=run(BASE,B);facts={c["claim_id"] for c in BASE["input"]["context"]["claims"]}
        for row in r["ranked"]:
            self.assertTrue(set(row["fact_refs"])<=facts)
            self.assertTrue(set(row["scenario_observation_refs"])<=set(r["scenario_observations"]))
            self.assertNotIn("coverage",row)
        snapshot=HybridSnapshot(BASE,B)
        r["diagnostics"][1]["fact_refs"].append("hyp-obs:OBS-009")
        with self.assertRaisesRegex(ValueError,"RESULT_RANK|RESULT_FACT_REF"):validate_result(r,snapshot)
    def test_invalid_overlay(self):
        edits=[
            lambda o:o.update(purpose="production"),
            lambda o:o.update(dataset_mode="real"),
            lambda o:o.update(base_sha256="0"*64),
            lambda o:o.update(source_sha256="0"*64),
            lambda o:o["pairs"].append(o["pairs"][0]),
            lambda o:o["pairs"][0].update(real="S999"),
            lambda o:o["source"]["declarations"][0].update(origin="real"),
            lambda o:o["source"]["declarations"][0].update(source_ref="DS-v0.1:S009"),
            lambda o:o["source"]["declarations"][0].update(project="COL-9999"),
            lambda o:o["source"]["declarations"][0].update(code="unrecognized"),
            lambda o:o["source"]["declarations"].append(o["source"]["declarations"][0]),
            lambda o:o["source"]["declarations"][0].update(fake_fact=True),
            lambda o:o["source"]["declarations"][0].update(code="sales"),
            lambda o:o["source"]["observations"][7].update(a="SYN-FOREIGN"),
            lambda o:o["source"]["observations"][8].update(subject="REL-000:gift_set:0"),
        ]
        for i,edit in enumerate(edits):
            with self.subTest(i=i):
                o=copy.deepcopy(B);edit(o)
                if i!=3:reseal(o)
                with self.assertRaises((ValidationError,ValueError)):run(BASE,o)
    def test_conflicting_competition(self):
        o=copy.deepcopy(B); row=copy.deepcopy(next(r for r in o["source"]["observations"] if r["id"]=="OBS-008"))
        row.update(id="OBS-CONFLICT",value="true");o["source"]["observations"].append(row)
        r=run(BASE,reseal(o));v=next(r for r in r["diagnostics"] if r["project_id"]=="COL-0018")
        self.assertEqual(v["state"],"needs_input")
    def test_missing_resource_confirmation(self):
        o=copy.deepcopy(B);o["source"]["observations"]=[r for r in o["source"]["observations"] if r["id"]!="OBS-030"]
        r=run(BASE,reseal(o));v=next(r for r in r["diagnostics"] if r["project_id"]=="COL-0472")
        self.assertEqual(next(s for s in v["scenarios"] if s["rule_id"]=="REL-010")["condition_state"],"unknown")
    def test_base_invalid_gate_unchanged(self):
        b=copy.deepcopy(BASE);b["input"]["context"]["profiles"][0]["gate"]["review"]["decision"]="pending"
        # For any participant, eligibility must be checked before overlay scoring.
        p=next(p for p in b["input"]["context"]["profiles"] if p["project_id"]=="COL-0012");p["gate"]["review"]["decision"]="pending"
        o=copy.deepcopy(B);o["base_sha256"]=canonical_digest(b)
        with self.assertRaises((ValidationError,ValueError)):run(b,o)
if __name__=="__main__":unittest.main()

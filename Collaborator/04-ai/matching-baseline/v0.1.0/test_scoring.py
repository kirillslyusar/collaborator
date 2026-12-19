import unittest
import json
from scoring import ROOT, weighted, bilateral, functional, goal_score, competition, rank_score, eligible, RELATIONS
from test_matching_pipeline import new_request, rule_case, add_claim, observe, A, B
from matching_engine import match
from jsonschema.exceptions import ValidationError

class TestFixtures(unittest.TestCase):
    def test_dev_vectors(self):
        cases=json.loads((ROOT/"fixtures-dev.json").read_text(encoding="utf-8"))["cases"]
        self.assertEqual(len(cases),30)
        relations={r["id"]:r for r in RELATIONS}
        for c in cases:
            with self.subTest(case=c["id"]):
                x,e=c["input"],c["expected"]
                g=c["group"]
                if g=="functional":
                    r=relations[x["relation_id"]]
                    self.assertEqual(functional([{"type":r["type"],"attribute_codes":[a["code"] for a in x["attributes"]],"condition_state":x["condition_state"]}]),e["functional"])
                elif g=="intent":
                    self.assertEqual(goal_score(x["goal_id"],x["format_id"]),e["goal_score"])
                elif g=="constraints_risk":
                    if x.get("hard_violation"):
                        self.assertFalse(eligible("a","b",{"a","b"},True,True))
                    else:
                        self.assertEqual(competition(**x),(e["risk"],e["factor"]))
                elif g=="unknown":
                    if "weights" in x:
                        self.assertEqual(weighted(x["weights"],x["scores"]),(e["score"],e["coverage"]))
                    else:
                        self.assertIsNone(bilateral(x["a"],x["b"]))
                        self.assertIsNone(rank_score(x["a"],x["b"],int(x["a"] is not None),int(x["b"] is not None)))
                elif g=="edge":
                    if "candidate_ids" in x:
                        req = new_request()
                        req["input"]["candidate_ids"] = [B for _ in x["candidate_ids"]]
                        self.assertTrue(e["rejected"])
                        with self.assertRaises((ValidationError, ValueError)):
                            match(req)
                        continue
                    self.assertFalse(eligible(x.get("query_id","synthetic_a"),x["candidate_id"],set(x.get("known_ids",["synthetic_a","synthetic_b"])),x.get("available",True)))
                elif g == "semantic":
                    req = new_request()
                    if "relation_id" in x:
                        rule_case(req, x["relation_id"], False)
                    elif x.get("theme_state") == "exact":
                        for pid in (A, B):
                            add_claim(req, pid, "tag", "sector:beauty", "synthetic tag")
                    row = match(req)["diagnostics"][0]
                    self.assertEqual(row["a"]["fits"]["semantic"]["criteria"]["theme"]["score"], e["theme"])
                elif g == "context":
                    req = new_request()
                    observe(req, "geography", "", x["geography_state"])
                    row = match(req)["diagnostics"][0]
                    self.assertEqual(row["a"]["fits"]["context"]["criteria"]["geography"]["score"], e["geography"])
                else:
                    self.fail("Unknown fixture group")

    def test_harmonic(self):
        self.assertEqual(bilateral(90,30),45)
        self.assertEqual(bilateral(0,0),0)
        self.assertEqual(bilateral(0,90),0)

    def test_rank(self):
        self.assertAlmostEqual(rank_score(80,80,.8,.6,"medium"),48)

    def test_duplicate_relation(self):
        x={"type":"COMPLEMENTS","attribute_codes":["a","b"],"condition_state":"met"}
        self.assertEqual(functional([x,x]),80)

    def test_not_applicable(self):
        self.assertEqual(weighted([60,40],[80,"not_applicable"]),(80,1))

if __name__=="__main__":
    unittest.main()

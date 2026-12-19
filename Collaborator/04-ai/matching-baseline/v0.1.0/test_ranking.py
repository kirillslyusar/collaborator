"""MB-05.5 developer checks; not independent matching Evals."""
import copy
import unittest
from scoring import (CONFIG, MATRIX, ROOT, read_json, validate_scoring_config, weighted,
                     weighted_covered, bilateral, pair_scores, rank_score, rank_band,
                     competition, goal_score, rank_rows, functional)
from matching_engine import match
from test_matching_pipeline import new_request, rule_case, declaration, observe, A, B


class TestMath(unittest.TestCase):
    def test_invalid_numeric_inputs(self):
        for invalid in (True, "80", float("nan"), float("inf"), -1, 101):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    weighted([100], [invalid])
                with self.assertRaises(ValueError):
                    bilateral(invalid, None)

    def test_invalid_weights_and_coverage(self):
        for weights in ([-100, 200], [True, 1], [0, 100], [1], [float("nan"), 100]):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                weighted(weights, [100, 0])
        for c in (-0.1, 1.1, True, float("nan"), float("inf")):
            with self.subTest(coverage=c), self.assertRaises(ValueError):
                rank_score(100, 100, c, c)
        with self.assertRaises(ValueError):
            pair_scores(None, 80, 1, 1)

    def test_partial_coverage_and_missing(self):
        self.assertEqual(weighted_covered([60, 25, 15], [80, 100, None], [1, .4, 0]),
                         (5800/70, .7))
        self.assertEqual(weighted_covered([60, 40], [None, "not_applicable"], [0, None]),
                         (None, 0))
        self.assertEqual(weighted_covered([1], [None], [None]), (None, None))
        self.assertEqual(weighted([1, 1], [0, None]), (0, .5))
        self.assertIsNone(rank_score(80, None, .8, 0))

    def test_rank_bounds_and_factors(self):
        for a in (0, 25, 50, 100):
            for b in (0, 50, 100):
                for c in (.1, .6, 1):
                    for risk in CONFIG["risk"]:
                        result = pair_scores(a, b, c, 1, risk)
                        self.assertTrue(0 <= result["rank_score"] <= result["compatibility"] <= 100)
        result = pair_scores(80, 80, .8, .6, "medium")
        self.assertEqual(result["coverage_factor"], .8)
        self.assertAlmostEqual(result["rank_score"], 48)
        self.assertEqual(result["rank_band"], "exploratory")

    def test_threshold_edges(self):
        self.assertEqual([rank_band(x) for x in (None, 0, 39.99, 40, 59.99, 60, 79.99, 80, 100)],
                         [None, "low", "low", "exploratory", "exploratory", "promising",
                          "promising", "high", "high"])

    def test_risk_unknown_type(self):
        self.assertEqual(competition(True, None, None), ("low", .9))
        self.assertEqual(competition(True, True, None), ("medium", .75))
        with self.assertRaises(ValueError):
            competition("false", "false", "false")
        self.assertIsNone(goal_score("bad", "joint_product"))
        self.assertIsNone(goal_score("awareness", "bad"))

    def test_duplicate_overlap(self):
        def scenario(a, b):
            return {"type": "COMPLEMENTS", "condition_state": "met", "attribute_codes": [a, b]}
        self.assertEqual(functional([scenario("a", "b"), scenario("a", "c")]), 80)
        self.assertEqual(functional([scenario("a", "b"), scenario("c", "d")]), 84)

    def test_ties_and_no_cutoff(self):
        rows = [{"project_id": p, "state": s, "rank_score": v} for p, s, v in
                [("c", "potential", 80), ("b", "potential", 80), ("d", "potential", 0),
                 ("x", "excluded", 100), ("y", "unknown", None)]]
        ranked = rank_rows(rows)
        self.assertEqual([(x["project_id"], x["rank"]) for x in ranked], [("b",1), ("c",2), ("d",3)])
        with self.assertRaises(ValueError):
            rank_rows(rows + [rows[0]])

    def test_functional_primacy_sensitivity(self):
        # Known product question: normalization may favor complementary signals.
        self.assertEqual(rank_score(80, 80, .6, .6), 64)
        self.assertEqual(rank_score(100, 100, .4, .4), 70)


class TestConfig(unittest.TestCase):
    def test_reject_scoring_corruptions(self):
        d = read_json(ROOT / "dictionaries.json")
        mutations = [
            lambda c, m: c["weights"]["exploration"].update(functional=True),
            lambda c, m: c["weights"]["exploration"].update(functional=30),
            lambda c, m: c["coverage"].update(slope=.8),
            lambda c, m: c["risk"].update(high=1),
            lambda c, m: c["thresholds"].update(high=40),
            lambda c, m: c["functional"].update(extra_cap=20),
            lambda c, m: m["rows"].pop(),
            lambda c, m: m["rows"][0]["scores"].pop(next(iter(m["rows"][0]["scores"]))),
            lambda c, m: m["rows"][0]["scores"].update(joint_product=99),
            lambda c, m: m["rows"].append(m["rows"][0]),
        ]
        for i, mutate in enumerate(mutations):
            with self.subTest(i=i):
                c, m = copy.deepcopy(CONFIG), copy.deepcopy(MATRIX)
                mutate(c, m)
                with self.assertRaises(ValueError):
                    validate_scoring_config(c, m, d)


class TestPipelineRanking(unittest.TestCase):
    def test_provenance_and_breakdown(self):
        req = new_request()
        rule_case(req)
        first = match(req)
        self.assertEqual(first, match(copy.deepcopy(req)))
        self.assertEqual(len(first["provenance"]["config_sha256"]), 5)
        self.assertEqual(len(first["provenance"]["snapshot_sha256"]), 64)
        row = first["ranked"][0]
        self.assertEqual(row["rank_band"], "promising")
        self.assertAlmostEqual(row["rank_score"], row["compatibility"] * row["coverage_factor"] * row["risk_factor"])
        req["run_id"] += "-new"
        second = match(req)
        self.assertNotEqual(first["provenance"]["request_sha256"], second["provenance"]["request_sha256"])
        self.assertEqual(first["provenance"]["snapshot_sha256"], second["provenance"]["snapshot_sha256"])

    def test_soft_constraint_kept_without_invented_score(self):
        req = new_request()
        rule_case(req)
        old = match(req)["ranked"][0]["rank_score"]
        item = declaration(req, "constraint", A, "direct_competitors", hard=False)
        observe(req, "direct_competitor", "", True)
        row = match(req)["ranked"][0]
        self.assertIn(item["constraint_id"], row["soft_constraints"]["violated_ids"])
        self.assertEqual(row["rank_score"], old)
        self.assertEqual(row["soft_constraints"]["numeric_policy"], "OPEN_NOT_APPLIED")

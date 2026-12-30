"""MB-05.6 report/contract regression. All input fixtures synthetic."""
import copy
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from jsonschema.exceptions import ValidationError
from matching_output import run_matching, write_run, _safe_cell
from data_adapter import contract
from scoring import CONFIG
from test_matching_pipeline import new_request, rule_case, declaration, observe, add_claim, context, A, B


def request(mode="exploration"):
    req = new_request(mode)
    req["version"]["algorithm_version"] = CONFIG["version"]
    return req


def add_candidate(req, new_id):
    """Clone only the synthetic baseline B profile with distinct IDs."""
    ctx = context(req)
    profile = next(p for p in ctx["profiles"] if p["project_id"] == B)
    claim = next(c for c in ctx["claims"] if c["project_id"] == B)
    evidence = next(e for e in ctx["evidence"] if e["project_id"] == B)
    source = next(s for s in ctx["sources"] if s["source_id"] == evidence["source_id"])
    old_ids = [B, profile["snapshot_id"], profile["gate"]["review"]["review_id"],
               claim["claim_id"], evidence["evidence_id"], source["source_id"]]
    mapping = dict(zip(old_ids, [new_id] + [x + "-" + new_id for x in old_ids[1:]]))
    def clone(value):
        if isinstance(value, dict):
            return {k: clone(v) for k, v in value.items()}
        if isinstance(value, list):
            return [clone(v) for v in value]
        return mapping.get(value, value) if isinstance(value, str) else value
    for name, value in (("profiles", profile), ("claims", claim), ("evidence", evidence), ("sources", source)):
        ctx[name].append(clone(value))
    req["input"]["candidate_ids"].append(new_id)


def rows(run):
    return list(csv.DictReader(io.StringIO(run["csv"])))


class TestOutput(unittest.TestCase):
    def assert_exchange(self, req, run, status):
        self.assertEqual(run["response"]["status"], status, run["diagnostics"].get("error_type"))
        contract.validate_exchange(req, run["response"])

    def test_ranked_exchange_and_evidence(self):
        req = request()
        rule_case(req)
        run = run_matching(req)
        self.assert_exchange(req, run, "ok")
        c = run["response"]["result"]["candidates"][0]
        self.assertEqual(set(c), {"project_id", "rank", "status", "basis", "explanation"})
        self.assertEqual(c["status"], "potential")
        self.assertIn("HYPOTHESIS", " ".join(c["basis"]["hypotheses"]))
        for ref in c["basis"]["fact_refs"]:
            self.assertTrue(any(e["claim_id"] == ref and e["evidence_id"] in run["response"]["evidence"]
                                for e in context(req)["evidence"]))
        self.assertEqual(rows(run)[0]["rank"], "1")
        self.assertEqual(float(rows(run)[0]["rank_score"]), run["diagnostics"]["ranked"][0]["rank_score"])

    def test_declared_intent_refs_scoped(self):
        req = request("intent_based")
        rule_case(req)
        intent = declaration(req, "intent", A, "awareness")
        preference = declaration(req, "preference", A, "format:gift_set")
        # Same string ID in a different declaration collection must not leak.
        context(req)["preferences"][-1]["preference_id"] = intent["intent_id"]
        interest = declaration(req, "interest", A, "sector:jewelry")
        run = run_matching(req)
        self.assert_exchange(req, run, "ok")
        basis = run["response"]["result"]["candidates"][0]["basis"]
        self.assertEqual(basis["intent_refs"], [intent["intent_id"]])
        self.assertEqual(basis["preference_refs"], [preference["preference_id"]])
        self.assertEqual(basis["interest_refs"], [interest["interest_id"]])

    def test_missing_intent(self):
        req = request("intent_based")
        run = run_matching(req)
        self.assert_exchange(req, run, "needs_input")
        self.assertEqual(run["response"]["warnings"][0]["code"], "MISSING_INTENT")
        self.assertIsNone(run["response"]["result"])
        self.assertEqual(rows(run), [])

    def test_empty_candidates_valid(self):
        req = request()
        req["input"]["candidate_ids"] = []
        run = run_matching(req)
        self.assert_exchange(req, run, "ok")
        self.assertEqual(run["response"]["result"]["candidates"], [])

    def test_all_excluded_valid_empty(self):
        req = request()
        c = declaration(req, "constraint", A, "direct_competitors", hard=True)
        observe(req, "direct_competitor", "", True)
        run = run_matching(req)
        self.assert_exchange(req, run, "ok")
        self.assertEqual(run["response"]["result"]["candidates"], [])
        self.assertEqual(rows(run)[0]["state"], "excluded")
        self.assertIn(c["constraint_id"], rows(run)[0]["constraint_refs"])
        self.assertEqual(rows(run)[0]["rank_score"], "")

    def test_all_unknown_no_fabricated_scores(self):
        req = request()
        rule_case(req, met=False)
        run = run_matching(req)
        self.assert_exchange(req, run, "needs_input")
        row = rows(run)[0]
        self.assertEqual(row["rank"], "")
        self.assertEqual(row["rank_score"], "")
        self.assertIn("условия не подтверждены", row["unknowns"])

    def test_hard_unknown(self):
        req = request()
        declaration(req, "constraint", A, "direct_competitors", hard=True)
        run = run_matching(req)
        self.assert_exchange(req, run, "needs_input")
        self.assertEqual(rows(run)[0]["state"], "needs_input")

    def test_mixed_and_tie_order(self):
        req = request()
        add_candidate(req, "SYN-C")
        add_candidate(req, "SYN-D")
        req["input"]["candidate_ids"].reverse()
        for pid in (A, B, "SYN-C"):
            add_claim(req, pid, "tag", "sector:beauty", "synthetic tag")
        run = run_matching(req)
        self.assert_exchange(req, run, "ok")
        self.assertEqual([c["project_id"] for c in run["response"]["result"]["candidates"]], [B, "SYN-C"])
        self.assertEqual([r["project_id"] for r in rows(run)], [B, "SYN-C", "SYN-D"])
        self.assertEqual(rows(run)[-1]["state"], "unknown")
        self.assertEqual(rows(run)[-1]["rank"], "")

    def test_invalid_request_no_result(self):
        req = request()
        req["input"]["candidate_ids"] = [B, B]
        with self.assertRaises((ValueError, ValidationError)):
            run_matching(req)
        req = request()
        req["version"]["algorithm_version"] = "wrong"
        with self.assertRaisesRegex(ValueError, "ALGORITHM_VERSION_MISMATCH"):
            run_matching(req)

    def test_runtime_error_fail_closed(self):
        req = request()
        rule_case(req)
        with patch("matching_output._match_snapshot", side_effect=RuntimeError("internal")):
            run = run_matching(req)
        self.assert_exchange(req, run, "error")
        self.assertIsNone(run["response"]["result"])
        self.assertEqual(run["diagnostics"]["ranked"], [])
        self.assertTrue(run["response"]["errors"])

    def test_generated_invalid_response_fail_closed(self):
        req = request()
        rule_case(req)
        with patch("matching_output.basis_for", return_value={"fact_refs": ["invented"]}):
            run = run_matching(req)
        self.assert_exchange(req, run, "error")
        self.assertEqual(rows(run), [])

    def test_report_files_and_no_overwrite(self):
        req = request()
        rule_case(req)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "new"
            run = write_run(req, out)
            self.assert_exchange(req, run, "ok")
            self.assertEqual(json.loads((out / "response.json").read_text(encoding="utf-8")), run["response"])
            self.assertEqual(json.loads((out / "diagnostics.json").read_text(encoding="utf-8")), run["diagnostics"])
            with (out / "matching-report.csv").open(newline="", encoding="utf-8") as f:
                self.assertEqual(f.read(), run["csv"])
            with self.assertRaises(FileExistsError):
                write_run(req, out)
            self.assertEqual(json.loads((out / "response.json").read_text(encoding="utf-8")), run["response"])

    def test_csv_formula_escape(self):
        for value in ("=1+1", " +2", "-10", "@SUM(A1)", "\ttext", "\rtext"):
            self.assertTrue(_safe_cell(value).startswith("'"))
        req = request()
        add_candidate(req, "=SYN-C")
        for pid in (A, "=SYN-C"):
            add_claim(req, pid, "tag", "sector:beauty", "synthetic tag")
        run = run_matching(req)
        self.assert_exchange(req, run, "ok")
        self.assertEqual(run["response"]["result"]["candidates"][0]["project_id"], "=SYN-C")
        self.assertEqual(rows(run)[0]["project_id"], "'=SYN-C")

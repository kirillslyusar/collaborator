"""MB-06 developer replay of the existing 30 vectors, not a holdout or new dataset."""
import unittest
from jsonschema.exceptions import ValidationError
from data_adapter import contract
from matching_output import run_matching
from scoring import ROOT, RELATIONS, read_json, goal_score
from test_matching_output import request
from test_matching_pipeline import A, B, add_claim, declaration, observe, rule_case, context

RULES = {r["id"]: r for r in RELATIONS}
VECTORS = read_json(ROOT / "fixtures-dev.json")["cases"]


def check_case(c):
    """Execute through unchanged AI-02 boundary; assert in advance specified expectations."""
    x, e, group = c["input"], c["expected"], c["group"]
    req = request("intent_based" if group == "intent" or c["id"] == "U1" else "exploration")
    req["run_id"] = "mb06-dev-" + c["id"]
    note = "direct end-to-end replay"
    expected_status = "ok"
    if group == "functional":
        rule, fmt = rule_case(req, x["relation_id"], met=x["condition_state"] == "met")
        if x["condition_state"] == "not_met":
            for f in rule["format_ids"]:
                observe(req, "condition", f'{rule["id"]}:{f}:0', "not_met", A)
        expected_status = "ok" if e["functional"] is not None else "needs_input"
    elif group == "intent":
        declaration(req, "intent", A, x["goal_id"])
        candidates = [r for r in RELATIONS if x["format_id"] in r["format_ids"]
                      and r["source"]["kind"] != "resource" and r["target"]["kind"] != "resource"]
        if candidates:
            rule, _ = rule_case(req, candidates[0]["id"], met=False)
            for idx in range(len(rule["conditions"])):
                observe(req, "condition", f'{rule["id"]}:{x["format_id"]}:{idx}', "met", A)
        else:
            # Do not invent a rule or score to make a matrix cell reachable.
            expected_status = "needs_input"
            note = "matrix-only score verified; no configured reachable functional format, runtime unknown"
        assert goal_score(x["goal_id"], x["format_id"]) == e["goal_score"]
    elif group == "semantic":
        if "relation_id" in x:
            rule_case(req, x["relation_id"], met=False)
        elif x.get("theme_state") == "exact":
            for pid in (A, B):
                add_claim(req, pid, "tag", "sector:beauty", "synthetic tag")
        else:
            expected_status = "needs_input"
    elif group == "context":
        observe(req, "geography", "", x["geography_state"])
    elif group == "constraints_risk":
        rule_case(req)
        if x.get("hard_violation"):
            declaration(req, "constraint", A, "direct_competitors", hard=True)
            observe(req, "direct_competitor", "", True)
        else:
            rule_case(req, "REL-032", met=False)
            if x.get("audience_overlap"):
                observe(req, "audience_overlap", "", True)
            if x.get("market_overlap"):
                observe(req, "market_overlap", "", True)
    elif group == "unknown":
        if c["id"] == "U1":
            declaration(req, "intent", A, "awareness")
            declaration(req, "interest", A, "sector:beauty")
            add_claim(req, B, "tag", "sector:beauty", "synthetic tag")
            expected_status = "needs_input"
            note = "one directional known, the other unknown; numeric vector verified by existing primitive tests"
        elif c["id"] in ("U2", "U4"):
            expected_status = "needs_input"
        elif c["id"] == "U3":
            rule_case(req)
    elif group == "edge":
        if c["id"] == "E1":
            req["input"]["candidate_ids"] = [A]
        elif c["id"] == "E2":
            req["input"]["candidate_ids"] = [B, B]
        elif c["id"] == "E3":
            req["input"]["candidate_ids"] = ["synthetic_missing"]
        else:
            # No legacy 'available' field at contract boundary; use unapproved gate.
            context(req)["profiles"][1]["gate"]["review"]["decision"] = "pending"
        try:
            run_matching(req)
        except (ValidationError, ValueError):
            return {"case_id": c["id"], "group": group, "result": "PASS", "response_status": "rejected_request",
                    "candidate_state": "", "rank_score": None,
                    "note": "AI-02 rejects before output; E4 maps legacy unavailable to blocked gate"
                            if c["id"] == "E4" else "AI-02 rejects before output"}
        raise AssertionError(f'{c["id"]}: invalid request accepted')
    else:
        raise AssertionError("unhandled fixture")

    run = run_matching(req)
    response = run["response"]
    assert response["status"] == expected_status, (c["id"], response["status"], run["diagnostics"].get("error_type"))
    contract.validate_exchange(req, response)
    row = run["diagnostics"]["diagnostics"][0]
    if group == "functional":
        assert row["a"]["fits"]["functional"]["score"] == e["functional"]
        relevant = [s for s in row["scenarios"] if s["rule_id"] == x["relation_id"]]
        assert relevant and all(s["status"] == "HYPOTHESIS" for s in relevant)
        assert any(s["condition_state"] == x["condition_state"] for s in relevant)
        if e["scenario_excluded"]:
            assert all(s["condition_state"] == "not_met" for s in relevant)
    elif group == "intent":
        actual = row["a"]["fits"]["intent"]["criteria"]["goals"]["score"]
        assert actual == (e["goal_score"] if candidates else None), (c["id"], actual)
    elif group == "semantic":
        assert row["a"]["fits"]["semantic"]["criteria"]["theme"]["score"] == e["theme"]
    elif group == "context":
        assert row["a"]["fits"]["context"]["criteria"]["geography"]["score"] == e["geography"]
    elif group == "constraints_risk":
        if x.get("hard_violation"):
            assert row["state"] == "excluded" and not run["diagnostics"]["ranked"]
        else:
            assert row["risk"] == e["risk"] and row["risk_factor"] == e["factor"]
            assert abs(row["rank_score"] - 64 * e["factor"]) < 1e-9
    elif group == "unknown":
        if c["id"] == "U1":
            assert row["a"]["score"] is not None and row["b"]["score"] is None
            assert row["compatibility"] is None and row["rank_score"] is None
        elif c["id"] == "U2":
            assert row["compatibility"] is None and row["rank_score"] is None
        else:
            assert row["a"]["score"] == e["score"] and row["a"]["coverage"] == e["coverage"]
    if response["status"] == "ok":
        assert all(z["status"] == "potential" for z in response["result"]["candidates"])
    else:
        assert response["result"] is None and not run["diagnostics"]["ranked"]
    return {"case_id": c["id"], "group": group, "result": "PASS", "response_status": response["status"],
            "candidate_state": row["state"], "rank_score": row.get("rank_score"), "note": note}


class TestEndToEnd(unittest.TestCase):
    def test_replay_existing_vectors(self):
        for case in VECTORS:
            with self.subTest(case=case["id"]):
                check_case(case)


if __name__ == "__main__":
    unittest.main()

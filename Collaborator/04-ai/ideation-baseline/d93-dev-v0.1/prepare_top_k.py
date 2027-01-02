"""D93: prepare only the approved D92 offline shortlist from pinned inputs."""
import csv
import io
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
AI = ROOT.parents[1]
COL = AI.parent
LEGACY = ROOT.parent / "d87-review-v0.1"
MATCH = AI / "matching-baseline"
sys.path.insert(0, str(LEGACY))
sys.path.insert(0, str(MATCH / "top-k-dev-v0.1"))
import live_review as guards
import prepare_review as prior
import select_top_k as topk
import runner

PATHS = {
    "handoff.json": MATCH / "ms03-functional-separation-dev-v0.1/review-handoff.json",
    "rank.json": MATCH / "ms03-functional-separation-dev-v0.1/expanded_exp.json",
    "admission.json": MATCH / "ms03-expanded-dev-v0.1/admission.json",
    "overlay.json": MATCH / "ms02-dev-v0.1/intent-overlay.json",
    **{f"{n}.csv": COL / "02-research/data/structured-profiles" / f"{n}.csv"
       for n in ("attributes", "evidence", "projects")},
    "request.json": MATCH / "v0.1.0/reports/mb06-pure-sense-2026-12-20/request.json",
    "response.json": MATCH / "v0.1.0/reports/mb06-pure-sense-2026-12-20/output/response.json",
}
LABEL = "D93_HYBRID_DEV_ONLY_NOT_AI02"
TOP3 = ("COL-0442", "COL-0472", "COL-0787")

def prepare():
    # Legacy preparation uses asserts as fail-closed checks. Never run with -O.
    guards.require(__debug__, "OPTIMIZED_MODE_FORBIDDEN")
    data = {}
    for name, path in PATHS.items():
        text = guards.pinned_text(path, prior.EXPECTED[name], "INPUT_BLOB_MISMATCH")
        data[name] = list(csv.DictReader(io.StringIO(text))) if name.endswith(".csv") else guards.strict_json(text)
    pairs, names = topk.load()
    selection = topk.select(pairs, names, 3)
    saved = guards.read_json(MATCH / "top-k-dev-v0.1/top3.json")
    guards.require(selection == saved and selection["actual_generation_allowed"] is False, "TOP_K_MISMATCH")
    guards.require(tuple(x["project_id"] for x in selection["selected"]) == TOP3, "D93_PAIR_SCOPE")
    ranks = guards.index(data["rank.json"]["pairs"], "project_id")
    projected = []
    for row in selection["selected"]:
        r = ranks[row["project_id"]]
        o = next(o for o in r["opportunities"] if o["id"] == r["primary"]["opportunity_id"])
        guards.require(row["generation_allowed"] is False and r["primary"]["blocked"] is False
                       and row["rank_score"] == r["rank_score"] and row["rule_id"] == o["rule_id"], "PAIR_SCOPE")
        projected.append({"project_id": row["project_id"], "rank_score": row["rank_score"],
                          "matched_rule": row["rule_id"], "evidence_refs": o["refs"]})
    # Reuse D87's evidence admission, source link and AI-02 preflight. Only its
    # dev handoff candidates change in memory; original handoff remains immutable.
    data["handoff.json"] = {**data["handoff.json"], "candidates": projected}
    prepared = prior.prepare(data, runner)
    for p in prepared["packets"]:
        attrs = guards.index(p["admitted_research_attributes"], "attribute_id")
        guards.index([a["stored_evidence"] for a in attrs.values()], "evidence_id")
        pids = {a["project_id"] for a in p["participants"]}
        guards.require(all(a["project_id"] in pids and a["origin"] == "real_research"
            and a["admission_tier"] in ("strict", "documented")
            and a["stored_evidence"]["evidence_status"] in ("official_verified", "partner_verified")
            and a["stored_evidence"]["checked_at"]
            and a["stored_evidence"]["source_url"].startswith(("http://", "https://"))
            for a in attrs.values()), "PACKET_EVIDENCE")
        guards.require(not p["execution_allowed"] and p["ideas"] is None, "PACKET_STATUS")
        guards.require(all(d["origin"] == "synthetic" and d["kind"] in ("goal", "format")
            for x in p["synthetic_intents"] for d in x["declarations"]), "PACKET_ORIGIN")
    return selection, prepared

if __name__ == "__main__":
    s, p = prepare()
    print(guards.canonical({"dataset": LABEL, "selection": s, "preflight": p}))

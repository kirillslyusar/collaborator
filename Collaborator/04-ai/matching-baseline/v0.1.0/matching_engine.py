"""Offline scoring diagnostics; matching_output.run_matching builds the AI-02 exchange."""
from data_adapter import Snapshot
from constraints import disposition, evaluate
from relation_resolver import resolve
from fit_calculator import calculate
from scoring import CONFIG, competition, pair_scores, rank_rows
from provenance import run_fingerprints


def match(request):
    """Only validated, evidence-backed requests; no arbitrary pairs/score input.
    Invalid contract requests raise validation errors; MB-05.6 owns envelope mapping.
    """
    return _match_snapshot(Snapshot(request))


def _match_snapshot(snapshot):
    a = snapshot.requester
    result = {"algorithm_version": CONFIG["version"], "run_id": snapshot.request["run_id"],
              "snapshot_id": snapshot.context["snapshot_id"], "mode": snapshot.mode,
              "dataset_mode": snapshot.version["dataset_mode"], "ranked": [], "diagnostics": [],
              "status": "diagnostics_only", "provenance": run_fingerprints(snapshot.request)}
    if snapshot.mode == "intent_based" and not snapshot.declared_intents(a):
        result.update(status="needs_input", reason="MISSING_INTENT")
        return result
    for b in snapshot.candidates:
        base = {"project_id": b, "constraints": evaluate(snapshot, a, b),
                "rejected_claims": {pid: snapshot.rejected_claims[pid] for pid in (a, b)}}
        gate = disposition(base["constraints"])
        if gate != "clear":
            result["diagnostics"].append(dict(base, state=gate))
            continue
        resolved = resolve(snapshot, a, b)
        base.update(resolved)
        # Scoped hard restrictions may rule out particular formats/resources, not
        # unrelated scenarios. Don't rank without any proven surviving scenario
        # when such an explicit hard restriction exists.
        scoped = [x for pid in (a, b) for x in snapshot.declarations["constraints"][pid]
                  if x["hard"] and x["description"].partition(":")[0]
                  in ("forbidden_formats", "resource_unavailable")]
        if scoped and not any(s["condition_state"] == "met" for s in resolved["scenarios"]):
            result["diagnostics"].append(dict(base, state="needs_input",
                reason="no confirmed admissible scenario", scoped_constraint_ids=[x["constraint_id"] for x in scoped]))
            continue
        first, second = calculate(snapshot, a, b, resolved), calculate(snapshot, b, a, resolved)
        audience, audience_refs = snapshot.observation((a, b), "audience_overlap", "", (True, False))
        market, market_refs = snapshot.observation((a, b), "market_overlap", "", (True, False))
        risk, _ = competition(bool(resolved["substitutes"]), audience, market)
        scores = pair_scores(first["score"], second["score"], first["coverage"], second["coverage"], risk)
        refs = sorted(set(first["fact_refs"] + second["fact_refs"] + audience_refs + market_refs
                          + [r for s in resolved["substitutes"] for r in s["fact_refs"]]
                          + [r for c in base["constraints"] for r in c["fact_refs"]]))
        soft_checks = [c for c in base["constraints"] if not c["hard"]]
        soft_checks += [c for s in resolved["scenarios"] if s["condition_state"] == "met"
                        for c in s["constraints"] if not c["hard"] and c["format_id"] is not None]
        # No new soft coefficient or tie breaker approved. Surface confirmed/unresolved
        # soft restrictions separately instead of silently inventing a penalty.
        soft_violations = sorted({c["constraint_id"] for c in soft_checks if c["state"] == "violated"})
        soft_unknowns = sorted({c["constraint_id"] for c in soft_checks if c["state"] == "unknown"})
        row = dict(base, a=first, b=second, **scores,
                   soft_constraints={"violated_ids": soft_violations, "unknown_ids": soft_unknowns,
                                     "numeric_policy": "OPEN_NOT_APPLIED"},
                   risk=risk, risk_inputs={"substitutes_signal": bool(resolved["substitutes"]),
                   "audience_overlap": audience, "market_overlap": market},
                   fact_refs=refs, evidence_refs=snapshot.evidence_for(refs),
                   state="potential" if scores["rank_score"] is not None else "unknown")
        result["diagnostics"].append(row)
    result["ranked"] = rank_rows(result["diagnostics"])
    return result

"""Offline diagnostics on strict AI-02 requests. Strict response/CSV in MB-05.6."""
from data_adapter import Snapshot
from constraints import disposition, evaluate
from relation_resolver import resolve
from fit_calculator import calculate
from scoring import CONFIG, bilateral, competition, rank_score


def match(request):
    """Only validated, evidence-backed requests; no arbitrary pairs/score input.
    Invalid contract requests raise validation errors; MB-05.6 owns envelope mapping.
    """
    snapshot = Snapshot(request)
    a = snapshot.requester
    result = {"algorithm_version": CONFIG["version"], "run_id": snapshot.request["run_id"],
              "snapshot_id": snapshot.context["snapshot_id"], "mode": snapshot.mode,
              "dataset_mode": snapshot.version["dataset_mode"], "ranked": [], "diagnostics": [],
              "status": "diagnostics_only"}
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
        risk, factor = competition(bool(resolved["substitutes"]), audience is True, market is True)
        score = rank_score(first["score"], second["score"], first["coverage"], second["coverage"], risk)
        refs = sorted(set(first["fact_refs"] + second["fact_refs"] + audience_refs + market_refs
                          + [r for s in resolved["substitutes"] for r in s["fact_refs"]]
                          + [r for c in base["constraints"] for r in c["fact_refs"]]))
        row = dict(base, a=first, b=second, compatibility=bilateral(first["score"], second["score"]),
                   coverage=min(first["coverage"], second["coverage"]) if None not in
                   (first["coverage"], second["coverage"]) else None,
                   risk=risk, risk_factor=factor, risk_inputs={"substitutes_signal": bool(resolved["substitutes"]),
                   "audience_overlap": audience, "market_overlap": market},
                   rank_score=score, fact_refs=refs, evidence_refs=snapshot.evidence_for(refs),
                   state="potential" if score is not None else "unknown")
        result["diagnostics"].append(row)
        if score is not None:
            result["ranked"].append(row)
    result["ranked"].sort(key=lambda x: (-x["rank_score"], x["project_id"]))
    result["ranked"] = [dict(x, rank=i+1) for i, x in enumerate(result["ranked"])]
    return result

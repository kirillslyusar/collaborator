"""Offline ranking on trusted normalized pair inputs, not an AI-02 adapter."""
from scoring import CONFIG, bilateral, competition, eligible, rank_score
from fit_calculator import calculate

def match(query_id, profiles, pairs, mode="exploration"):
    if mode not in CONFIG["weights"]:
        raise ValueError("unknown mode")
    registry = {}
    for profile in profiles:
        pid = profile["project_id"]
        if pid in registry:
            raise ValueError("duplicate profile ID")
        registry[pid] = profile
    if query_id not in registry or registry[query_id].get("available") is not True:
        raise ValueError("query not eligible")
    ranked, diagnostics = [], []
    seen = set()
    for pair in pairs:
        pid = pair["project_id"]
        if pid in seen:
            raise ValueError("duplicate pair ID")
        seen.add(pid)
        if not eligible(query_id,pid,registry,registry.get(pid,{}).get("available"),
                        pair.get("hard_violation",False)):
            diagnostics.append({"project_id":pid,"state":"excluded"})
            continue
        if pair.get("hard_unknown",False):
            diagnostics.append({"project_id":pid,"state":"needs_input"})
            continue
        a,b = calculate(pair["a"],mode),calculate(pair["b"],mode)
        risk,factor = competition(**pair.get("risk",{}))
        score = rank_score(a["score"],b["score"],a["coverage"],b["coverage"],risk)
        row = {"project_id":pid,"a":a,"b":b,"compatibility":bilateral(a["score"],b["score"]),
               "coverage":min(a["coverage"],b["coverage"]) if None not in (a["coverage"],b["coverage"]) else None,
               "risk":risk,"risk_factor":factor,"rank_score":score,
               "basis":pair.get("basis",{}),"state":"potential" if score is not None else "unknown"}
        diagnostics.append(row)
        if score is not None:
            ranked.append(row)
    ranked.sort(key=lambda x:(-x["rank_score"],x["project_id"]))
    return {"algorithm_version":CONFIG["version"],"mode":mode,
            "ranked":[dict(x,rank=i+1) for i,x in enumerate(ranked)],
            "diagnostics":diagnostics}

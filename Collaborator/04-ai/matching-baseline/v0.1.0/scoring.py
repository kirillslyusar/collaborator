"""Pure offline scoring primitives, D67-D69. No external calls."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "scoring-config.json").read_text(encoding="utf-8"))
MATRIX = json.loads((ROOT / "goal-format-matrix.json").read_text(encoding="utf-8"))
RELATIONS = json.loads((ROOT / "attribute-relations.json").read_text(encoding="utf-8"))["relations"]

def weighted(weights, scores):
    if len(weights) != len(scores):
        raise ValueError("length mismatch")
    applicable = sum(w for w,s in zip(weights,scores) if s != "not_applicable")
    known = [(w,s) for w,s in zip(weights,scores) if s is not None and s != "not_applicable"]
    if any(not isinstance(s,(int,float)) or not 0 <= s <= 100 for w,s in known):
        raise ValueError("invalid score")
    total = sum(w for w,s in known)
    return (sum(w*s for w,s in known)/total if total else None, total/applicable if applicable else None)

def bilateral(a,b):
    if a is None or b is None:
        return None
    return 2*a*b/(a+b) if a+b else 0

def functional(scenarios):
    groups = {}
    for item in scenarios:
        if item["condition_state"] != "met":
            continue
        key = tuple(sorted(item["attribute_codes"]))
        value = CONFIG["functional"]["relation_scores"].get(item["type"])
        if value is not None:
            groups[key] = max(groups.get(key,0),value)
    if not groups:
        return None
    base = max(groups.values())
    f = CONFIG["functional"]
    return base+(100-base)*f["extra_factor"]*min(len(groups)-1,f["extra_cap"])

def goal_score(goal, format_id):
    return next(row["scores"][format_id] for row in MATRIX["rows"] if row["goal_id"] == goal)

def competition(substitutes=False,audience_overlap=False,market_overlap=False):
    level = "no_signal"
    if substitutes:
        level = "high" if audience_overlap and market_overlap else "medium" if audience_overlap or market_overlap else "low"
    return level,CONFIG["risk"][level]

def rank_score(a,b,coverage_a,coverage_b,risk="no_signal"):
    score = bilateral(a,b)
    if score is None or coverage_a is None or coverage_b is None:
        return None
    c = CONFIG["coverage"]
    return score*(c["intercept"]+c["slope"]*min(coverage_a,coverage_b))*CONFIG["risk"][risk]

def eligible(query_id,candidate_id,known_ids,available,hard_violation=False):
    if candidate_id not in known_ids:
        return False
    return candidate_id != query_id and available is True and not hard_violation

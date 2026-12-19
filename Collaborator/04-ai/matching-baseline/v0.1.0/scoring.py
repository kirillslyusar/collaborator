"""Validated pure offline scoring primitives, D67–D69. No external calls."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def number(value, maximum=100, name="score"):
    if type(value) not in (int, float) or not 0 <= value <= maximum:
        raise ValueError(f"invalid {name}")
    return value


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON key: {key}")
        out[key] = value
    return out


def _invalid_constant(value):
    raise ValueError(f"nonfinite JSON number: {value}")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs,
                      parse_constant=_invalid_constant)


CONFIG = read_json(ROOT / "scoring-config.json")
MATRIX = read_json(ROOT / "goal-format-matrix.json")
RELATIONS = read_json(ROOT / "attribute-relations.json")["relations"]


def _exact_keys(mapping, keys, name):
    if not isinstance(mapping, dict) or set(mapping) != set(keys):
        raise ValueError(f"invalid {name} keys")


def validate_scoring_config(config, matrix, dictionaries):
    """Structure, referential integrity and ranges, not empirical calibration."""
    if config["contract_version"] != dictionaries["contract_version"] or (
            matrix["dictionary_version"] != dictionaries["version"]):
        raise ValueError("configuration version mismatch")
    if config["unknown_side"] != "no_bilateral_score" or type(config["llm_calls"]) is not int or config["llm_calls"] != 0:
        raise ValueError("unsupported scoring policy")
    if config["condition_states"] != ["met", "not_met", "unknown"]:
        raise ValueError("invalid condition states")
    modes = {"exploration": ("functional", "semantic", "context"),
             "intent_based": ("functional", "intent", "semantic", "context")}
    _exact_keys(config["weights"], modes, "mode")
    groups = [(config["weights"][mode], keys) for mode, keys in modes.items()]
    groups += [(config["intent"], ("format", "goals", "interests", "geography", "audience")),
               ({k: v for k, v in config["semantic"].items() if k not in ("exact", "related")},
                ("theme", "aesthetic")),
               (config["context"], ("organization", "geography", "audience"))]
    for mapping, keys in groups:
        _exact_keys(mapping, keys, "weights")
        values = [number(v, name="weight") for v in mapping.values()]
        if not all(values) or not math.isclose(sum(values), 100, abs_tol=1e-9):
            raise ValueError("weights must be positive and sum to 100")
    functional = config["functional"]
    _exact_keys(functional["relation_scores"], ("ENABLES", "COMPLEMENTS"), "functional")
    for v in functional["relation_scores"].values():
        number(v)
    number(functional["extra_factor"], 1, "extra_factor")
    cap = functional["extra_cap"]
    if type(cap) is not int or cap < 0 or cap * functional["extra_factor"] > 1:
        raise ValueError("functional bonus out of range")
    _exact_keys(config["scale"], ("full", "partial", "mismatch"), "scale")
    for v in config["scale"].values():
        number(v)
    if not config["scale"]["full"] > config["scale"]["partial"] > config["scale"]["mismatch"]:
        raise ValueError("invalid score scale")
    if number(config["semantic"]["exact"]) < number(config["semantic"]["related"]):
        raise ValueError("invalid semantic scale")
    c = config["coverage"]
    _exact_keys(c, ("intercept", "slope"), "coverage")
    if number(c["intercept"], 1) + number(c["slope"], 1) > 1:
        raise ValueError("coverage coefficient out of range")
    risk = config["risk"]
    _exact_keys(risk, ("no_signal", "low", "medium", "high"), "risk")
    risk_values = [number(risk[k], 1, "risk factor") for k in ("no_signal", "low", "medium", "high")]
    if risk_values[0] != 1 or risk_values != sorted(risk_values, reverse=True):
        raise ValueError("invalid risk order")
    t = config["thresholds"]
    _exact_keys(t, ("high", "promising", "exploratory", "low"), "thresholds")
    limits = [number(t[k]) for k in ("high", "promising", "exploratory", "low")]
    if not (limits[0] > limits[1] > limits[2] > limits[3] == 0):
        raise ValueError("invalid thresholds")
    goals = {i["id"] for g in dictionaries["goals"] for i in g["items"]}
    formats = {i["id"] for g in dictionaries["formats"] for i in g["items"]}
    if (len(matrix["format_ids"]) != len(formats) or set(matrix["format_ids"]) != formats or
            len(matrix["rows"]) != len(goals) or {r["goal_id"] for r in matrix["rows"]} != goals):
        raise ValueError("incomplete or duplicate goal-format matrix")
    if set(matrix["scale"]) != {str(v) for v in config["scale"].values()}:
        raise ValueError("matrix scale differs")
    for row in matrix["rows"]:
        _exact_keys(row["scores"], formats, "matrix")
        if any(number(v) not in config["scale"].values() for v in row["scores"].values()):
            raise ValueError("invalid matrix cell")
    if matrix["status"] != "HYPOTHESIS":
        raise ValueError("matrix must remain hypothesis")


validate_scoring_config(CONFIG, MATRIX, read_json(ROOT / "dictionaries.json"))
_GOAL_MATRIX = {r["goal_id"]: r["scores"] for r in MATRIX["rows"]}


def weighted_covered(weights, scores, coverages):
    """Known fraction propagation; unknown=(None, 0), nonapplicable=(None, None)."""
    if not len(weights) == len(scores) == len(coverages):
        raise ValueError("length mismatch")
    applicable = known = total = 0
    for w, s, c in zip(weights, scores, coverages):
        if number(w, name="weight") <= 0:
            raise ValueError("weight must be positive")
        if s == "not_applicable":
            if c is not None:
                raise ValueError("not_applicable coverage must be null")
            continue
        if c is None:
            if s is not None:
                raise ValueError("known score requires coverage")
            continue
        number(c, 1, "coverage")
        applicable += w
        if s is None:
            if c != 0:
                raise ValueError("unknown score has positive coverage")
            continue
        number(s)
        if c == 0:
            raise ValueError("known score has zero coverage")
        known += w * c
        total += w * c * s
    return (min(100, total / known) if known else None, min(1, known / applicable) if applicable else None)


def weighted(weights, scores):
    return weighted_covered(weights, scores, [
        None if s == "not_applicable" else 0 if s is None else 1 for s in scores])


def bilateral(a, b):
    for value in (a, b):
        if value is not None:
            number(value)
    if a is None or b is None:
        return None
    return 2*a*b/(a+b) if a+b else 0


def functional(scenarios):
    groups = {}
    for item in scenarios:
        if item["condition_state"] not in CONFIG["condition_states"]:
            raise ValueError("unknown condition state")
        if item["condition_state"] != "met":
            continue
        key = tuple(sorted(set(item["attribute_codes"])))
        value = CONFIG["functional"]["relation_scores"].get(item["type"])
        if value is not None and len(key) == 2:
            groups[key] = max(groups.get(key, 0), value)
    used, chosen = set(), []
    for key, value in sorted(groups.items(), key=lambda x: (-x[1], x[0])):
        if not used.intersection(key):
            chosen.append(value)
            used.update(key)
    if not chosen:
        return None
    base = max(chosen)
    f = CONFIG["functional"]
    return base+(100-base)*f["extra_factor"]*min(len(chosen)-1, f["extra_cap"])


def goal_score(goal, format_id):
    # Unknown dictionary codes are unknown, not mismatch or uncaught StopIteration.
    if not isinstance(goal, str) or not isinstance(format_id, str):
        raise ValueError("invalid goal or format code")
    return _GOAL_MATRIX.get(goal, {}).get(format_id)


def competition(substitutes=False, audience_overlap=False, market_overlap=False):
    if any(v is not None and type(v) is not bool
           for v in (substitutes, audience_overlap, market_overlap)):
        raise ValueError("invalid risk signal")
    level = "no_signal"
    if substitutes is True:
        level = "high" if audience_overlap is True and market_overlap is True else (
            "medium" if audience_overlap is True or market_overlap is True else "low")
    return level, CONFIG["risk"][level]


def pair_scores(a, b, coverage_a, coverage_b, risk="no_signal"):
    score = bilateral(a, b)
    for coverage in (coverage_a, coverage_b):
        if coverage is not None:
            number(coverage, 1, "coverage")
    for value, coverage in ((a, coverage_a), (b, coverage_b)):
        if value is not None and (coverage is None or coverage == 0):
            raise ValueError("known score requires positive coverage")
        if value is None and coverage not in (None, 0):
            raise ValueError("unknown score has positive coverage")
    if risk not in CONFIG["risk"]:
        raise ValueError("unknown risk level")
    coverage = min(coverage_a, coverage_b) if None not in (coverage_a, coverage_b) else None
    c = CONFIG["coverage"]
    k_coverage = c["intercept"] + c["slope"] * coverage if coverage is not None else None
    k_risk = CONFIG["risk"][risk]
    rank = number(score * k_coverage * k_risk) if score is not None and k_coverage is not None else None
    return {"compatibility": score, "coverage": coverage, "coverage_factor": k_coverage,
            "risk_factor": k_risk, "rank_score": rank, "rank_band": rank_band(rank)}


def rank_score(a, b, coverage_a, coverage_b, risk="no_signal"):
    return pair_scores(a, b, coverage_a, coverage_b, risk)["rank_score"]


def rank_band(score):
    if score is None:
        return None
    number(score)
    for band, threshold in sorted(CONFIG["thresholds"].items(), key=lambda x: -x[1]):
        if score >= threshold:
            return band
    raise ValueError("no rank band")


def rank_rows(rows):
    """Only potential rows with numeric scores; ties by project ID, no score cutoff."""
    if len({r["project_id"] for r in rows}) != len(rows):
        raise ValueError("duplicate ranked ID")
    ranked = [r for r in rows if r["state"] == "potential" and r["rank_score"] is not None]
    for row in ranked:
        number(row["rank_score"])
    return [dict(r, rank=i+1) for i, r in enumerate(
        sorted(ranked, key=lambda r: (-r["rank_score"], r["project_id"])))]


def eligible(query_id, candidate_id, known_ids, available, hard_violation=False):
    if type(hard_violation) is not bool:
        raise ValueError("invalid hard violation")
    return candidate_id in known_ids and candidate_id != query_id and available is True and not hard_violation

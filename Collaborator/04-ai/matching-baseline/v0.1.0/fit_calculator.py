"""MB-05.4: compute directional Fit from scoped admissible evidence, not supplied scores."""
import json
from pathlib import Path
from scoring import CONFIG, RELATIONS, goal_score
from constraints import DICTIONARIES, formats_for

_TAGS = json.loads((Path(__file__).parent / "tag-classification.json").read_text(encoding="utf-8"))
SELECTABLE = {x["code"]: x["category_id"] for x in _TAGS["tags"] if x["selectable_as_interest"]}
GOALS = {i["id"] for g in DICTIONARIES["goals"] for i in g["items"]}
SCALE = {"full": 100, "partial": 50, "mismatch": 0}


def signal(value=None, refs=(), declarations=(), rules=(), reason=None):
    return {"score": value, "coverage": float(value is not None) if value != "not_applicable" else None,
            "fact_refs": sorted(set(refs)), "declaration_refs": sorted(set(declarations)),
            "rule_ids": sorted(set(rules)), "reason": reason}


def aggregate(items, weights=None):
    """Fractional coverage propagated; explicit no preference not applicable."""
    weights = weights or [1] * len(items)
    applicable = sum(w for w, x in zip(weights, items) if x["coverage"] is not None)
    known = sum(w * x["coverage"] for w, x in zip(weights, items)
                if x["coverage"] is not None and x["score"] is not None)
    total = sum(w * x["coverage"] * x["score"] for w, x in zip(weights, items)
                if x["coverage"] and isinstance(x["score"], (int, float)))
    out = signal(total / known if known else None,
                 [r for x in items for r in x["fact_refs"]],
                 [r for x in items for r in x["declaration_refs"]],
                 [r for x in items for r in x["rule_ids"]])
    out["coverage"] = known / applicable if applicable else None
    return out


def function_fit(scenarios, owner):
    applicable = [s for s in scenarios if s["condition_state"] == "met"
                  and s["benefit"].get(owner)]
    # Same endpoints even in different formats don't increase bonus.
    # Greedy disjoint basis is a deterministic conservative technical proposal.
    applicable.sort(key=lambda s: (-CONFIG["functional"]["relation_scores"][s["type"]],
                                   s["rule_id"], s["format_id"], s["source_project"]))
    chosen, used = [], set()
    for s in applicable:
        keys = {tuple(k) for k in s["attribute_keys"]}
        if keys & used:
            continue
        chosen.append(s)
        used |= keys
    if not chosen:
        return signal(reason="no supported independent scenario"), set(), []
    f = CONFIG["functional"]
    base = f["relation_scores"][chosen[0]["type"]]
    score = base + (100 - base) * f["extra_factor"] * min(len(chosen) - 1, f["extra_cap"])
    return signal(score, [r for s in chosen for r in s["fact_refs"]],
                  rules=[s["rule_id"] for s in chosen]), used, chosen


def _one_observation(snapshot, a, b, predicate, subject="", owner=None):
    state, refs = snapshot.observation((a, b), predicate, subject, tuple(SCALE), owner)
    return signal(SCALE.get(state), refs, reason="missing or conflicting observation" if state is None else None)


def _locations(snapshot, pid):
    # Only a specifically stated collaboration location, never headquarters or
    # a historic city. No geographic feasibility inferred from a raw city string.
    return [(c["value"], c["claim_id"]) for c in snapshot.by_project[pid]
            if c["kind"] == "city" and isinstance(c["value"], dict)
            and c["value"].get("role") == "collaboration_location"
            and isinstance(c["value"].get("location_id"), str)
            and c["value"]["location_id"]]


def _audiences(snapshot, pid):
    return [(c["value"]["audience_id"], c["claim_id"]) for c in snapshot.by_project[pid]
            if c["kind"] == "audience" and isinstance(c["value"], dict)
            and isinstance(c["value"].get("audience_id"), str) and c["value"]["audience_id"]]


def _context_signal(snapshot, owner, other, key):
    explicit = _one_observation(snapshot, owner, other, key)
    if explicit["score"] is not None or explicit["fact_refs"]:
        return explicit  # conflicting observations cannot be overridden
    if key == "geography":
        left = [(v["location_id"], ref) for v, ref in _locations(snapshot, owner)]
        right = [(v["location_id"], ref) for v, ref in _locations(snapshot, other)]
    elif key == "audience":
        left, right = _audiences(snapshot, owner), _audiences(snapshot, other)
    else:
        return explicit
    shared = {v for v, _ in left} & {v for v, _ in right}
    # A shared explicit location/audience is supporting evidence; disjoint sets
    # may be incomplete, so absence of overlap is unknown, not mismatch.
    if shared:
        return signal(100, [r for v, r in left + right if v in shared])
    return explicit


def _preference_signal(snapshot, owner, other, kind, desc):
    explicit = _one_observation(snapshot, owner, other, kind + "_preference", desc, owner)
    if explicit["score"] is not None or explicit["fact_refs"]:
        return explicit
    option, _, parameter = desc.partition(":")
    if kind == "geography" and option in ("city", "selected_locations", "domestic") and parameter:
        field = "country_id" if option == "domestic" else "location_id"
        refs = [ref for value, ref in _locations(snapshot, other) if value.get(field) == parameter]
        if refs:
            return signal(100, refs)
    if kind == "audience" and option == "similar":
        return _context_signal(snapshot, owner, other, "audience")
    return explicit


def _best(signals):
    known = [x for x in signals if isinstance(x["score"], (int, float))]
    return max(known, key=lambda x: x["score"]) if known else signal(reason="no supported comparison")


def _semantic(snapshot, a, b, relations, used):
    candidates = []
    # Exact thematic tag, not arbitrary same operational/industry attribute.
    for code in sorted(SELECTABLE):
        if SELECTABLE[code] == "style_positioning":
            continue
        keys = {(a, "tag", code), (b, "tag", code)}
        if keys & used:
            continue
        left, right = snapshot.attributes[a].get(("tag", code), []), snapshot.attributes[b].get(("tag", code), [])
        if left and right:
            candidates.append(signal(CONFIG["semantic"]["exact"], [c["claim_id"] for c in left + right]))
    for rel in relations:
        if not {tuple(k) for k in rel["attribute_keys"]} & used:
            candidates.append(signal(CONFIG["semantic"]["related"], rel["fact_refs"], rules=[rel["rule_id"]]))
    # Aesthetic must be explicit comparable evidence, not inferred from the product.
    return {"theme": _best(candidates), "aesthetic": _one_observation(snapshot, a, b, "aesthetic")}


def _intent(snapshot, owner, other, scenarios):
    # Only met scenarios may satisfy a declared goal or preferred format.
    by_format = {}
    for s in scenarios:
        if s["condition_state"] == "met" and s["benefit"].get(owner):
            by_format.setdefault(s["format_id"], s)
    goals = {}
    for i in snapshot.declared_intents(owner):
        goals.setdefault(i["goal"], []).append(i["intent_id"])
    goal_signals = []
    for g, ids in sorted(goals.items()):
        if g not in GOALS or not by_format:
            goal_signals.append(signal(declarations=ids, reason="unknown goal or no feasible format"))
            continue
        fmt = max(sorted(by_format), key=lambda f: goal_score(g, f))
        s = by_format[fmt]
        goal_signals.append(signal(goal_score(g, fmt), s["fact_refs"], ids, [s["rule_id"]]))
    interests = {}
    for i in snapshot.declarations["interests"][owner]:
        interests.setdefault(i["description"], []).append(i["interest_id"])
    interest_signals = []
    for desc, ids in sorted(interests.items()):
        codes = {desc} if desc in SELECTABLE else {
            c for c, cat in SELECTABLE.items() if desc == "interest_category:" + cat}
        hits = [c["claim_id"] for code in codes for c in snapshot.attributes[other].get(("tag", code), [])]
        if hits:
            interest_signals.append(signal(100, hits, ids))
            continue
        # Selected category is a single declaration, not many inferred interests.
        related = []
        for r in RELATIONS:
            if r["type"] != "SEMANTIC_RELATED":
                continue
            for source, target in ((r["source"], r["target"]), (r["target"], r["source"])):
                if source["kind"] == "tag" and source["code"] in codes:
                    claims = snapshot.attributes[other].get((target["kind"], target["code"]), [])
                    if claims:
                        related.append((r, claims))
        if related:
            r, claims = related[0]
            interest_signals.append(signal(50, [c["claim_id"] for c in claims], ids, [r["id"]]))
        else:
            interest_signals.append(signal(declarations=ids, reason="no supported interest link"))
    prefs = {k: {} for k in ("format", "geography", "audience")}
    unknown_prefs = []
    for p in snapshot.declarations["preferences"][owner]:
        kind, _, desc = p["description"].partition(":")
        if kind in prefs and desc:
            prefs[kind].setdefault(desc, []).append(p["preference_id"])
        else:
            unknown_prefs.append(p["preference_id"])
    result = {"goals": aggregate(goal_signals) if goal_signals else signal(),
              "interests": aggregate(interest_signals) if interest_signals else signal()}
    for kind, values in prefs.items():
        signals = []
        for desc, ids in sorted(values.items()):
            if desc == "no_preference":
                # Conflicting no_preference and concrete preferences stay unknown.
                signals.append(signal("not_applicable" if len(values) == 1 else None, declarations=ids))
            elif kind == "format":
                chosen = sorted(formats_for(desc) & by_format.keys())
                if chosen:
                    s = by_format[chosen[0]]
                    signals.append(signal(100, s["fact_refs"], ids, [s["rule_id"]]))
                else:
                    # An explicitly incompatible scenario may be recorded via a constraint;
                    # lack of a matching format is not proof of incompatibility.
                    incompatible = [s for s in scenarios if s["format_id"] in formats_for(desc)
                                    and any(c["owner"] == owner and c["hard"] and c["state"] == "violated"
                                            for c in s["constraints"])]
                    if incompatible and all(s["condition_state"] == "not_met"
                            for s in scenarios if s["format_id"] in formats_for(desc)):
                        signals.append(signal(0, [r for s in incompatible for r in s["fact_refs"]], ids))
                    elif by_format and formats_for(desc):
                        x = _one_observation(snapshot, owner, other, "format_preference", desc, owner)
                        if x["score"] == 100:  # exact match must come from a met scenario
                            x = signal(reason="no exact eligible format")
                        x["declaration_refs"] = ids
                        signals.append(x)
                    else:
                        signals.append(signal(declarations=ids))
            else:
                option = desc.split(":", 1)[0]
                opts = {x["id"] for x in DICTIONARIES["preferences"][kind]["options"]}
                if option not in opts or (kind == "geography" and option in
                        DICTIONARIES["preferences"]["geography"]["location_payload_for"] and ":" not in desc):
                    signals.append(signal(declarations=ids, reason="unknown preference"))
                    continue
                x = _preference_signal(snapshot, owner, other, kind, desc)
                x["declaration_refs"] = ids
                signals.append(x)
        result[kind] = aggregate(signals) if signals else signal()
    return result, unknown_prefs


def calculate(snapshot, owner, other, resolved):
    functional, used, chosen = function_fit(resolved["scenarios"], owner)
    detail = {"functional": functional}
    criteria = {}
    unknown_prefs = []
    if snapshot.mode == "intent_based":
        criteria["intent"], unknown_prefs = _intent(snapshot, owner, other, resolved["scenarios"])
    # Prevent duplicate propositions/evidence between observed Intent and Semantic/Context.
    intent_refs = {r for x in criteria.get("intent", {}).values() if x["coverage"]
                   for r in x["fact_refs"]}
    theme_relations = [r for r in resolved["semantic_relations"] if not set(r["fact_refs"]) & intent_refs]
    criteria["semantic"] = _semantic(snapshot, owner, other, theme_relations, used)
    criteria["context"] = {k: _context_signal(snapshot, owner, other, k)
                           for k in ("organization", "geography", "audience")}
    for name in ("semantic", "context"):
        for key, x in criteria[name].items():
            if x["coverage"] and set(x["fact_refs"]) & intent_refs:
                criteria[name][key] = signal("not_applicable", reason="evidence allocated to Intent")
    for name, values in criteria.items():
        detail[name] = aggregate(list(values.values()), [CONFIG[name][k] for k in values])
        detail[name]["criteria"] = values
    weights = CONFIG["weights"][snapshot.mode]
    out = aggregate([detail[k] for k in weights], list(weights.values()))
    out["fits"] = detail
    out["functional_scenarios"] = [{"rule_id": s["rule_id"], "format_id": s["format_id"],
                                     "benefit": s["benefit"][owner]} for s in chosen]
    out["unparsed_preference_refs"] = unknown_prefs
    return out

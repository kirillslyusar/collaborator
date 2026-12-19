"""MB-05.2: exact declaration mapping, conservative three-state checks."""
import json
from pathlib import Path

DICTIONARIES = json.loads((Path(__file__).parent / "dictionaries.json").read_text(encoding="utf-8"))
FORMAT_GROUPS = {g["id"]: frozenset(i["id"] for i in g["items"]) for g in DICTIONARIES["formats"]}
FORMATS = frozenset(f for group in FORMAT_GROUPS.values() for f in group)
CONSTRAINT_TYPES = frozenset(x["id"] for x in DICTIONARIES["constraints"])


def formats_for(code):
    return FORMAT_GROUPS.get(code, frozenset((code,)) if code in FORMATS else frozenset())


def evaluate(snapshot, a, b, format_id=None):
    """Pair checks first; forbidden formats are scoped to the actual scenario.
    Unknown hard constraints never silently pass. Soft effects stay diagnostic
    until ranking rules are finalized (except explicit format mismatch in Intent).
    """
    checks = []
    for owner, other in ((a, b), (b, a)):
        for item in snapshot.declarations["constraints"][owner]:
            kind, _, parameter = item["description"].partition(":")
            if kind == "forbidden_formats" and format_id is None:
                continue
            refs = []
            if kind == "forbidden_formats":
                allowed = formats_for(parameter)
                state = ("violated" if format_id in allowed else "clear") if allowed else None
            elif kind == "direct_competitors" and not parameter:
                v, refs = snapshot.observation((a, b), "direct_competitor", "", (True, False))
                state = None if v is None else "violated" if v else "clear"
            elif kind == "excluded_sectors" and parameter:
                hits = [c["claim_id"] for c in snapshot.by_project[other]
                        if (c["kind"] == "segment" or (c["kind"] == "tag" and parameter.startswith("sector:")))
                        and c["code"] == parameter]
                # absence of a code does not prove absence of a sector
                state = "violated" if hits else None
                refs = hits
                if not hits:
                    state, refs = snapshot.observation((a, b), "constraint",
                        item["constraint_id"], ("clear", "violated"), owner)
            elif kind == "resource_unavailable" and parameter and format_id is not None:
                # Only the relation resolver knows whether this resource is used.
                continue
            elif kind == "resource_unavailable" and parameter:
                continue
            elif kind in CONSTRAINT_TYPES:
                state, refs = snapshot.observation((a, b), "constraint",
                    item["constraint_id"], ("clear", "violated"), owner)
            else:
                state = None
            checks.append({"constraint_id": item["constraint_id"], "owner": owner,
                           "hard": item["hard"], "state": state or "unknown",
                           "format_id": format_id, "fact_refs": sorted(refs)})
    return checks


def resource_checks(snapshot, participants, resources, format_id):
    """Only declared prohibitions on resources actually used by this scenario."""
    checks = []
    for owner in participants:
        for item in snapshot.declarations["constraints"][owner]:
            kind, _, code = item["description"].partition(":")
            if kind != "resource_unavailable" or not code or (owner, code) not in resources:
                continue
            checks.append({"constraint_id": item["constraint_id"], "owner": owner,
                           "hard": item["hard"], "state": "violated", "format_id": format_id,
                           "fact_refs": []})
    return checks


def disposition(checks):
    if any(c["hard"] and c["state"] == "violated" for c in checks):
        return "excluded"
    if any(c["hard"] and c["state"] == "unknown" for c in checks):
        return "needs_input"
    return "clear"

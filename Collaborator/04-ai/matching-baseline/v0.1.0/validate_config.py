"""MB-02 structural self-check; standard library only. Not Matching Evals."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
DATA = ROOT / "02-research/data/structured-profiles"
CONTRACTS = ROOT / "04-ai/contracts/v0.2.0"


def read_csv(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def blob(path):
    raw = path.read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        assert key not in result, f"Duplicate JSON key: {key}"
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)


def unique(values):
    values = list(values)
    assert len(values) == len(set(values)), "Duplicate identifier or pair"
    return set(values)


def validate(d, t, r, taxonomy):
    keys = unique((x["kind"], x["code"]) for x in taxonomy)
    codes = {(x["kind"], x["code"]): x for x in taxonomy}
    reusable = {k for k in keys if codes[k]["status"] in
                {"pilot_proposed", "pilot_agent_created", "pilot_reconciled"}}
    for x in (d, t, r):
        assert x["version"] == "0.1.0" and x["decision"] == "D66"
        assert x["status"] == "REVIEW" and x["contract_version"] == "0.2.0"
        assert x["taxonomy"]["blob_sha"] == blob(DATA / "taxonomy.csv")
        assert {z["version"] for z in taxonomy} == {x["taxonomy"]["version"]}
    for name, expected_groups, expected_items in (("goals", 5, 16), ("formats", 7, 30)):
        groups = d[name]
        assert len(unique(g["id"] for g in groups)) == expected_groups
        items = [i for g in groups for i in g["items"]]
        assert len(unique(i["id"] for i in items)) == expected_items
        unique(i["label"].casefold() for i in items)
        assert all(i["label"].strip() for i in items)
    formats = {i["id"] for g in d["formats"] for i in g["items"]}
    assert len(unique(x["id"] for x in d["constraints"])) == 8
    for name in ("geography", "audience"):
        assert "no_preference" in unique(x["id"] for x in d["preferences"][name]["options"])
    assert d["preferences"]["format"]["exclusive_only_if_explicit"] is True
    cats = unique(x["id"] for x in t["categories"])
    assert unique(x["code"] for x in t["tags"]) == {code for kind, code in keys if kind == "tag"}
    for x in t["tags"]:
        assert x["reason"].strip()
        if x["selectable_as_interest"]:
            assert x["category_id"] in cats and ("tag", x["code"]) in reusable
        else:
            assert x["category_id"] is None
    assert {x["category_id"] for x in t["tags"] if x["selectable_as_interest"]} == cats
    assert set(r["types"]) == {"EQUIVALENT", "COMPLEMENTS", "ENABLES", "SEMANTIC_RELATED", "SUBSTITUTES"}
    unique(x["id"] for x in r["relations"])
    pairs = []
    for x in r["relations"]:
        a, b = [(x[k]["kind"], x[k]["code"]) for k in ("source", "target")]
        assert a != b and a in reusable and b in reusable
        pairs.append(tuple(sorted((a,b))))
        assert x["status"] == "HYPOTHESIS" and x["provenance"].strip()
        assert x["rationale"].strip() and x["conditions"]
        assert all(c["kind"] == "scenario_specific" and c["description"].strip() for c in x["conditions"])
        assert x["direction"] == ("source_to_target" if x["type"] == "ENABLES" else "symmetric")
        assert x["direction"] == r["types"][x["type"]]["direction"]
        assert set(x["format_ids"]) <= formats
        unique(x["format_ids"])
        if x["type"] in {"COMPLEMENTS","ENABLES"}:
            assert x["format_ids"] and all(isinstance(v,str) and v.strip() for v in x["potential_benefit"].values())
        else:
            assert not x["format_ids"] and all(v is None for v in x["potential_benefit"].values())
        assert not {"weight","score","probability","fact_ref"} & x.keys()
    unique(pairs)
    return reusable


def main():
    from copy import deepcopy
    d,t,r = [read_json(BASE / n) for n in ("dictionaries.json","tag-classification.json","attribute-relations.json")]
    taxonomy, projects, attrs, evidence = [read_csv(n) for n in ("taxonomy.csv","projects.csv","attributes.csv","evidence.csv")]
    reusable = validate(d,t,r,taxonomy)
    from scoring import validate_scoring_config
    validate_scoring_config(read_json(BASE / "scoring-config.json"),
                            read_json(BASE / "goal-format-matrix.json"), d)
    pids = unique(p["project_id"] for p in projects)
    assert len(pids) == 19
    unique(a["attribute_id"] for a in attrs)
    emap = {e["evidence_id"]: e for e in evidence}
    assert len(emap) == len(evidence)
    assert all(a["project_id"] in pids and a["evidence_id"] in emap and
               emap[a["evidence_id"]]["project_id"] == a["project_id"] for a in attrs)
    assert all((a["kind"],a["code"]) in {(z["kind"],z["code"]) for z in taxonomy} for a in attrs)
    index = {}
    for a in attrs:
        key = (a["kind"],a["code"])
        if key in reusable and a["classification_status"] in {"ready_for_owner_review", "needs_owner_review"}:
            index.setdefault(key,set()).add(a["project_id"])
    applicable_shape = 0
    for x in r["relations"]:
        a,b = [(x[k]["kind"],x[k]["code"]) for k in ("source","target")]
        applicable_shape += any(p != q for p in index.get(a,()) for q in index.get(b,()))
    # Check the existing schema fields, not schema evolution.
    defs = read_json(CONTRACTS / "common.schema.json")["$defs"]
    for name, field in (("intent","goal"),("interest","description"),("preference","description"),("constraint","description")):
        assert field in defs[name]["required"] and defs[name]["additionalProperties"] is False
    assert defs["constraint"]["properties"]["hard"]["type"] == "boolean"
    assert read_json(CONTRACTS / "matching.schema.json")["$defs"]["request"]["properties"]["input"]["properties"]["mode"]["enum"] == ["exploration","intent_based"]
    # Regression: ensure validator rejects representative corruptions.
    mutations = [
        lambda a,b,c: c["relations"][0]["source"].update(code="absent"),
        lambda a,b,c: c["relations"].append(dict(c["relations"][0], id="REL-X", source=c["relations"][0]["target"], target=c["relations"][0]["source"])),
        lambda a,b,c: c["relations"][0].update(status="AGREED"),
        lambda a,b,c: c["relations"][0].update(conditions=[]),
        lambda a,b,c: c["relations"][0].update(format_ids=["absent"]),
        lambda a,b,c: c["relations"][0]["source"].update(kind="resource",code="resource:contract_manufacturing_access"),
        lambda a,b,c: c["relations"][0]["source"].update(kind="resource",code="resource:jeweler_team_access"),
        lambda a,b,c: b["tags"][0].update(category_id="absent"),
        lambda a,b,c: c["relations"][7].update(direction="symmetric"),
        lambda a,b,c: c["relations"][0]["potential_benefit"].update(target=None),
    ]
    for mutate in mutations:
        copies = [deepcopy(x) for x in (d,t,r)]
        mutate(*copies)
        try:
            validate(*copies,taxonomy)
        except AssertionError:
            continue
        raise AssertionError("Corruption was accepted")
    print("PASS: structural configuration, scoring matrix and source references")
    print("taxonomy",len(taxonomy),"reusable",len(reusable),"tags",len(t["tags"]),"selectable",sum(x["selectable_as_interest"] for x in t["tags"]))
    print("profiles",len(projects),"QA",dict(Counter(p["classification_qa_status"] for p in projects)),"attributes",len(attrs),"evidence",len(evidence))
    print("relations",len(r["relations"]),dict(Counter(x["type"] for x in r["relations"])))
    print("cross-project code co-occurrence (not eligibility):",applicable_shape,"/",len(r["relations"]))
    print("negative checks",len(mutations),"/",len(mutations))
    for p in (DATA/"taxonomy.csv",DATA/"projects.csv",DATA/"attributes.csv",DATA/"evidence.csv",CONTRACTS/"common.schema.json",CONTRACTS/"matching.schema.json"):
        print(p.name,blob(p))


if __name__ == "__main__":
    main()

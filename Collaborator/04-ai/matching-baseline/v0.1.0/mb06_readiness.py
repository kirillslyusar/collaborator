"""Read-only legacy readiness and code-shape inventory; NEVER a recommendation run."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from scoring import ROOT, RELATIONS, read_json
from test_mb06_e2e import VECTORS, check_case

DATA = ROOT.parents[2] / "02-research/data/structured-profiles"
REUSABLE = {"pilot_proposed", "pilot_agent_created", "pilot_reconciled"}
ACTIVE_SHAPE = {"ready_for_owner_review", "needs_owner_review"}
LEGACY_CHECKED = {"official_verified", "partner_verified"}
FUNCTIONAL = {"COMPLEMENTS", "ENABLES"}


def read(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader), set(reader.fieldnames)


def index(rows, field):
    result = {x[field]: x for x in rows}
    if len(result) != len(rows):
        raise ValueError("duplicate " + field)
    return result


def components(vertices, edges):
    graph = {pid: set() for pid in vertices}
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)
    left = set(vertices)
    groups = []
    while left:
        seed = min(left)
        seen, todo = set(), [seed]
        while todo:
            v = todo.pop()
            if v not in seen:
                seen.add(v)
                todo.extend(graph[v] - seen)
        groups.append(sorted(seen))
        left -= seen
    return graph, sorted(groups, key=lambda g: (-len(g), g))


def inspect():
    projects, pcols = read("projects.csv")
    attrs, acols = read("attributes.csv")
    evidence, ecols = read("evidence.csv")
    tax, _ = read("taxonomy.csv")
    pmap, emap = index(projects, "project_id"), index(evidence, "evidence_id")
    index(attrs, "attribute_id")
    codes = {(x["kind"], x["code"]): x for x in tax}
    assert len(codes) == len(tax)
    # These fields are required by existing contract but not provided by legacy CSV.
    # If a future source supplies them, this diagnostic must be reviewed, not
    # silently report false blockers or auto-promote all rows.
    assert not {"snapshot_id", "gate", "identity_status"} & pcols
    assert not {"qa", "qa_status", "verification", "temporal", "knowledge", "nature"} & acols
    assert "relation" not in ecols
    by_project, shape = defaultdict(list), defaultdict(lambda: defaultdict(list))
    excluded = Counter()
    for a in attrs:
        pid = a["project_id"]
        ev = emap[a["evidence_id"]]
        assert pid in pmap and ev["project_id"] == pid and ev["claim_ref"] == a["attribute_id"]
        assert ev["evidence_status"] == a["evidence_status"]
        by_project[pid].append(a)
        key = (a["kind"], a["code"])
        assert key in codes
        if a["classification_status"] not in ACTIVE_SHAPE:
            excluded["inactive_legacy_classification"] += 1
        elif codes[key]["status"] not in REUSABLE:
            excluded["taxonomy_not_reusable"] += 1
        elif a["evidence_status"] not in LEGACY_CHECKED or not ev["checked_at"] or not ev["source_url"]:
            excluded["legacy_evidence_not_checked"] += 1
        else:
            # Exact code inventory, NOT verified Claims, no condition or availability assumed.
            shape[pid][key].append(a["attribute_id"])

    rows, edges, all_positive, rule_ids = [], [], [], set()
    for a, b in combinations(sorted(pmap), 2):
        found, endpoint_refs = defaultdict(set), set()
        for rule in RELATIONS:
            sk = (rule["source"]["kind"], rule["source"]["code"])
            tk = (rule["target"]["kind"], rule["target"]["code"])
            for source, target in ((a, b), (b, a)):
                if sk in shape[source] and tk in shape[target]:
                    found[rule["type"]].add(rule["id"])
                    endpoint_refs.update(shape[source][sk] + shape[target][tk])
                    rule_ids.add(rule["id"])
        f = found["COMPLEMENTS"] | found["ENABLES"]
        sem, risk = found["SEMANTIC_RELATED"], found["SUBSTITUTES"]
        if f:
            edges.append((a, b))
        if f or sem:
            all_positive.append((a, b))
        rows.append({"project_a_id": a, "project_a": pmap[a]["project_name"],
                     "project_b_id": b, "project_b": pmap[b]["project_name"],
                     "functional_rule_ids": ";".join(sorted(f)),
                     "semantic_rule_ids": ";".join(sorted(sem)),
                     "substitute_rule_ids": ";".join(sorted(risk)),
                     "legacy_attribute_ids": ";".join(sorted(endpoint_refs)),
                     "hypothesis_status": "HYPOTHESIS" if f or sem or risk else "NO_CODE_SIGNAL",
                     "condition_state": "NOT_EVALUATED", "matching_status": "BLOCKED_UNMAPPED",
                     "compatibility": "", "rank_score": ""})
    graph, groups = components(pmap, edges)
    positive_graph, positive_groups = components(pmap, all_positive)
    profile_rows = []
    for pid, project in sorted(pmap.items()):
        aa = by_project[pid]
        profile_rows.append({"project_id": pid, "project_name": project["project_name"],
                             "legacy_owner_review": project["owner_review_status"],
                             "legacy_profile_qa": project["classification_qa_status"],
                             "legacy_attributes": len(aa),
                             "code_shape_attributes": sum(map(len, shape[pid].values())),
                             "functional_code_neighbors": len(graph[pid]),
                             "functional_or_semantic_code_neighbors": len(positive_graph[pid]),
                             "contract_ready": "NOT_ESTABLISHED",
                             "blockers": "identity_status;accepted_snapshot_gate;claim_qa;claim_verification_temporal_knowledge_nature;evidence_relation"})
    formats = {f for r in RELATIONS if r["type"] in FUNCTIONAL for f in r["format_ids"]}
    dictionaries = read_json(ROOT / "dictionaries.json")
    format_groups = [{"group": g["id"], "configured": len(g["items"]),
                      "reachable_by_functional_rule": sum(i["id"] in formats for i in g["items"]),
                      "no_functional_rule": [i["id"] for i in g["items"] if i["id"] not in formats]}
                     for g in dictionaries["formats"]]
    summary = {
        "scope": "legacy_code_shape_only_NOT_MATCHING_NOT_ELIGIBILITY",
        "profiles": len(projects), "attributes": len(attrs), "evidence": len(evidence),
        "legacy_owner_review": dict(Counter(p["owner_review_status"] for p in projects)),
        "legacy_profile_qa": dict(Counter(p["classification_qa_status"] for p in projects)),
        "legacy_evidence_status": dict(Counter(a["evidence_status"] for a in attrs)),
        "legacy_availability": dict(Counter(a["partner_availability"] for a in attrs)),
        "code_shape_attributes": sum(len(ids) for values in shape.values() for ids in values.values()),
        "shape_exclusions": dict(excluded),
        "contract_ready_profiles_from_supplied_metadata": 0,
        "contract_ready_claims_from_supplied_metadata": 0,
        "pairs_total": len(rows), "directional_pair_space": len(rows)*2,
        "real_matching_runs": 0, "real_ranked_pairs": 0,
        "functional_code_pairs": len(edges),
        "functional_code_density": len(edges)/len(rows) if rows else None,
        "functional_or_semantic_code_density": len(all_positive)/len(rows) if rows else None,
        "functional_format_count": len(formats), "format_reachability": format_groups,
        "semantic_code_pairs": sum(bool(x["semantic_rule_ids"]) for x in rows),
        "substitute_code_pairs": sum(bool(x["substitute_rule_ids"]) for x in rows),
        "functional_or_semantic_code_pairs": len(all_positive),
        "functional_code_isolated": sorted(p for p in pmap if not graph[p]),
        "positive_code_isolated": sorted(p for p in pmap if not positive_graph[p]),
        "functional_code_components": groups, "positive_code_components": positive_groups,
        "rule_ids_with_code_cooccurrence": sorted(rule_ids),
        "missing_metadata": {"profiles": ["identity_status", "current snapshot and linked owner acceptance",
                                             "review version/date or verified equivalence", "structured QA issues"],
                             "claims": ["per-claim QA", "knowledge/nature/origin", "verification/current temporal",
                                        "active mapping (legacy status is not contract status)"],
                             "evidence": ["explicit supports/refutes relation"]},
        "sha256": {n: hashlib.sha256((DATA/n).read_bytes()).hexdigest()
                   for n in ("projects.csv", "attributes.csv", "evidence.csv", "taxonomy.csv")},
        "configuration_sha256": {n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                                 for n in ("fixtures-dev.json", "scoring-config.json", "attribute-relations.json",
                                           "goal-format-matrix.json", "dictionaries.json", "tag-classification.json")}
    }
    return summary, profile_rows, rows


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output_dir", type=Path)
    args = p.parse_args()
    summary, profiles, pairs = inspect()
    cases = [check_case(c) for c in VECTORS]
    args.output_dir.mkdir(parents=True, exist_ok=False)
    (args.output_dir / "readiness-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    write_csv(args.output_dir/"profile-readiness.csv", profiles)
    write_csv(args.output_dir/"pair-code-shape.csv", pairs)
    write_csv(args.output_dir/"dev-e2e-results.csv", cases)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("sha256","missing_metadata","rule_ids_with_code_cooccurrence","functional_code_components","positive_code_components")}, ensure_ascii=False))
    print("dev replay", len(cases), "PASS")


if __name__ == "__main__":
    main()

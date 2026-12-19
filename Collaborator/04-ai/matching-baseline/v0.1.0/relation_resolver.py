"""MB-05.3: exact kind/code and directed, versioned inter-attribute hypotheses."""
from scoring import RELATIONS
from constraints import evaluate, resource_checks, disposition


def resolve(snapshot, a, b):
    scenarios, themes, substitutes = [], [], []
    for rule in RELATIONS:
        sk = (rule["source"]["kind"], rule["source"]["code"])
        tk = (rule["target"]["kind"], rule["target"]["code"])
        for source, target in ((a, b), (b, a)):
            left = snapshot.attributes[source].get(sk, [])
            right = snapshot.attributes[target].get(tk, [])
            if not left or not right:
                continue
            refs = sorted({c["claim_id"] for c in left + right})
            base = {"rule_id": rule["id"], "type": rule["type"], "status": rule["status"],
                    "source_project": source, "target_project": target,
                    "attribute_codes": [sk[1], tk[1]],
                    "attribute_keys": [(source, *sk), (target, *tk)],
                    "fact_refs": refs, "rationale": rule["rationale"],
                    "conditions": [x["description"] for x in rule["conditions"]]}
            if rule["type"] == "SEMANTIC_RELATED":
                themes.append(base)
                continue
            if rule["type"] == "SUBSTITUTES":
                substitutes.append(base)
                continue
            if rule["type"] not in ("COMPLEMENTS", "ENABLES"):
                continue
            for fmt in rule["format_ids"]:
                checks = evaluate(snapshot, a, b, fmt)
                resource_keys = {(source, sk[1])} if sk[0] == "resource" else set()
                if tk[0] == "resource":
                    resource_keys.add((target, tk[1]))
                checks += resource_checks(snapshot, (a, b), resource_keys, fmt)
                states, condition_refs = [], []
                for idx, condition in enumerate(rule["conditions"]):
                    state, proof = snapshot.observation((a, b), "condition",
                        f'{rule["id"]}:{fmt}:{idx}', ("met", "not_met"), source)
                    states.append({"description": condition["description"], "state": state or "unknown",
                                   "fact_refs": proof})
                    condition_refs.extend(proof)
                # Possession never proves availability; contradictory availability stays unknown.
                for claims in (left, right):
                    if claims[0]["kind"] != "resource":
                        continue
                    availability = {c["partner_availability"] for c in claims}
                    support = [c["availability_claim_id"] for c in claims if c["availability_claim_id"]]
                    state = ("met" if availability == {"confirmed"} else
                             "not_met" if availability == {"unavailable"} else "unknown")
                    states.append({"description": "partner_availability", "state": state,
                                   "fact_refs": sorted(support)})
                    condition_refs.extend(support)
                gate = disposition(checks)
                state = ("not_met" if gate == "excluded" or any(c["state"] == "not_met" for c in states)
                         else "unknown" if gate == "needs_input" or any(c["state"] == "unknown" for c in states)
                         else "met")
                benefit = {source: rule["potential_benefit"]["source"],
                           target: rule["potential_benefit"]["target"]}
                scenarios.append(dict(base, format_id=fmt, condition_state=state,
                                      condition_checks=states, constraints=checks,
                                      benefit=benefit, fact_refs=sorted(set(refs + condition_refs +
                                          [r for c in checks for r in c["fact_refs"]]))))
    return {"scenarios": scenarios, "semantic_relations": themes, "substitutes": substitutes}

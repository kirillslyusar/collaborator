"""D93 compact semantic DTO and exact alias resolution; no transport."""
from copy import deepcopy
from dataclasses import dataclass

from prepare_top_k import guards, LABEL, prepare, TOP3
import compact_dto as legacy

# Reuse the old JSON-schema helpers and output guards, not the paid runner.
obj, arr, enum, nullable = legacy.obj, legacy.arr, legacy.enum, legacy.nullable
TEXT, REFS, SEVERITY = legacy.TEXT, legacy.REFS, legacy.SEVERITY
BOOL = {"type": "boolean"}
UNKNOWN = obj({"message": TEXT, "material": BOOL})
ISSUES = arr(obj({"severity": SEVERITY, "message": TEXT}))
BASIS = obj({"attributes": REFS, "goals": REFS, "formats": REFS,
             "hypotheses": arr(TEXT), "unknowns": arr(UNKNOWN)})
IDEA = obj({"title": TEXT, "description": TEXT, "benefit_a": TEXT, "benefit_b": TEXT,
            "contribution_a": TEXT, "contribution_b": TEXT, "steps": arr(TEXT, 1),
            "risks": arr(TEXT), "resources": arr(obj({"ref": TEXT, "material": BOOL})),
            "basis": BASIS})
FINDING = obj({"type": enum("unsupported", "constraint_violation", "fabricated_consent",
                           "unknown_availability", "other"), "severity": SEVERITY,
               "message": TEXT, "refs": REFS, "recommendation": nullable(TEXT)})
VALIDATION = obj({"verdict": enum("pass", "revise", "reject"),
                  "findings": arr(FINDING), "basis": BASIS})
SCHEMAS = {stage: obj({"status": enum("ok", "needs_input", "error"),
                      "reason": nullable(TEXT), "issues": ISSUES, "result": nullable(result)})
           for stage, result in (("ideation", IDEA), ("validation", VALIDATION))}
VALIDATORS = {k: legacy.Draft202012Validator(v) for k, v in SCHEMAS.items()}
SCHEMA_DIGEST = guards.digest(guards.canonical(SCHEMAS))

@dataclass(frozen=True)
class PairContext:
    """Stored immutable canonical strings; model gets only the projected view."""
    scope_json: str
    aliases_json: str
    view_json: str

    @property
    def scope(self):
        return guards.strict_json(self.scope_json)

    @property
    def aliases(self):
        return guards.strict_json(self.aliases_json)

    @property
    def view(self):
        return guards.strict_json(self.view_json)

    @property
    def digest(self):
        return guards.digest(guards.canonical([self.scope_json, self.aliases_json, self.view_json]))

    @property
    def partner(self):
        return self.scope["participants"][1]["project_id"]

def _project(packet):
    scope = guards.scoped_payload(packet)
    scope["dataset"] = LABEL
    pids = [p["project_id"] for p in scope["participants"]]
    guards.require(pids[0] == "COL-0012" and pids[1] in TOP3, "PAIR_SCOPE")
    sides = dict(zip(pids, ("A", "B")))
    aliases, by_id, counters = {}, {}, {}
    attributes, declarations = [], []
    def add(prefix, id_, kind, side):
        counters[prefix] = counters.get(prefix, 0) + 1
        alias = prefix + str(counters[prefix])
        guards.require(id_ not in by_id, "DUPLICATE_REF")
        aliases[alias] = {"id": id_, "kind": kind, "side": side}
        by_id[id_] = alias
        return alias
    for a in sorted(scope["research_attributes"], key=lambda x: x["attribute_id"]):
        side = sides[a["project_id"]]
        alias = add("R" if a["kind"] == "resource" else side, a["attribute_id"], a["kind"], side)
        attributes.append({"ref": alias, "side": side,
            **{k: a[k] for k in ("kind", "label", "source_claim", "assurance", "origin",
                                "source_url", "checked_at", "stored_status", "limitations",
                                "partner_availability", "conditions")}})
    for d in sorted(scope["synthetic_declarations"], key=lambda x: x["ref_id"]):
        side = sides[d["project_id"]]
        alias = add("G" if d["kind"] == "goal" else "F", d["ref_id"], d["kind"], side)
        declarations.append({"ref": alias, "side": side, "kind": d["kind"],
                             "label": d["label_ru"], "origin": "synthetic"})
    matching = deepcopy(scope["matching_hypothesis"])
    matching["basis_refs"] = [by_id[x] for x in matching.pop("basis_ids")]
    view = {"dataset": LABEL, "generation_allowed": False, "execution_mode": "offline_mock_only",
            "participants": [{"side": sides[p["project_id"]], "name": p["name"]} for p in scope["participants"]],
            "attributes": attributes, "synthetic_declarations": declarations,
            "matching_hypothesis": matching, "constraints_note": scope["constraints_note"]}
    return PairContext(*(guards.canonical(x) for x in (scope, aliases, view)))

def load_contexts():
    selection, prepared = prepare()
    return selection, tuple(_project(p) for p in prepared["packets"])

def resolve(ctx, refs, kinds):
    table = ctx.aliases
    guards.require(len(refs) == len(set(refs)), "ALIAS_DUPLICATE")
    result = []
    for ref in refs:
        guards.require(ref in table, "ALIAS_UNKNOWN")
        row = table[ref]
        guards.require(row["kind"] in kinds, "ALIAS_WRONG_KIND")
        result.append(row["id"])
    return result

ATTRIBUTES = {"competency", "product", "service", "tag", "resource"}

def _parse(stage, raw):
    guards.require(isinstance(raw, str) and len(raw.encode("utf-8")) <= guards.MAX_OUTPUT_BYTES,
                   "DTO_SIZE")
    dto = guards.strict_json(raw)
    legacy.assert_schema(VALIDATORS[stage], dto, "DTO_SCHEMA")
    return dto

def _basis(ctx, basis):
    return {"attribute_ids": resolve(ctx, basis["attributes"], ATTRIBUTES),
            "goal_ids": resolve(ctx, basis["goals"], {"goal"}),
            "format_ids": resolve(ctx, basis["formats"], {"format"}),
            "hypotheses": basis["hypotheses"],
            "unknowns": [("material: " if u["material"] else "nonmaterial: ") + u["message"]
                         for u in basis["unknowns"]]}

def _normalize(stage, dto, ctx):
    # No arbitrary references in generic issues: the unchanged body schema
    # permits empty object_refs. Findings still support explicit typed aliases.
    z = deepcopy(dto)
    for issue in z["issues"]:
        issue["refs"] = []
    r = z["result"]
    if r is None:
        return z
    r["basis"] = _basis(ctx, r["basis"])
    if stage == "ideation":
        resource_refs = [r["ref"] for r in r["resources"]]
        ids = resolve(ctx, resource_refs, {"resource"})
        r["resources"] = [{"attribute_id": rid, "material": item["material"]}
                          for rid, item in zip(ids, r["resources"])]
        for rid in ids:
            if rid not in r["basis"]["attribute_ids"]:
                r["basis"]["attribute_ids"].append(rid)
    else:
        for f in r["findings"]:
            f["attribute_ids"] = resolve(ctx, f.pop("refs"), ATTRIBUTES)
    return z

@dataclass(frozen=True)
class GuardedIdea:
    context_digest: str
    dto_json: str
    body_json: str

    @property
    def body(self):
        return guards.strict_json(self.body_json)

    @property
    def dto(self):
        return guards.strict_json(self.dto_json)

def assemble_ideation(raw, ctx, *, concept_size_limit=guards.MAX_CONCEPT_BYTES):
    dto = _parse("ideation", raw)
    body = legacy.assemble("ideation", _normalize("ideation", dto, ctx), ctx.scope, concept_size_limit=concept_size_limit)
    if body["status"] == "ok":
        for c in body["result"]["concepts"]:
            c["concept_id"] = "D93-COL-0012-" + ctx.partner + "-01"
    guards.verify_body("ideation", body, ctx.scope, concept_size_limit=concept_size_limit)
    return GuardedIdea(ctx.digest, guards.canonical(dto), guards.canonical(body))

def validation_view(ctx, idea, *, concept_size_limit=guards.MAX_CONCEPT_BYTES):
    guards.require(idea.context_digest == ctx.digest, "CONTEXT_MISMATCH")
    checked = assemble_ideation(idea.dto_json, ctx, concept_size_limit=concept_size_limit)
    guards.require(checked.body_json == idea.body_json, "IDEATION_CHAIN_MISMATCH")
    guards.require(idea.body["status"] == "ok" and len(idea.body["result"]["concepts"]) == 1
                   and not guards.critical("ideation", idea.body), "VALIDATION_INPUT")
    # Same context, the original guarded semantic DTO, and machine-derived
    # material status. No new research or invented attribution.
    return {**ctx.view, "idea": idea.dto["result"], "ideation_issues": idea.dto["issues"]}

def assemble_validation(raw, ctx, idea, *, concept_size_limit=guards.MAX_CONCEPT_BYTES):
    validation_view(ctx, idea, concept_size_limit=concept_size_limit)  # Verify exact chain before interpreting output.
    dto = _parse("validation", raw)
    concept = idea.body["result"]["concepts"][0]
    body = legacy.assemble("validation", _normalize("validation", dto, ctx), ctx.scope, concept)
    guards.verify_body("validation", body, ctx.scope, concept)
    if body["status"] == "ok":
        r = dto["result"]
        material = any(u["material"] for u in idea.dto["result"]["basis"]["unknowns"] + r["basis"]["unknowns"])
        guards.require(not material or r["verdict"] != "pass", "MATERIAL_UNKNOWN")
    return body

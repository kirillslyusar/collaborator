"""D91: explicit resource references, strict D90 DTO schema and inherited guards."""
from copy import deepcopy
import compact_dto as prior
import live_review as old

SCHEMAS=prior.SCHEMAS
SCHEMA_DIGEST=prior.SCHEMA_DIGEST
SchemaRejected=prior.SchemaRejected

def allowed_resources(scope):
    """Only existing typed resources from the admitted snapshot; nothing inferred."""
    return [{"attribute_id":a["attribute_id"],"project_id":a["project_id"],
             "label":a["label"],"availability":a["partner_availability"]}
            for a in scope["research_attributes"] if a["kind"]=="resource"]

def assemble(stage,dto,scope,concept=None):
    prior.assert_schema(prior.VALIDATORS[stage],dto,"DTO_SCHEMA")
    # No semantic repair: only explicitly selected, eligible resource IDs can
    # also populate the technical evidence basis. Unknowns/availability unchanged.
    normalized=deepcopy(dto)
    r=normalized["result"]
    if stage=="ideation" and normalized["status"]=="ok" and r is not None:
        attrs=old.index(scope["research_attributes"],"attribute_id")
        ids=r["basis"]["attribute_ids"]
        seen=set()
        for res in r["resources"]:
            k=res["attribute_id"]
            old.require(k in attrs,"RESOURCE_UNKNOWN_ID")
            old.require(attrs[k]["kind"]=="resource","RESOURCE_WRONG_KIND")
            old.require(k not in seen,"RESOURCE_DUPLICATE")
            seen.add(k)
            if k not in ids:
                ids.append(k)
    body=prior.assemble(stage,normalized,scope,concept)
    if stage=="ideation" and body["status"]=="ok":
        for c in body["result"]["concepts"]:
            c["concept_id"]="D91-"+c["participant_ids"][0]+"-"+c["participant_ids"][1]+"-01"
    prior.assert_schema(old.VALIDATORS[stage],body,"OUTPUT_SCHEMA")
    old.verify_body(stage,body,scope,concept)
    return body

def draft_text(dto,blocked_values=()):
    """Extract only bounded title and description from structurally valid idea.
    Local quarantine; caller must never pass this as a product result.
    """
    if not isinstance(dto,dict) or not prior.VALIDATORS["ideation"].is_valid(dto):
        return None
    r=dto["result"]
    if dto["status"]!="ok" or r is None:
        return None
    title,description=r["title"],r["description"]
    try:
        if len(title.encode("utf-8"))>512 or len(description.encode("utf-8"))>4000:
            return None
    except UnicodeError:
        return None
    if any(v and v in title+"\n"+description for v in blocked_values):
        return None
    return {"title":title,"description":description}

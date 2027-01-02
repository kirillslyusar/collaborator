"""D90 dev-only semantic DTO -> existing guarded body. No network or AI-02 exchange."""
from hashlib import sha256
import json
from jsonschema import Draft202012Validator
import live_review as old

TEXT={"type":"string","minLength":1,"pattern":r"\S"}
NULL={"type":"null"}
def obj(props):
    return {"type":"object","properties":props,"required":list(props),"additionalProperties":False}
def arr(items,minimum=0,unique=False):
    return {"type":"array","items":items,"minItems":minimum,**({"uniqueItems":True} if unique else {})}
def nullable(schema):
    return {"anyOf":[schema,NULL]}
def enum(*values):
    return {"enum":list(values)}
REFS=arr(TEXT,unique=True)
SEVERITY=enum("info","warning","critical")
ISSUES=arr(obj({"severity":SEVERITY,"message":TEXT,"refs":REFS}))
BASIS=obj({"attribute_ids":REFS,"goal_ids":REFS,"format_ids":REFS,
           "hypotheses":arr(TEXT),"unknowns":arr(TEXT)})
CONCEPT=obj({"title":TEXT,"description":TEXT,"benefit_a":TEXT,"benefit_b":TEXT,
             "contribution_a":TEXT,"contribution_b":TEXT,"steps":arr(TEXT,1),"risks":arr(TEXT),
             "resources":arr(obj({"attribute_id":TEXT,"material":{"type":"boolean"}})),
             "basis":BASIS})
FINDING=obj({"type":enum("unsupported","constraint_violation","fabricated_consent","unknown_availability","other"),
             "severity":SEVERITY,"message":TEXT,"attribute_ids":REFS,"recommendation":nullable(TEXT)})
VERDICT=obj({"verdict":enum("pass","revise","reject"),"findings":arr(FINDING),"basis":BASIS})
SCHEMAS={stage:obj({"status":enum("ok","needs_input","error"),"reason":nullable(TEXT),
                    "issues":ISSUES,"result":nullable(result)})
         for stage,result in (("ideation",CONCEPT),("validation",VERDICT))}
# The DTO itself is a versioned schema. Local schema validation is mandatory.
VALIDATORS={k:Draft202012Validator(v) for k,v in SCHEMAS.items()}
SCHEMA_DIGEST=sha256(old.canonical(SCHEMAS).encode()).hexdigest()

def property_names(node):
    if isinstance(node,dict):
        return set(node.get("properties",{})) | set().union(*(property_names(v) for v in node.values()))
    if isinstance(node,list):
        return set().union(*(property_names(v) for v in node))
    return set()
KNOWN=property_names(SCHEMAS)|property_names({k:v.schema for k,v in old.VALIDATORS.items()})
# References in the inherited schema are external. Include their fixed property names.
KNOWN |= property_names(json.loads((old.CONTRACT/"common.schema.json").read_text(encoding="utf-8")))
KEYWORDS={"required","additionalProperties","type","enum","const","minLength","maxLength","pattern",
          "minItems","maxItems","uniqueItems","anyOf","oneOf","allOf","minimum","maximum"}

class SchemaRejected(old.Rejected):
    def __init__(self,code,details):
        super().__init__(code)
        self.details=details

def schema_diagnostics(validator,value):
    """Only schema-known property names, bounded array indices and known keywords.
    No instance values, no arbitrary property names or validator messages."""
    out=[]
    def walk(error):
        if len(out)>=8:return
        path=[str(x) if type(x) is int and 0<=x<=10000 else x if isinstance(x,str) and x in KNOWN else "*" for x in error.absolute_path]
        keyword=error.validator if isinstance(error.validator,str) and error.validator in KEYWORDS else "other"
        item={"path":"/"+"/".join(path) if path else "", "keyword":keyword}
        if keyword=="required" and isinstance(error.instance,dict):
            missing=[x for x in error.validator_value if x in KNOWN and x not in error.instance]
            if missing:item["missing_fields"]=missing[:12]
        if item not in out:out.append(item)
        for child in error.context:walk(child)
    for error in validator.iter_errors(value):
        walk(error)
        if len(out)>=8:break
    return out

def assert_schema(validator,value,code):
    issues=schema_diagnostics(validator,value)
    if issues:raise SchemaRejected(code,issues)

def assemble(stage,dto,scope,concept=None,*,concept_size_limit=old.MAX_CONCEPT_BYTES):
    assert_schema(VALIDATORS[stage],dto,"DTO_SCHEMA")
    attrs=old.index(scope["research_attributes"],"attribute_id")
    decl=old.index(scope["synthetic_declarations"],"ref_id")
    pids=[p["project_id"] for p in scope["participants"]]
    known=set(attrs)|set(decl)|set(pids)|{a["evidence_id"] for a in attrs.values()}
    if concept:known.add(concept["concept_id"])
    evidence=set()
    def evidence_for(ids):
        old.require(set(ids)<=set(attrs),"ATTRIBUTE_SCOPE")
        ids_list=sorted({attrs[x]["evidence_id"] for x in ids})
        evidence.update(ids_list)
        return ids_list
    def basis(b):
        evidence_for(b["attribute_ids"])
        old.require(set(b["goal_ids"])<={k for k,v in decl.items() if v["kind"]=="goal"} and
                    set(b["format_ids"])<={k for k,v in decl.items() if v["kind"]=="format"},"SYNTHETIC_REF_SCOPE")
        return {"fact_refs":b["attribute_ids"],"intent_refs":b["goal_ids"],"preference_refs":b["format_ids"],
                "hypotheses":b["hypotheses"],"unknowns":b["unknowns"],"interest_refs":[],"constraint_refs":[]}
    warnings=[]; errors=[]
    for n,issue in enumerate(dto["issues"],1):
        old.require(set(issue["refs"])<=known,"ISSUE_SCOPE")
        # Explicit status directs routing; never change severity or message.
        dest=errors if dto["status"]=="error" else warnings
        dest.append({"code":f"DTO_ISSUE_{n}","severity":issue["severity"],
                     "message":issue["message"],"object_refs":issue["refs"]})
    status=dto["status"];r=dto["result"];reason=dto["reason"]
    assumptions=[reason] if reason is not None else []
    result=None
    if status!="ok":
        old.require(r is None and reason is not None and bool(dto["issues"]),"DTO_NON_OK_DETAILS")
    elif stage=="ideation":
        if r is None:
            old.require(reason is not None,"EMPTY_IDEATION_REASON")
            result={"concepts":[]}
        else:
            old.require(reason is None,"DTO_AMBIGUOUS_REASON")
            b=basis(r["basis"])
            resources=[]
            for res in r["resources"]:
                k=res["attribute_id"]
                old.require(k in attrs and attrs[k]["kind"]=="resource" and k in b["fact_refs"],"RESOURCE_SCOPE")
                resources.append({"claim_id":k,"availability":attrs[k]["partner_availability"],"material":res["material"]})
            c={"concept_id":"D90-"+pids[0]+"-"+pids[1]+"-01","participant_ids":pids,
               "title":r["title"],"description":r["description"],
               "benefits":[{"project_id":pids[i],"hypothesis":r[k]} for i,k in enumerate(("benefit_a","benefit_b"))],
               "contributions":[{"project_id":pids[i],"hypothesis":r[k]} for i,k in enumerate(("contribution_a","contribution_b"))],
               "steps":r["steps"],"risks":r["risks"],"required_resources":resources,"basis":b,"status":"draft_hypothesis"}
            result={"concepts":[c]}
    else:
        old.require(concept is not None and r is not None and reason is None,"DTO_VALIDATION_DETAILS")
        b=basis(r["basis"]);findings=[]
        for n,f in enumerate(r["findings"],1):
            refs=evidence_for(f["attribute_ids"])
            findings.append({"code":f"DTO_FINDING_{n}","type":f["type"],"severity":f["severity"],"message":f["message"],
                             "claim_refs":f["attribute_ids"],"constraint_refs":[],"evidence_refs":refs,"recommendation":f["recommendation"]})
        result={"concept_id":concept["concept_id"],"verdict":r["verdict"],"findings":findings,"basis":b}
    body={"status":status,"result":result,"evidence":sorted(evidence),"assumptions":assumptions,"warnings":warnings,"errors":errors}
    assert_schema(old.VALIDATORS[stage],body,"OUTPUT_SCHEMA")
    old.verify_body(stage,body,scope,concept,concept_size_limit=concept_size_limit)
    return body

"""Separate, local hypothetical matching path. Never emits an AI-02 exchange."""
import argparse
import json
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from jsonschema import Draft202012Validator

from data_adapter import Snapshot
from matching_engine import _match_snapshot
from constraints import DICTIONARIES, CONSTRAINT_TYPES, formats_for
from fit_calculator import GOALS, SELECTABLE, SCALE
from scoring import RELATIONS
from provenance import canonical_digest, digest

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "hybrid-dev.schema.json").read_text(encoding="utf-8"))
RESULT_SCHEMA = json.loads((ROOT / "hybrid-dev-result.schema.json").read_text(encoding="utf-8"))
RULES = {r["id"]: r for r in RELATIONS}
SOURCE_PREFIX = "DS-v0.1:"
VERSION = "hybrid-dev/v0.1"

def require(ok, code):
    if not ok:
        raise ValueError(code)

def unique(rows):
    index = {r["id"]: r for r in rows}
    require(len(index) == len(rows), "DUPLICATE_RECORD_ID")
    return index

def preference(kind, code, parameter):
    if kind == "format":
        require(bool(formats_for(code)) and not parameter, "FORMAT_CODE")
    else:
        spec = DICTIONARIES["preferences"][kind]
        require(code in {x["id"] for x in spec["options"]}, "PREFERENCE_CODE")
        require(bool(parameter) == (kind == "geography" and code in spec["location_payload_for"]),
                "PREFERENCE_PARAMETER")
    return code + (":" + parameter if parameter else "")

def declaration_key(row, snapshot):
    k, c, p = row["kind"], row.get("code"), row["parameter"]
    if k == "goal":
        require(c in GOALS and not p, "GOAL_CODE")
        return ("intents", c)
    if k == "interest":
        require((c in SELECTABLE or c in {"interest_category:"+v for v in SELECTABLE.values()})
                and not p, "INTEREST_CODE")
        return ("interests", c)
    if k in ("format", "geography", "audience") and "code" in row:
        return ("preferences", k + ":" + preference(k, c, p))
    require(k in CONSTRAINT_TYPES, "CONSTRAINT_CODE")
    if k == "direct_competitors":
        require(not p, "CONSTRAINT_PARAMETER")
    elif k == "forbidden_formats":
        require(bool(p and formats_for(p)), "CONSTRAINT_PARAMETER")
    elif k == "resource_unavailable":
        require(p and ("resource", p) in snapshot.taxonomy, "CONSTRAINT_PARAMETER")
    elif k == "excluded_sectors":
        require(p and (("tag",p) in snapshot.taxonomy or p in snapshot.context["segment_codes"]),
                "CONSTRAINT_PARAMETER")
    return ("constraints", k + (":" + p if p else ""), row["hard"])

class HybridSnapshot(Snapshot):
    """Base is fully validated before attaching scenario-only in-memory indexes."""
    def __init__(self, base, overlay):
        Draft202012Validator(SCHEMA).validate(overlay)
        super().__init__(base)
        require(self.version["dataset_mode"] == "real" and self.mode == "exploration", "REAL_BASE_REQUIRED")
        require(self.version["algorithm_version"] == "0.1.0", "ALGORITHM_VERSION")
        require(canonical_digest(base) == overlay["base_sha256"], "BASE_SHA")
        source = overlay["source"]
        require(canonical_digest(source) == overlay["source_sha256"], "SOURCE_SHA")
        require(all(not self.context[k] for k in ("intents","interests","preferences","constraints",
                                                  "behavior_events","behavior_inferences")), "BASE_NOT_OBJECTIVE")
        cases = unique(source["scenarios"])
        records = source["declarations"] + source["constraints"] + source["observations"]
        unique(records)
        for r in records:
            require(r["scenario"] in cases and r["source_ref"] == SOURCE_PREFIX + r["scenario"],
                    "SOURCE_SCENARIO")
            c = cases[r["scenario"]]
            require(c["a"] != c["b"], "SELF_PAIR")
            if "project" in r:
                require(r["project"] in (c["a"], c["b"]), "DECLARATION_SCOPE")
            else:
                require((r["a"],r["b"]) == (c["a"],c["b"]), "OBSERVATION_SCOPE")
        real_ids, analogue_ids, candidates = set(), set(), []
        case_map = {}
        for pair in overlay["pairs"]:
            require(pair["real"] in cases and pair["analogue"] in cases, "SCENARIO_ID")
            real, analog = cases[pair["real"]], cases[pair["analogue"]]
            require(real["mode"]=="hybrid" and analog["mode"]=="synthetic", "SCENARIO_MODE")
            require(real["a"]==self.requester and real["b"] in self.candidates and real["b"]!=self.requester,
                    "REAL_PAIR_SCOPE")
            require(analog["a"] not in self.profiles and analog["b"] not in self.profiles, "ANALOGUE_ID")
            require(real["id"] not in real_ids and analog["id"] not in analogue_ids
                    and real["b"] not in candidates, "DUPLICATE_PAIR")
            real_ids.add(real["id"]); analogue_ids.add(analog["id"]); candidates.append(real["b"])
            case_map[analog["id"]] = (real, analog)
        self.candidates = tuple(sorted(candidates))
        self.mode = "intent_based"
        self.scenario_declarations = {}
        self.scenario_observations = {}
        self._observations = defaultdict(list)
        # Same requester settings for a single ranked batch; dedup repeated source rows
        # only if their complete declared settings match across the selected scenarios.
        groups = defaultdict(list)
        per_case = defaultdict(set)
        for row in source["declarations"] + source["constraints"]:
            if row["scenario"] not in real_ids:
                continue
            key = declaration_key(row, self)
            if row["state"] != "declared":
                continue
            p = row["project"]
            require(key not in per_case[(row["scenario"],p)], "DUPLICATE_DECLARATION")
            per_case[(row["scenario"],p)].add(key)
            groups[(p,key)].append(row)
        request_sets = [per_case[(s,self.requester)] for s in sorted(real_ids)]
        require(all(x==request_sets[0] for x in request_sets), "INCONSISTENT_REQUESTER_SETTINGS")
        for (pid,key), rows in sorted(groups.items()):
            name, desc, *extra = key
            sid = "hyp-decl:" + min(r["id"] for r in rows)
            require(sid not in self.claims, "REFERENCE_COLLISION")
            item = {name[:-1]+"_id":sid,"project_id":pid,"origin":"synthetic","source_ref":rows[0]["source_ref"]}
            if name=="intents":
                item.update(goal=desc,state="declared")
            else:
                item["description"]=desc
                if name=="constraints": item["hard"]=extra[0]
            self.declarations[name][pid].append(item)
            self.scenario_declarations[sid]={"project_id":pid,"kind":name,"value":desc,
                "source_rows":[r["id"] for r in rows],"source_refs":[r["source_ref"] for r in rows],
                "origin":"synthetic",**({"hard":extra[0]} if extra else {})}
        # What-if rows originate in synthetic analogues. No source claims are synthesized.
        for row in source["observations"]:
            if row["scenario"] not in analogue_ids or row["value"]=="unknown":
                continue
            real, analog = case_map[row["scenario"]]
            mapped = {analog["a"]:real["a"],analog["b"]:real["b"]}
            a,b = real["a"],real["b"]
            pred,subject,value = row["predicate"],row["subject"] or "",row["value"]
            owner = None
            if pred=="condition":
                parts=subject.split(":")
                require(len(parts)==3 and parts[0] in RULES, "CONDITION_CODE")
                rid,fmt,idx=parts; rule=RULES[rid]
                require(fmt in rule["format_ids"] and idx.isdigit() and int(idx)<len(rule["conditions"]),
                        "CONDITION_CODE")
                sk=(rule["source"]["kind"],rule["source"]["code"])
                tk=(rule["target"]["kind"],rule["target"]["code"])
                owners=[l for l,r in ((a,b),(b,a)) if self.attributes[l].get(sk) and self.attributes[r].get(tk)]
                require(len(owners)==1,"CONDITION_ENDPOINTS")
                owner=owners[0]; allowed=("met","not_met")
            elif pred=="resource_availability":
                owners=[p for p in (a,b) if self.attributes[p].get(("resource",subject))]
                require(len(owners)==1,"RESOURCE_ENDPOINT")
                owner=owners[0]; allowed=("confirmed","unavailable")
            elif pred in ("direct_competitor","market_overlap","audience_overlap"):
                require(not subject,"OBSERVATION_SUBJECT")
                value={"true":True,"false":False}.get(value,value) if isinstance(value,str) else value
                allowed=(True,False)
            elif pred in ("organization","geography","audience","aesthetic"):
                require(not subject,"OBSERVATION_SUBJECT"); allowed=tuple(SCALE)
            elif pred in ("format_preference","geography_preference","audience_preference"):
                who,sep,subject=subject.partition("|")
                require(sep and who in mapped,"PREFERENCE_OWNER")
                owner=mapped[who]; kind=pred.removesuffix("_preference")
                require(any(x["description"]==kind+":"+subject for x in self.declarations["preferences"][owner]),
                        "PREFERENCE_DECLARATION")
                allowed=tuple(SCALE)
            else:
                raise ValueError("OBSERVATION_PREDICATE")
            require(any(type(value) is type(v) and value==v for v in allowed),"OBSERVATION_VALUE")
            sid="hyp-obs:"+row["id"]
            require(sid not in self.claims,"REFERENCE_COLLISION")
            if overlay["variant"]=="what_if":
                key=(tuple(sorted((a,b))),pred,subject,owner)
                self._observations[key].append((value,sid))
                self.scenario_observations[sid]={"participants":sorted((a,b)),"predicate":pred,
                    "subject":subject,"owner":owner,"value":value,"origin":"synthetic",
                    "source_row":row["id"],"source_ref":row["source_ref"],"analogue":analog["id"],
                    "real_scenario":real["id"]}
        self.unknown_source_rows=[r["id"] for r in records if r["scenario"] in real_ids
                                  and (r.get("state")=="unknown" or r.get("value")=="unknown")]

    @staticmethod
    def _merge(actual, refs, synthetic):
        if not synthetic: return actual,refs
        distinct={v for v,_ in synthetic}
        hyp=sorted({r for _,r in synthetic})
        if refs:  # actual conflict or contradicted actual: never override with a what-if
            return (actual,refs) if actual is not None and distinct=={actual} else (None,sorted(set(refs+hyp)))
        return (next(iter(distinct)) if len(distinct)==1 else None,hyp)

    def observation(self, participants, predicate, subject, allowed, owner=None):
        actual,refs=super().observation(participants,predicate,subject,allowed,owner)
        key=(tuple(sorted(participants)),predicate,subject,owner)
        synthetic=[(v,r) for v,r in self._observations[key] if any(type(v) is type(x) and v==x for x in allowed)]
        return self._merge(actual,refs,synthetic)

    def resource_availability(self, participants, claims):
        actual,refs=super().resource_availability(participants,claims)
        key=(tuple(sorted(participants)),"resource_availability",claims[0]["code"],claims[0]["project_id"])
        if len({c["partner_availability"] for c in claims})>1:
            return "unknown",refs  # contradictory source claims may not be overridden
        synthetic=[("met" if v=="confirmed" else "not_met",r) for v,r in self._observations[key]]
        state,support=self._merge(actual if actual!="unknown" else None,refs,synthetic)
        return state or "unknown",support

    def evidence_for(self,refs):
        # Only strictly validated real claims may enter the real-evidence resolver.
        require(all(r in self.claims or r in self.scenario_observations for r in refs),"UNRESOLVED_BASIS")
        return super().evidence_for([r for r in refs if r in self.claims])

def _label(value,snapshot):
    """Recursively split internal calculation provenance into real vs hypothetical refs."""
    if isinstance(value,(tuple,list)):return [_label(x,snapshot) for x in value]
    if not isinstance(value,dict):return value
    out={}
    for key,val in value.items():
        if key=="fact_refs":
            require(all(r in snapshot.claims or r in snapshot.scenario_observations for r in val),"UNRESOLVED_BASIS")
            out["fact_refs"]=[r for r in val if r in snapshot.claims]
            out["scenario_observation_refs"]=[r for r in val if r in snapshot.scenario_observations]
        elif key=="declaration_refs":
            require(all(r in snapshot.scenario_declarations for r in val),"UNRESOLVED_DECLARATION")
            out["scenario_declaration_refs"]=val
        elif key=="coverage":
            out["scenario_coverage"]=val
        else:
            out[key]=_label(val,snapshot)
    return out

def run(base,overlay):
    snapshot=HybridSnapshot(base,overlay)
    raw=_match_snapshot(snapshot)
    result=_label(raw,snapshot)
    result.update(schema_version=VERSION,purpose="dev",dataset_mode="hybrid",variant=overlay["variant"],
        run_id=overlay["run_id"],base_run_id=base["run_id"],status="experimental_only",
        calculation_status=raw["status"],source_uri=overlay["source"]["uri"],
        scenario_declarations=snapshot.scenario_declarations,scenario_observations=snapshot.scenario_observations,
        unknown_source_rows=snapshot.unknown_source_rows,
        limitations=["Scores conditional on synthetic declarations/observations; not real brand preferences.",
                     "scenario_coverage is coverage of scoring inputs, not verified-fact coverage.",
                     "Not an AI-02 exchange or eligible for production, match, invitations or outcome."])
    result["provenance"].update(overlay_sha256=canonical_digest(overlay),
        source_sha256=overlay["source_sha256"],dev_adapter_sha256=digest(Path(__file__).read_bytes()),
        dev_schema_sha256=digest((ROOT/"hybrid-dev.schema.json").read_bytes()))
    result["provenance"]["dev_result_schema_sha256"]=digest((ROOT/"hybrid-dev-result.schema.json").read_bytes())
    validate_result(result,snapshot)
    return result

def validate_result(result,snapshot):
    """Schema + result-scope and reference integrity; not factual authentication."""
    Draft202012Validator(RESULT_SCHEMA).validate(result)
    diagnostics=result["diagnostics"]
    ids=[r["project_id"] for r in diagnostics]
    require(len(ids)==len(set(ids)) and set(ids)<=set(snapshot.candidates),"RESULT_SCOPE")
    require(set(ids)==set(snapshot.candidates) or result["calculation_status"]=="needs_input","RESULT_SCOPE")
    eligible={r["project_id"]:r for r in diagnostics if r["state"]=="potential" and r.get("rank_score") is not None}
    ranked=result["ranked"]
    require(len(ranked)==len(eligible),"RESULT_RANK")
    order=sorted(eligible,key=lambda pid:(-eligible[pid]["rank_score"],pid))
    require([r["project_id"] for r in ranked]==order,"RESULT_RANK")
    for i,row in enumerate(ranked,1):
        require(row["rank"]==i and {k:v for k,v in row.items() if k!="rank"}==eligible[row["project_id"]],"RESULT_RANK")
    require(result["scenario_declarations"]==snapshot.scenario_declarations and
            result["scenario_observations"]==snapshot.scenario_observations,"RESULT_PROVENANCE")
    def walk(x):
        if isinstance(x,list):
            for item in x: walk(item)
        elif isinstance(x,dict):
            require("coverage" not in x,"UNLABELLED_COVERAGE")
            for key,val in x.items():
                if key=="fact_refs":
                    require(all(r in snapshot.claims and snapshot.usable(snapshot.claims[r]) for r in val),"RESULT_FACT_REF")
                elif key=="scenario_observation_refs":
                    require(all(r in snapshot.scenario_observations for r in val),"RESULT_OBSERVATION_REF")
                elif key=="scenario_declaration_refs":
                    require(all(r in snapshot.scenario_declarations for r in val),"RESULT_DECLARATION_REF")
                elif key=="evidence_refs":
                    require(all(r in snapshot.evidence for r in val),"RESULT_EVIDENCE_REF")
                else: walk(val)
    walk(diagnostics);walk(ranked)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path);parser.add_argument("overlay",type=Path);parser.add_argument("output",type=Path)
    args=parser.parse_args()
    result=run(json.loads(args.base.read_text(encoding="utf-8")),json.loads(args.overlay.read_text(encoding="utf-8")))
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False);f.write("\n")
if __name__=="__main__": main()

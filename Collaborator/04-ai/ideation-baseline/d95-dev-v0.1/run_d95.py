"""D95 authorized one-shot TOP-3 dev review; local tariff/risk confirmation required."""
import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
D93 = ROOT.parent / "d93-dev-v0.1"
sys.path.insert(0, str(D93))
import semantic_dto as d
from prepare_top_k import guards as g, TOP3
import live_review_v02 as provider
import offline_review as mock

MODEL = g.MODEL
LABEL = "D95_HYBRID_DEV_ONLY_NOT_AI02"
MAX_ATTEMPTS = 6
MAX_OUTPUT_TOKENS = 6000
MAX_WIRE_BYTES = 40000
PRIOR = Decimal("7.7411")  # D88-D94 usage estimates, not invoiced billing.
BUDGET = Decimal("50")  # AGREED combined estimate target, not a provider hard cap.
LEDGER = Path.home() / ".collaborator" / "d95-top3-review-v01"
LIVE_APPROVED = True  # Explicit owner approval in the D95 project chat.
AUTHORIZATION = {'decision': 'D95', 'status': 'AGREED', 'date': '2027-01-02', 'source': 'owner approval in project chat', 'model': 'qwen4-35b-a3b', 'partner_ids': ['COL-0442', 'COL-0472', 'COL-0787'], 'max_attempts': 6, 'combined_estimate_target_rub': '50', 'public_research_transfer_authorized': True, 'estimate_risk_accepted': True, 'account_rub_tariff_confirmation_required': True, 'provider_hard_cap': False, 'no_retry': True, 'lease': 'd95-top3-review-v01', 'approved_preflight_sha256': '845396cf8eccff9f8ec7efbda7fced1d7ee689ee2b0d0137b3c6ae9bf6e4bd98'}
EXPECTED_SCHEMA = "2487f78b2a2ccf3c0e825a7b0eb75f7f0e9549ff006e8609a7356c6631456505"
PROMPT_DIGESTS = {
    "ideation":"2b9fe4dde5ce5a6debfa6ab8357a8895ee882254387bf331dfb4fd8085fb7338",
    "validation":"39c83ba7a3433c44157ae1d8d608170ed6e096d2a2b237405c115f2f19d5d541",
}
CONTEXT_DIGESTS = {
    "COL-0442":"9a6e53e220760c42af043531dea92808f9b983665000660ee17e7761262bbeba",
    "COL-0472":"bb1d50eaa3472c5bdd87ba6f3208270ebf24f34ddcbd3fbbf7d7bdbe7300463e",
    "COL-0787":"fecad67bd2f737bf6c5b68eddf3a7bc7c6094510bd55b24023d3720c44fa81b1",
}

def prompts():
    return {s: (ROOT / (s + "-v0.1.md")).read_text(encoding="utf-8") for s in PROMPT_DIGESTS}

def wire_payload(stage, ctx, ps, folder, idea=None):
    if stage == "ideation":
        g.require(idea is None, "IDEATION_PRIOR")
        view = ctx.view
    else:
        g.require(stage == "validation" and idea is not None, "STAGE")
        view = d.validation_view(ctx, idea, concept_size_limit=g.MAX_OUTPUT_BYTES)
    # Preserve the real-generation block while allowing a separately authorized
    # research-only generation. Same projection for both stages.
    g.require(view.pop("generation_allowed") is False, "REAL_GENERATION_BLOCK")
    view.update(dataset=LABEL, execution_mode="hybrid_dev_review", real_generation_allowed=False)
    return {**g.request_payload(MODEL, folder, ps[stage], g.canonical(view)),
            "max_output_tokens": MAX_OUTPUT_TOKENS}

class PairWireRejected(g.Rejected):
    """Actual Validation wire too large, before any reservation/transport."""

PAIR_FORMAT_CODES = frozenset({"DTO_SCHEMA", "OUTPUT_SCHEMA", "DTO_SIZE", "OUTPUT_SIZE",
                               "OUTPUT_KEYS_OR_SIZE", "OUTPUT_MALFORMED_JSON", "OUTPUT_NOT_OBJECT"})

def pair_format_error(rec):
    return (rec["cost_rub"] is not None and rec["provider_status"] == "completed"
            and rec["error_category"] in {"output_parse", "schema_or_guard"}
            and rec["error"] in PAIR_FORMAT_CODES and not rec.get("critical_signal"))

def critical_signal(dto):
    """A recognizable critical marker is never treated as a local format failure."""
    if not isinstance(dto, dict):
        return False
    result = dto.get("result")
    findings = result.get("findings", []) if isinstance(result, dict) else []
    for values in (dto.get("issues", []), findings):
        if isinstance(values, list) and any(isinstance(v, dict) and (v.get("severity") == "critical" or
                v.get("type") in ("constraint_violation", "fabricated_consent")) for v in values):
            return True
    return False

def projected(wire):
    g.require(g.jsonbytes(wire) <= MAX_WIRE_BYTES, "WIRE_SIZE")
    return MODEL.cost(g.estimate(wire), MAX_OUTPUT_TOKENS)

def prepare():
    selection, contexts = d.load_contexts()
    ps = prompts()
    g.require(tuple(c.partner for c in contexts) == TOP3 and
              {c.partner:c.digest for c in contexts} == CONTEXT_DIGESTS, "CONTEXT_HASH")
    g.require({s:g.digest(v) for s,v in ps.items()} == PROMPT_DIGESTS, "PROMPT_HASH")
    g.require(d.SCHEMA_DIGEST == EXPECTED_SCHEMA and
              g.read_json(D93/"semantic-dto-v0.1.json") == d.SCHEMAS, "DTO_SCHEMA_HASH")
    g.require(MODEL.model_id == "qwen4-35b-a3b" and MODEL.input_rate == Decimal("0.10")
              and MODEL.output_rate == Decimal("0.30"), "MODEL_CONFIG")
    g.require(selection["actual_generation_allowed"] is False and
              all(not row["generation_allowed"] for row in selection["selected"]), "REAL_SCOPE")
    worst = MODEL.cost(MAX_WIRE_BYTES+1024,MAX_OUTPUT_TOKENS)*MAX_ATTEMPTS
    g.require(PRIOR+worst <= BUDGET, "PLAN_BUDGET")
    pairs = []
    for ctx in contexts:
        # Frozen scoped request. Validation size depends on actual model concept;
        # replay only illustrates typical wire size. Per-call hard local byte cap
        # and conservative total reservation apply irrespective of that estimate.
        i = wire_payload("ideation",ctx,ps,"X"*128)
        mi = d.assemble_ideation(g.canonical(mock.mock_idea(ctx)),ctx,concept_size_limit=g.MAX_OUTPUT_BYTES)
        v = wire_payload("validation",ctx,ps,"X"*128,mi)
        pairs.append({"project_id":ctx.partner,"context_sha256":ctx.digest,
                      "ideation_wire_bytes":g.jsonbytes(i),
                      "mock_validation_wire_bytes":g.jsonbytes(v),
                      "ideation_reserve_rub":str(projected(i)),
                      "mock_validation_reserve_rub":str(projected(v)),
                      "validation_wire_hard_local_cap_bytes":MAX_WIRE_BYTES})
    pre = {"status":"PREFLIGHT_OK_NOT_AUTHORIZED","dataset":LABEL,"model":MODEL.model_id,
           "model_version":"alias-unpinned","max_attempts":MAX_ATTEMPTS,
           "max_output_tokens":MAX_OUTPUT_TOKENS,"max_wire_bytes":MAX_WIRE_BYTES,
           "max_assembled_body_bytes":g.MAX_OUTPUT_BYTES,"concept_limit_policy":"enclosing body cap; actual Validation wire cap",
           "pair_format_codes":sorted(PAIR_FORMAT_CODES),
           "input_token_estimation":"wire_bytes + 1024; heuristic, not provider-verified cap",
           "budget_target_rub":str(BUDGET),"prior_d88_d94_usage_estimate_rub":str(PRIOR),
           "sum_local_worst_estimate_rub":str(worst),"combined_local_worst_estimate_rub":str(PRIOR+worst),
           "tariff_assumption_rub_per_1000":{"input":str(MODEL.input_rate),"output":str(MODEL.output_rate)},
           "account_tariff_verified":False,"provider_hard_cap":False,"actual_billing_rub":None,
           "external_calls":0,"structured_outputs":"not_enabled_alias_support_unverified",
           "dto_schema_sha256":d.SCHEMA_DIGEST,"prompt_sha256":PROMPT_DIGESTS,
           "pairs":pairs,"real_generation_allowed":False}
    return pre, contexts, ps

def verify_live_authorization(pre):
    g.require(LIVE_APPROVED, "D95_LIVE_NOT_AUTHORIZED")
    material = g.read_json(ROOT/"authorization-d95.json")
    g.require(material == AUTHORIZATION
              and g.digest(g.canonical(pre)) == material["approved_preflight_sha256"]
              and material["lease"] == LEDGER.name, "AUTHORIZATION_MISMATCH")
    return material

def quarantine_path(output, n):
    return output.with_name(output.stem + f"-{n:02d}-unvalidated-draft.json")

def _secret_values():
    return tuple(v for v in (os.environ.get("YANDEX_API_KEY",""),os.environ.get("YANDEX_FOLDER_ID","")) if v)

def _contains_secret(obj, folder):
    # Check decoded semantic content, not raw JSON escapes or transport metadata.
    secrets = set(_secret_values()) | {folder}
    def walk(value):
        if isinstance(value, str):
            return any(v and v in value for v in secrets)
        if isinstance(value, dict):
            return any(walk(k) or walk(v) for k,v in value.items())
        if isinstance(value, list):
            return any(walk(v) for v in value)
        return False
    return walk(obj)

def _quarantine(dto, rec, output, folder, mock_transport):
    # Only schema-valid guard-rejected ideation title/description, never accepted.
    if dto is None or not d.VALIDATORS["ideation"].is_valid(dto) or dto["status"] != "ok" or dto["result"] is None:
        return
    try:
        r = dto["result"]
        text = {"title":r["title"],"description":r["description"]}
        if _contains_secret(dto, folder) or len(text["title"].encode("utf-8")) > 512 or len(text["description"].encode("utf-8")) > 4000:
            return
        g.write_new(quarantine_path(output,rec["attempt"]),
                    {"dataset":LABEL,"decision":"D95","status":"UNVALIDATED_REJECTED_DRAFT",
                     "execution_mode":"mock_transport" if mock_transport else "hybrid_dev_live",
                     "run_id":rec["run_id"],"project_id":rec["project_id"],
                     "reason_code":rec["error"],"business_text":text,
                     "not_validated":True,"not_for_matching_or_publication":True})
        rec["quarantine_status"]="SAVED_LOCAL_UNVALIDATED_DRAFT"
    except (OSError, ValueError, UnicodeError):
        rec["quarantine_status"]="QUARANTINE_IO_OR_FORMAT_ERROR"

def _attempt(stage,ctx,idea,ps,folder,ledger,output,report,send,mock_transport):
    wire = wire_payload(stage,ctx,ps,folder,idea)
    if stage == "validation" and g.jsonbytes(wire) > MAX_WIRE_BYTES:
        raise PairWireRejected("WIRE_SIZE")
    reserve = projected(wire)
    observed = Decimal(report["observed_usage_estimate_rub"])
    n = len(report["attempts"])+1
    g.require(n<=MAX_ATTEMPTS and PRIOR+observed+reserve<=BUDGET,"BUDGET_OR_ATTEMPT_LIMIT")
    rec = {"attempt":n,"run_id":str(uuid4()),"project_id":ctx.partner,"component":stage,
           "context_sha256":ctx.digest,"input_sha256":g.digest(wire["input"]),
           "prompt_sha256":g.digest(ps[stage]),"dto_schema_sha256":d.SCHEMA_DIGEST,
           "status":"RESERVED","wire_bytes":g.jsonbytes(wire),"assembled_body_bytes":None,"concept_bytes":None,"estimated_input_tokens":g.estimate(wire),
           "reserved_estimate_rub":str(reserve),"input_tokens":None,"output_tokens":None,
           "cost_rub":None,"cost_basis":"mock usage estimate" if mock_transport else "uncached usage estimate, not billing",
           "provider_status":None,"incomplete_reason":None,"reasoning_tokens":None,
           "error_category":None,"schema_diagnostics":[],"quarantine_status":None,
           "output":None,"error":None}
    g.write_new(ledger/f"{n:02d}-reserved.json",{k:v for k,v in rec.items() if k!="output"})
    report["attempts"].append(rec)
    g.atomic_report(output,report)
    start=monotonic()
    category="transport"
    dto=None
    guarded=None
    try:
        raw=send(wire)
        category="provider_parse"
        obj=provider.decode(raw,"PROVIDER")
        diag=provider.diagnostic(obj)
        rec.update(diag)
        category="usage"
        usage=obj.get("usage")
        g.require(isinstance(usage,dict),"UNKNOWN_USAGE")
        i,o=usage.get("input_tokens"),usage.get("output_tokens")
        g.require(type(i) is int and i>=0 and type(o) is int and o>=0,"UNKNOWN_USAGE")
        cost=MODEL.cost(i,o)
        rec.update(input_tokens=i,output_tokens=o,cost_rub=str(cost))
        report["observed_usage_estimate_rub"]=str(observed+cost)
        report["combined_usage_estimate_rub"]=str(PRIOR+observed+cost)
        g.require(i<=g.estimate(wire) and o<=MAX_OUTPUT_TOKENS and cost<=reserve
                  and PRIOR+observed+cost<=BUDGET,"USAGE_OVER_ESTIMATE")
        category="output_parse"
        dto=provider.output_body(obj,diag)
        g.require(not _contains_secret(dto,folder),"SECRET_IN_OUTPUT")
        category="schema_or_guard"
        rec["critical_signal"]=critical_signal(dto)
        if stage=="ideation":
            guarded=d.assemble_ideation(g.canonical(dto),ctx,concept_size_limit=g.MAX_OUTPUT_BYTES)
            body=guarded.body
        else:
            body=d.assemble_validation(g.canonical(dto),ctx,idea,concept_size_limit=g.MAX_OUTPUT_BYTES)
        rec["assembled_body_bytes"]=g.jsonbytes(body)
        if stage=="ideation" and body["status"]=="ok" and body["result"]["concepts"]:
            rec["concept_bytes"]=g.jsonbytes(body["result"]["concepts"][0])
        rec["output"]=body
        rec["status"]="OK" if body["status"]=="ok" else body["status"].upper()
        category="model_result"
        g.require(not g.critical(stage,body),"CRITICAL_FINDING")
        g.require(body["status"]=="ok","MODEL_NON_OK")
    except subprocess.TimeoutExpired:
        rec.update(error="TIMEOUT",status="STOPPED",error_category="transport")
    except d.legacy.SchemaRejected as exc:
        rec.update(error=str(exc),status="STOPPED",error_category=category,schema_diagnostics=exc.details)
    except g.Rejected as exc:
        rec.update(error=str(exc),status="STOPPED",error_category=category)
    except (Exception,KeyboardInterrupt) as exc:
        rec.update(error="INTERRUPTED" if isinstance(exc,KeyboardInterrupt) else "UNEXPECTED_ERROR",
                   status="STOPPED",error_category=category)
    finally:
        if rec["error"] and stage=="ideation" and category=="schema_or_guard":
            _quarantine(dto,rec,output,folder,mock_transport)
        rec["latency_ms"]=round((monotonic()-start)*1000,3)
        if pair_format_error(rec):
            rec["status"]="PAIR_TECHNICAL_REJECTED"
        if rec["cost_rub"] is None:
            report["usage_estimate_complete"]=False
        g.write_new(ledger/f"{n:02d}-result.json",{k:v for k,v in rec.items() if k!="output"})
        g.atomic_report(output,report)
    return rec,guarded

def _run(folder,ledger,output,send,*,mock_transport,confirm_rub_tariff=False,accept_estimate_risk=False):
    # CLI plus inner gate: no real call or real lease before the explicit
    # approval change. Tests use only temporary leases and mock transport.
    g.require(mock_transport or LIVE_APPROVED,"D95_LIVE_NOT_AUTHORIZED")
    pre,contexts,ps=prepare()
    g.require(pre==g.read_json(ROOT/"preflight-d95.json"),"FROZEN_PREFLIGHT_MISMATCH")
    authorization = None
    if not mock_transport:
        authorization = verify_live_authorization(pre)
        g.require(confirm_rub_tariff is True and accept_estimate_risk is True, "CONFIRM_REQUIRED")
        g.require(ledger.resolve() == LEDGER.resolve(), "LEDGER_SCOPE")
    g.require(not output.exists() and not output.with_name(output.name+".tmp").exists()
              and not any(quarantine_path(output,n).exists() for n in range(1,MAX_ATTEMPTS+1)),"OUTPUT_EXISTS")
    g.require(not output.resolve().is_relative_to(ROOT.parents[3]),"OUTPUT_IN_REPOSITORY")
    # Validate folder shape locally before creating lease. No credentials stored.
    g.request_payload(MODEL,folder,"preflight","{}")
    ledger.parent.mkdir(parents=True,exist_ok=True)
    ledger.mkdir(exist_ok=False)
    report={"dataset":LABEL,"decision":"D95","execution_mode":"mock_transport" if mock_transport else "hybrid_dev_live",
            "status":"RUNNING","model":MODEL.model_id,"model_version":"alias-unpinned",
            "tariff_ref":g.TARIFF_REF,"preflight":pre,"owner_authorization":authorization,
            "local_tariff_and_risk_confirmed":not mock_transport,"run_id":str(uuid4()),
            "observed_usage_estimate_rub":"0","prior_d88_d94_usage_estimate_rub":str(PRIOR),
            "combined_usage_estimate_rub":str(PRIOR),"usage_estimate_complete":True,
            "actual_billing_rub":None,"attempts":[],"pairs":[],"stop_reason":None}
    g.write_new(ledger/"run-reserved.json",{"decision":"D95","execution_mode":report["execution_mode"],
                "run_id":report["run_id"],"preflight":pre,"owner_authorization":authorization,
                "local_tariff_and_risk_confirmed":report["local_tariff_and_risk_confirmed"]})
    g.write_new(output,report)
    try:
        for ctx in contexts:
            pair={"project_id":ctx.partner,"rank_score":ctx.view["matching_hypothesis"]["rank_score"],
                  "context_sha256":ctx.digest,"ideation_attempt":None,"validation_attempt":None,
                  "status":"PENDING","verified_proposal":False}
            report["pairs"].append(pair)
            try:
                rec,idea=_attempt("ideation",ctx,None,ps,folder,ledger,output,report,send,mock_transport)
                pair["ideation_attempt"]=rec["attempt"]
                if pair_format_error(rec):
                    pair.update(status="PAIR_TECHNICAL_REJECTED",reason_code=rec["error"])
                    continue
                g.require(rec["error"] is None,rec["error"])
                if not idea.body["result"]["concepts"]:
                    pair["status"]="NO_IDEA"
                    continue
                pair["validation_wire_bytes"]=g.jsonbytes(wire_payload("validation",ctx,ps,folder,idea))
                rec,_=_attempt("validation",ctx,idea,ps,folder,ledger,output,report,send,mock_transport)
                pair["validation_attempt"]=rec["attempt"]
                if pair_format_error(rec):
                    pair.update(status="PAIR_TECHNICAL_REJECTED",reason_code=rec["error"])
                    continue
                g.require(rec["error"] is None,rec["error"])
                pair["status"]="VALIDATED_DEV"
                pair["verdict"]=rec["output"]["result"]["verdict"]
                # Even a pass is dev review, not verified readiness or acceptance.
            except PairWireRejected:
                pair.update(status="PAIR_TECHNICAL_REJECTED",reason_code="WIRE_SIZE")
                continue
            except (Exception,KeyboardInterrupt):
                pair["status"]="STOPPED"
                raise
            finally:
                g.atomic_report(output,report)
        report["status"]="COMPLETED_MOCK_REVIEW" if mock_transport else "COMPLETED_DEV_REVIEW"
        if any(p["status"]=="PAIR_TECHNICAL_REJECTED" for p in report["pairs"]):
            report["status"]="COMPLETED_WITH_PAIR_REJECTIONS"
    except g.Rejected as exc:
        report.update(status="STOPPED",stop_reason=str(exc))
    except KeyboardInterrupt:
        report.update(status="STOPPED",stop_reason="INTERRUPTED")
    except Exception:
        report.update(status="STOPPED",stop_reason="LOCAL_IO_OR_RUNTIME_ERROR")
    finally:
        report["not_attempted"]=[c.partner for c in contexts if c.partner not in {x["project_id"] for x in report["pairs"]}]
        report["external_attempts_reserved"]=0 if mock_transport else len(report["attempts"])
        report["mock_attempts_reserved"]=len(report["attempts"]) if mock_transport else 0
        g.atomic_report(output,report)
        g.write_new(ledger/"run-result.json",{k:report[k] for k in ("run_id","status","stop_reason","observed_usage_estimate_rub","combined_usage_estimate_rub","usage_estimate_complete","external_attempts_reserved","mock_attempts_reserved")})
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight",action="store_true")
    mode.add_argument("--live",action="store_true")
    p.add_argument("--confirm-rub-tariff",action="store_true")
    p.add_argument("--accept-estimate-risk",action="store_true")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    try:
        if a.preflight:
            pre,_,_=prepare()
            g.require(pre==g.read_json(ROOT/"preflight-d95.json"),"FROZEN_PREFLIGHT_MISMATCH")
            approval=verify_live_authorization(pre) if LIVE_APPROVED else None
            print(json.dumps({**pre,"status":"PREFLIGHT_OK" if LIVE_APPROVED else pre["status"],"live_authorized":LIVE_APPROVED,
                              "local_tariff_confirmation_required":True,"owner_authorization":approval},
                             ensure_ascii=False,indent=2))
            return 0
        g.require(LIVE_APPROVED,"D95_LIVE_NOT_AUTHORIZED")
        g.require(a.confirm_rub_tariff and a.accept_estimate_risk,"CONFIRM_REQUIRED")
        g.require(a.output is not None,"OUTPUT_REQUIRED")
        folder=os.environ.get("YANDEX_FOLDER_ID","")
        key=os.environ.get("YANDEX_API_KEY","")
        g.require(bool(key.strip()) and bool(folder.strip()),"CREDENTIALS_MISSING")
        report=_run(folder,LEDGER,a.output,g.transport,mock_transport=False,
                    confirm_rub_tariff=a.confirm_rub_tariff,accept_estimate_risk=a.accept_estimate_risk)
        print(json.dumps({k:report[k] for k in ("status","stop_reason","observed_usage_estimate_rub","combined_usage_estimate_rub","usage_estimate_complete","external_attempts_reserved")}))
        return 0 if report["status"] in ("COMPLETED_DEV_REVIEW","COMPLETED_WITH_PAIR_REJECTIONS") else 2
    except g.Rejected as exc:
        print("BLOCKED:",str(exc))
    except FileExistsError:
        print("BLOCKED: RUN_OR_OUTPUT_ALREADY_RESERVED")
    except (OSError,ValueError,TypeError,KeyError):
        print("BLOCKED: PREFLIGHT_OR_IO_ERROR")
    return 2

if __name__=="__main__":
    raise SystemExit(main())

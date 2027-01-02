"""D93 offline-only orchestration; intentionally has no live option or ledger."""
import argparse
from pathlib import Path
from uuid import uuid4
from time import monotonic
import json

import semantic_dto as d
from prepare_top_k import guards, LABEL, ROOT
from llm_adapter import ReplayTransport, AdapterError

PROMPTS = {s: ROOT / (s + "-v0.1.md") for s in ("ideation", "validation")}

def mock_idea(ctx):
    """Deliberately artificial response to exercise the adapter, NOT a recommendation."""
    attrs = ctx.aliases
    a = next(k for k, v in attrs.items() if v["side"] == "A" and k.startswith("A"))
    b = next(k for k, v in attrs.items() if v["side"] == "B" and k.startswith("B"))
    resources = [k for k, v in attrs.items() if v["kind"] == "resource"]
    return {"status": "ok", "reason": None, "issues": [{"severity":"warning","message":"MOCK: general warning without source ref"}],
            "result": {"title": "MOCK fixture — not a business proposal", "description": "MOCK scenario",
                "benefit_a": "MOCK benefit A", "benefit_b": "MOCK benefit B",
                "contribution_a": "MOCK contribution A", "contribution_b": "MOCK contribution B",
                "steps": ["MOCK step"], "risks": ["MOCK risk"],
                "resources": [{"ref": resources[0], "material": True}] if resources else [],
                "basis": {"attributes": [a, b], "goals": [], "formats": [],
                          "hypotheses": ["MOCK hypothesis"], "unknowns": [{"message": "MOCK availability not known", "material": True}]}}}

def mock_verdict(verdict="revise"):
    return {"status": "ok", "reason": None, "issues": [],
            "result": {"verdict": verdict, "findings": [
                {"type":"unknown_availability","severity":"warning","message":"MOCK: availability unknown",
                 "refs":[],"recommendation":"MOCK: clarify"}],
                "basis": {"attributes": [], "goals": [], "formats": [], "hypotheses": [],
                          "unknowns": [{"message":"MOCK: confirm material condition", "material": True}]}}}

def fixture_replies(contexts):
    return [x for ctx in contexts for x in (mock_idea(ctx), mock_verdict())]

def run_offline(replies=None):
    selection, contexts = d.load_contexts()
    # Only a replay transport can be created here; no external transport injection.
    transport = ReplayTransport(fixture_replies(contexts) if replies is None else replies)
    prompts = {s: path.read_text(encoding="utf-8") for s, path in PROMPTS.items()}
    report = {"dataset": LABEL, "execution_mode": "offline_mock_only", "run_id": str(uuid4()),
              "model_target": "qwen4-35b-a3b", "model_executed": None, "schema_sha256": d.SCHEMA_DIGEST,
              "prompt_sha256": {s: guards.digest(p) for s,p in prompts.items()},
              "selection": selection, "external_llm_calls": 0, "actual_billing_rub": None,
              "new_llm_cost_rub": 0, "status": "COMPLETED_MOCK_REPLAY", "stop_reason": None,
              "attempts": [], "pairs": []}
    def invoke(stage, ctx, view, assemble):
        data = guards.canonical(view)
        guards.require(len(data.encode("utf-8")) <= guards.MAX_WIRE_BYTES, "INPUT_SIZE")
        rec = {"stage": stage, "run_id": str(uuid4()), "project_id": ctx.partner,
               "context_sha256": ctx.digest, "input_sha256": guards.digest(data),
               "input_bytes": len(data.encode("utf-8")), "status": "started",
               "input_tokens": None, "output_tokens": None, "provider_latency_s": None,
               "error": None}
        report["attempts"].append(rec)
        start = monotonic()
        try:
            raw = transport.complete(system=prompts[stage], data=data, timeout_s=20,
                                     max_output_chars=guards.MAX_OUTPUT_BYTES).text
            result = assemble(raw)
            rec["status"] = "guarded"
            return result
        except (ValueError, AdapterError, UnicodeError) as exc:
            # No raw model output, exception payload or secrets retained.
            rec["status"] = "rejected"
            if isinstance(exc, d.legacy.SchemaRejected):
                rec["error"] = "DTO_OR_OUTPUT_SCHEMA"
                rec["diagnostics"] = exc.details
            elif isinstance(exc, guards.Rejected):
                rec["error"] = str(exc)
            else:
                rec["error"] = "MOCK_OR_JSON_ERROR"
            raise guards.Rejected(rec["error"]) from None
        finally:
            rec["offline_elapsed_s"] = round(monotonic() - start, 6)
    for ctx in contexts:
        pair = {"project_id": ctx.partner, "context_sha256": ctx.digest, "status": "mock_pending",
                "ideation": None, "validation": None}
        report["pairs"].append(pair)
        try:
            idea = invoke("ideation", ctx, ctx.view, lambda raw: d.assemble_ideation(raw, ctx))
            pair["ideation"] = idea.body
            if guards.critical("ideation", idea.body) or idea.body["status"] != "ok":
                raise guards.Rejected("IDEATION_CRITICAL_OR_NONOK")
            if not idea.body["result"]["concepts"]:
                pair["status"] = "mock_no_idea"
                continue
            body = invoke("validation", ctx, d.validation_view(ctx, idea),
                          lambda raw: d.assemble_validation(raw, ctx, idea))
            pair["validation"] = body
            if guards.critical("validation", body) or body["status"] != "ok":
                raise guards.Rejected("VALIDATION_CRITICAL_OR_NONOK")
            pair["status"] = "mock_validated"
        except guards.Rejected as exc:
            pair["status"] = "mock_stopped"
            report["status"] = "STOPPED_MOCK_REPLAY"
            report["stop_reason"] = str(exc)
            break
    report["mock_attempt_count"] = len(transport.calls)
    report["not_attempted"] = [c.partner for c in contexts if c.partner not in {p["project_id"] for p in report["pairs"]}]
    return report

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mock", action="store_true", required=True, help="Explicit mock replay only")
    p.add_argument("--output", type=Path, required=True, help="New output file (no overwrite)")
    a = p.parse_args()
    if a.output.exists():
        p.error("output already exists")
    report = run_offline()
    with a.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    print(report["status"], "mock attempts:", report["mock_attempt_count"], "external calls:", 0)

if __name__ == "__main__":
    main()

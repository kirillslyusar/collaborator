"""MB-05.6: validated AI-02 response and local, read-only reporting."""
import argparse
import csv
import io
import json
from copy import deepcopy
from pathlib import Path
from data_adapter import Snapshot, contract
from matching_engine import _match_snapshot
from scoring import CONFIG, RELATIONS, read_json
from provenance import run_fingerprints

RULES = {r["id"]: r for r in RELATIONS}
NAMES = {"functional": "функциональная", "intent": "по намерениям",
         "semantic": "семантическая", "context": "контекстная"}
DECLARATIONS = {"intents": "intent_id", "interests": "interest_id",
                "preferences": "preference_id", "constraints": "constraint_id"}


def issue(code, message, refs=(), severity="warning"):
    return {"code": code, "message": message, "severity": severity,
            "object_refs": sorted(set(refs))}


def basis_for(snapshot, row):
    a, b = snapshot.requester, row["project_id"]
    refs = set(row["fact_refs"])
    declarations = {name: set() for name in DECLARATIONS}
    rule_ids, hypotheses, unknowns = set(), [], []
    for pid, key in ((a, "a"), (b, "b")):
        side = row[key]
        intent = side["fits"].get("intent", {}).get("criteria", {})
        declarations["intents"].update(intent.get("goals", {}).get("declaration_refs", []))
        declarations["interests"].update(intent.get("interests", {}).get("declaration_refs", []))
        for criterion in ("format", "geography", "audience"):
            declarations["preferences"].update(intent.get(criterion, {}).get("declaration_refs", []))
        declarations["preferences"].update(side["unparsed_preference_refs"])
        rule_ids.update(side["rule_ids"])
        for fit, value in side["fits"].items():
            for criterion, part in value.get("criteria", {fit: value}).items():
                coverage = part["coverage"]
                if coverage is not None and coverage < 1:
                    unknowns.append(f"{pid}: {fit}/{criterion}: недостаточно подтверждённых данных"
                                    + (" (частичное покрытие)" if coverage else ""))
        for chosen in side["functional_scenarios"]:
            hypotheses.append(f'{pid}: {chosen["rule_id"]}/{chosen["format_id"]}: '
                              f'потенциальная выгода — {chosen["benefit"]} (HYPOTHESIS)')
    for rule_id in sorted(rule_ids):
        r = RULES[rule_id]
        hypotheses.append(f'{rule_id}: {r["rationale"]} (HYPOTHESIS)')
    for scenario in row["scenarios"]:
        if scenario["condition_state"] == "unknown":
            refs.update(scenario["fact_refs"])
            unknowns.append(f'{scenario["rule_id"]}/{scenario["format_id"]}: условия не подтверждены')
            hypotheses.append(f'{scenario["rule_id"]}/{scenario["format_id"]}: '
                              f'{scenario["rationale"]} (условная HYPOTHESIS)')
    for sub in row["substitutes"]:
        hypotheses.append(f'{sub["rule_id"]}: сигнал взаимозаменяемости, не факт прямой конкуренции')
    for k in ("audience_overlap", "market_overlap"):
        if row["risk_inputs"][k] is None:
            unknowns.append(f"Competition Risk: {k} не подтверждено")
    unknowns.append("Взаимный интерес и согласие на сотрудничество не подтверждаются этим расчётом")
    checks = row["constraints"] + [c for s in row["scenarios"] for c in s["constraints"]]
    declarations["constraints"].update(c["constraint_id"] for c in checks)
    refs.update(r for c in checks for r in c["fact_refs"])
    for c in checks:
        if c["state"] == "unknown":
            unknowns.append(f'{c["constraint_id"]}: применимость ограничения неизвестна')
    for cid in row["soft_constraints"]["violated_ids"]:
        unknowns.append(f"{cid}: мягкое ограничение нарушено; числовой учёт OPEN")
    if snapshot.mode == "intent_based":
        declarations["intents"].update(i["intent_id"] for i in snapshot.declared_intents(a))
    result = {"fact_refs": sorted(refs), "hypotheses": sorted(set(hypotheses)),
              "unknowns": sorted(set(unknowns))}
    for name, key in DECLARATIONS.items():
        items = [x for pid in (a, b) for x in snapshot.declarations[name][pid]
                 if x[key] in declarations[name] and (name != "intents" or x["state"] == "declared")]
        result[key.replace("_id", "_refs")] = sorted({x[key] for x in items})
    return result


def explanation_for(snapshot, row, basis):
    parts = []
    for pid, key in ((snapshot.requester, "a"), (row["project_id"], "b")):
        side = row[key]
        known = [NAMES[k] for k, v in side["fits"].items() if v["score"] is not None]
        parts.append(f'{pid}: подтверждённые направления оценки — {", ".join(known) or "нет"}')
        intent = side["fits"].get("intent")
        if intent and intent["score"] is None:
            parts.append(f"{pid}: намерения не оценены по достаточным данным; это не отказ")
        for fit, value in side["fits"].items():
            for criterion, part in value.get("criteria", {}).items():
                if not isinstance(part["score"], (int, float)):
                    continue
                codes = sorted({f'{snapshot.claims[r]["kind"]}:{snapshot.claims[r]["code"]}'
                                for r in part["fact_refs"] if snapshot.claims[r]["code"]})
                state = "подтверждённое несоответствие" if part["score"] == 0 else (
                    "частичный сигнал" if part["score"] < 100 else "поддержанный сигнал")
                parts.append(f'{pid}: {fit}/{criterion} — {state}'
                             + (f' ({", ".join(codes)})' if codes else ""))
        for s in side["functional_scenarios"]:
            parts.append(f'{pid}: возможная выгода по {s["rule_id"]}/{s["format_id"]} — {s["benefit"]} (гипотеза)')
    if basis["fact_refs"]:
        parts.append("Основания Claims: " + ", ".join(basis["fact_refs"]))
    if basis["intent_refs"] or basis["interest_refs"] or basis["preference_refs"]:
        parts.append("Явные декларации: " + ", ".join(basis["intent_refs"] + basis["interest_refs"] + basis["preference_refs"]))
    parts.append("Риск конкуренции: " + row["risk"] + " (диагностический сигнал, не подтверждение статуса конкурента)")
    if row["soft_constraints"]["violated_ids"]:
        parts.append("Мягкие ограничения: " + ", ".join(row["soft_constraints"]["violated_ids"]) + "; числовой учёт OPEN")
    parts.append("Потенциальный партнёр; взаимный интерес требует отдельного подтверждения")
    return ". ".join(parts) + "."


def _envelope(snapshot):
    return {"component": "matching", "message_type": "response",
            "run_id": snapshot.request["run_id"], "version": deepcopy(snapshot.version),
            "status": "ok", "result": {"requester_id": snapshot.requester, "candidates": []},
            "evidence": [], "assumptions": [
                "Оценка экспертного baseline не является вероятностью мэтча.",
                "Правила межатрибутных связей остаются HYPOTHESIS.",
                "Мягкие ограничения, не связанные с конкуренцией: числовой учёт OPEN."
            ], "warnings": [], "errors": []}


def _response(snapshot, diagnostics):
    response = _envelope(snapshot)
    if snapshot.version["dataset_mode"] == "synthetic":
        response["assumptions"].append("Синтетический сценарий; не данные о реальном сотрудничестве.")
    if diagnostics["status"] == "needs_input":
        response.update(status="needs_input", result=None, warnings=[
            issue("MISSING_INTENT", "Для intent_based необходимо заявленное намерение инициатора.",
                  [snapshot.requester])])
        return response
    evidence = set()
    for row in diagnostics["ranked"]:
        basis = basis_for(snapshot, row)
        evidence.update(snapshot.evidence_for(basis["fact_refs"]))
        response["result"]["candidates"].append({"project_id": row["project_id"], "rank": row["rank"],
            "status": "potential", "basis": basis, "explanation": explanation_for(snapshot, row, basis)})
    for state, code, message in (
        ("excluded", "CANDIDATE_EXCLUDED", "Кандидаты исключены подтверждёнными ограничениями."),
        ("needs_input", "CANDIDATE_NEEDS_INPUT", "Требуется проверка жёсткого ограничения или допустимого сценария."),
        ("unknown", "CANDIDATE_UNKNOWN_SCORE", "Недостаточно данных для двусторонней оценки.")):
        ids = [r["project_id"] for r in diagnostics["diagnostics"] if r["state"] == state]
        if ids:
            response["warnings"].append(issue(code, message, ids))
    if not response["result"]["candidates"] and any(r["state"] in ("needs_input", "unknown")
                                                     for r in diagnostics["diagnostics"]):
        response.update(status="needs_input", result=None)
    response["evidence"] = sorted(evidence)
    return response


CSV_FIELDS = ["run_id", "snapshot_id", "requester_id", "project_id", "dataset_mode", "mode",
              "state", "rank", "compatibility", "coverage", "coverage_factor", "risk", "risk_factor",
              "rank_score", "rank_band", "a_score", "b_score", "a_coverage", "b_coverage"]
CSV_FIELDS += [f"{side}_{fit}_{field}" for side in ("a", "b") for fit in NAMES
               for field in ("score", "coverage")]
CSV_FIELDS += ["explanation", "fact_refs", "evidence_refs", "hypotheses", "unknowns",
               "intent_refs", "interest_refs", "preference_refs", "constraint_refs",
               "soft_violated_ids", "soft_unknown_ids", "reason", "request_sha256"]


def _safe_cell(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    if isinstance(value, str) and value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value


def csv_report(snapshot, diagnostics, response):
    ranked = {r["project_id"]: r["rank"] for r in diagnostics["ranked"]}
    candidates = {r["project_id"]: r for r in (response["result"] or {}).get("candidates", [])}
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
    writer.writeheader()
    for row in sorted(diagnostics["diagnostics"], key=lambda r: (
            ranked.get(r["project_id"], float("inf")), r["project_id"])):
        pid = row["project_id"]
        candidate = candidates.get(pid, {})
        basis = candidate.get("basis", {})
        if not candidate and "a" in row and "b" in row:
            basis = basis_for(snapshot, row)
        output = {k: row.get(k) for k in CSV_FIELDS}
        output.update(run_id=snapshot.request["run_id"], snapshot_id=snapshot.context["snapshot_id"],
                      requester_id=snapshot.requester, dataset_mode=snapshot.version["dataset_mode"],
                      mode=snapshot.mode, rank=ranked.get(pid),
                      request_sha256=diagnostics["provenance"]["request_sha256"],
                      explanation=candidate.get("explanation"))
        for side in ("a", "b"):
            direction = row.get(side, {})
            for field in ("score", "coverage"):
                output[f"{side}_{field}"] = direction.get(field)
                for fit in NAMES:
                    output[f"{side}_{fit}_{field}"] = direction.get("fits", {}).get(fit, {}).get(field)
        checks = row.get("constraints", []) + [c for s in row.get("scenarios", []) for c in s["constraints"]]
        for k in ("fact_refs", "hypotheses", "unknowns", "intent_refs", "interest_refs",
                  "preference_refs", "constraint_refs"):
            if k in basis:
                output[k] = basis[k]
        if basis:
            output["evidence_refs"] = snapshot.evidence_for(basis["fact_refs"])
        else:
            refs = set(row.get("fact_refs", [])) | {r for c in checks for r in c["fact_refs"]}
            output["fact_refs"] = sorted(refs)
            output["evidence_refs"] = snapshot.evidence_for(refs)
            output["constraint_refs"] = sorted({c["constraint_id"] for c in checks}
                                                | set(row.get("scoped_constraint_ids", [])))
            output["unknowns"] = sorted({f'{c["constraint_id"]}: неизвестное ограничение'
                                          for c in checks if c["state"] == "unknown"})
        if not candidate:
            output["reason"] = row.get("reason") or {
                "excluded": "confirmed hard constraint", "needs_input": "unresolved hard constraint",
                "unknown": "bilateral score unknown"}.get(row["state"])
        output["soft_violated_ids"] = row.get("soft_constraints", {}).get("violated_ids")
        output["soft_unknown_ids"] = row.get("soft_constraints", {}).get("unknown_ids")
        writer.writerow({k: _safe_cell(v) for k, v in output.items()})
    return stream.getvalue()


def run_matching(request):
    """Return response + diagnostics + CSV only after unchanged AI-02 exchange validation.
    Malformed/ineligible requests are rejected, never disguised as valid exchanges.
    """
    snapshot = Snapshot(request)
    if snapshot.version["algorithm_version"] != CONFIG["version"]:
        raise ValueError("ALGORITHM_VERSION_MISMATCH")
    fingerprints = run_fingerprints(snapshot.request)
    try:
        diagnostics = _match_snapshot(snapshot)
        response = _response(snapshot, diagnostics)
        contract.validate_exchange(snapshot.request, response)
        report = csv_report(snapshot, diagnostics, response)
        diagnostics["response_status"] = response["status"]
        # Check serialization before returning any successful result.
        diagnostics = json.loads(json.dumps(diagnostics, ensure_ascii=False, allow_nan=False))
    except Exception as exc:
        # Fail closed after request validation; no partially ranked candidates.
        # Preserve missing-required-intent status per D61.
        response = _envelope(snapshot)
        if snapshot.mode == "intent_based" and not snapshot.declared_intents(snapshot.requester):
            response.update(status="needs_input", result=None, warnings=[
                issue("MISSING_INTENT", "Требуется заявленное намерение инициатора.", [snapshot.requester])])
        else:
            response.update(status="error", result=None, errors=[
                issue("MATCHING_EXECUTION_ERROR", "Не удалось сформировать проверенный результат.",
                      severity="critical")])
        contract.validate_exchange(snapshot.request, response)
        diagnostics = {"run_id": snapshot.request["run_id"], "snapshot_id": snapshot.context["snapshot_id"],
                       "algorithm_version": CONFIG["version"], "mode": snapshot.mode,
                       "dataset_mode": snapshot.version["dataset_mode"], "status": response["status"],
                       "response_status": response["status"], "error_type": type(exc).__name__,
                       "ranked": [], "diagnostics": [], "provenance": fingerprints}
        report = csv_report(snapshot, diagnostics, response)
    return {"response": response, "diagnostics": diagnostics, "csv": report}


def write_run(request, output_dir):
    """New local directory only; never overwrite a previous run."""
    run = run_matching(request)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=False)
    created = []
    try:
        for name, value in (("response.json", run["response"]), ("diagnostics.json", run["diagnostics"]),
                            ("matching-report.csv", run["csv"])):
            path = out / name
            content = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False,
                                                                       indent=2, allow_nan=False) + "\n"
            with path.open("x", encoding="utf-8", newline="") as handle:
                created.append(path)
                handle.write(content)
    except Exception:
        for path in created:
            path.unlink()
        out.rmdir()
        raise
    return run


def main():
    parser = argparse.ArgumentParser(description="Offline AI-02 Matching report")
    parser.add_argument("request", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    run = write_run(read_json(args.request), args.output_dir)
    print(run["response"]["status"])
    return 1 if run["response"]["status"] == "error" else 0


if __name__ == "__main__":
    raise SystemExit(main())

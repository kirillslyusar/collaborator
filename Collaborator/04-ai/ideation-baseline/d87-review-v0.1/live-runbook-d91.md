# D91 — ссылка на ресурс один раз, local unvalidated draft

**AGREED 02.01.2027; LIVE STOPPED, no retry.** [Фактический результат D91](live-result-d91-2027-01-02.md): один Ideation, ISSUE_SCOPE, отдельный локальный unvalidated draft сохранён. Команды ниже исторические — НЕ запускать повторно. [D90 STOPPED](live-result-d90-2027-01-02.md), D88/D89/D90 leases immutable, no retry. [Issue #4](https://github.com/kirillslyusar/collaborator/issues/4) / [#8](https://github.com/kirillslyusar/collaborator/issues/8).

## Scope
- Only Pure Sense × Смена (COL-0472), pinned packet, 20 admitted dev attributes and 12 synthetic declarations. Same Qwen4 qwen4-35b-a3b, alias-unpinned; max 1 Ideation + 1 separate Validation, 2 attempts, no retry. 6000 output tokens, 40000 wire bytes, 6000 concept bytes, 24000 output body bytes. No provider mode or reasoning override; exact alias Structured Outputs support unverified.
- [DTO schema D90 retained](compact-dto-v0.1.json), [D91 mapping](compact_dto_v02.py), [Ideation v0.4](ideation-dev-v0.4.md), [Validation v0.4](validation-dev-v0.4.md). Explicit allowed_resources derived from admitted scope: COL-0012-A05, COL-0472-A07, COL-0472-A08; availability not_confirmed. Code adds explicitly selected valid resource IDs to fact_refs/evidence (deduplicated), no inference; no requirement for model to list ID twice. Reject unknown ID, wrong kind, duplicate selection separately (RESOURCE_UNKNOWN_ID / RESOURCE_WRONG_KIND / RESOURCE_DUPLICATE); final original structure and resource scope guard retained. Product/service/competency/tag stay their own kinds; material unknown => no pass. No changes to AI-02 or matching.
- New owner-approved local quarantine: only when Ideation yields structurally valid DTO idea but mapping/guard rejects, bounded title (512 UTF-8 bytes) and description (4000 UTF-8 bytes) copied separately as UNVALIDATED_REJECTED_DRAFT. No benefit/refs/other raw provider data, credentials or reasoning; skip if actual env credential value present or text exceeds bounds. Text may contain unverified assertions; no product acceptance or further Validation from quarantine, no repository/sheet publication. Output file named from report stem + "-unvalidated-draft.json"; report only marker (no draft text). Existing draft/output path blocks live. Only owner can review/share separately; don't treat it as accepted idea. Invalid DTO, incomplete or usage failure cannot yield quarantine. Critical finding on structurally guarded result retains normal stopped review output, not accepted. No automatic retries.
- Stop on critical, any error, unknown usage, overestimate/budget; no supported idea with reason is reportable, not product success. Dev validation not independent Evals, consent, or readiness.
- [Frozen preflight](preflight-d91.json): prior estimate 5.3151 ₽ D88–D90; 11.8048 ₽ new worst estimate, combined 17.1199 ₽, target 50 ₽. Unchanged 0.10/0.30 ₽/1000 assumption, account RUB and risk must be confirmed; actual billing unknown, not provider hard cap.

## Windows
From cloned repository root, in prepared .venv:
```powershell
git pull --ff-only
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d87-review-v0.1/live_review_v04.py --preflight
Test-Path Env:YANDEX_API_KEY
Test-Path Env:YANDEX_FOLDER_ID
```
Only if PREFLIGHT_OK, both True, account RUB and estimated risk accepted:
```powershell
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d87-review-v0.1/live_review_v04.py --live --confirm-rub-tariff --accept-estimate-risk --output "$HOME/collaborator-d91-review.json"
```
Exactly once. New lease `$HOME/.collaborator/d91-ideation-review-v01`; never delete/move/reset. Share review JSON; if separate `collaborator-d91-review-unvalidated-draft.json` exists, inspect locally then optionally share for product discussion only, do not publish to GitHub/Sheets. No credential sharing. On STOPPED do not retry; owner decides whether to pause/revisit architecture or model; no subsequent pairs without owner acceptance.

## Offline results
D91 25 + D90 26 + D89 22 + D88 28 = 101/101; AI-04 52/52; AI-02 77/77; 230/230 total, no paid LLM calls. Verified pinned scope and allowlist, union with resource omitted from original basis, no mutation, deduplication, all three resource error conditions, malicious allowlist cannot bypass, nonresource basis, bilateral/evidence/material unknown, quarantine only schema-valid guard-rejected title/description, size/credential bounds, no invalid draft from incomplete/malformed and no overwrite, budget/cap, critical, two-call limit and lease. Live attempted, STOPPED at ISSUE_SCOPE. Accepted semantic quality not evaluated; owner may review local unvalidated text separately. MS-04 REVIEW, MS-05 not started; no issue closure, no profile, rank or contract change.

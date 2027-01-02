# D94 — bounded live protocol / owner-authorized local run

**02.01.2027 · D93 offline accepted by owner; D94 preparation AGREED / REVIEW, paid protocol AGREED / LIVE PENDING OWNER.**
[#4](https://github.com/kirillslyusar/collaborator/issues/4) · [#8](https://github.com/kirillslyusar/collaborator/issues/8) · [D93](../d93-dev-v0.1/README.md).
Owner explicitly accepted protocol, budget, public-data transfer and estimate risk in chat (02.01.2027). [Authorization](authorization-d94.json) binds exact frozen preflight hash, pair IDs, model, lease and limits. LIVE_APPROVED=true only for this version and local run; current account RUB tariffs still must be confirmed locally. D88–D91 stopped permanently; no restart or journal reset.

## Agreed protocol

- Frozen D92 TOP-3: Pure Sense × FUTURO (COL-0442), × Смена (COL-0472), × Барн (COL-0787), in that order; exact experimental rank 97.95918367346938 each. Conditional hybrid-dev, zero confirmed readiness; real AI-02 scope remains blocked. No auto replacement of missing/failed pairs.
- Qwen4 qwen4-35b-a3b alias unpinned, exact D93 hashed prompts/schema and pinned contexts; real_generation_allowed=false. No model change, provider Structured Outputs or reasoning override; no action tools. One Ideation (0–1 concept) followed by separate Validation only if guarded concept exists. ≤6 attempts, no automatic retries. No idea: report reason and proceed. Provider/usage/schema/guard/non-ok/critical error: stop entire run; remaining pairs not attempted. Noncritical revise/reject is a legitimate outcome, not acceptance.
- Existing Yandex worker (single HTTPS, no retry, timeout); cap 6000 output tokens and 40000 actual serialized wire bytes per call. Validation size depends on generated concept; oversize stops before reserving/sending, no truncation or guard bypass. D93 context lineage, inherited schema/scope/availability checks unchanged.
- New fixed one-shot lease at $HOME/.collaborator/d94-top3-review-v01; reserve before each transport, exclusive-create and fsync metadata/result files; no overwrites or restart after interruption. Local report must be new and outside repo. No raw provider response, reasoning content, API key or folder ID. Guarded business body local; separate bounded title/description quarantine for schema-valid guard-rejected Ideation, not accepted, no credentials/invalid refs/raw payload. Owner consent covers this D94 local draft policy; never copy rejected draft into repo/Sheets.
- After actual live readback and owner review: existing Matching Evaluation with rank, rationale, idea, contribution/benefits, evidence, conditions and verdict; never export unvalidated drafts. No publications, invites, real match, profile/contract/rank changes or new UI.

## Cost gate (AGREED estimate policy only)

[Frozen preflight](preflight-d94.json). Historical uncached Qwen4 rates 0.10 ₽ input / 0.30 ₽ output per 1000 tokens, **current RUB account rates and invoice unverified**. Local heuristic input estimate = serialized wire bytes + 1024. Max reserve per call = (40000+1024)×0.10/1000 + 6000×0.30/1000 = 5.9024 ₽.

| Item | RUB |
|---|---:|
| D88–D91 prior usage estimates | 6.5629 |
| Worst new local reservation (6×5.9024) | 35.4144 |
| Combined local worst estimate | 41.9773 |
| Total estimated policy target | 50.00 |

Not a provider hard billing cap or verified billable-token bound; unknown usage, usage/cost above reserve or exhaustion => stop. Actual billing stays null until verified. Owner accepted protocol, risk, scope, public-data transfer and estimated budget; before proceeding, confirm account RUB tariff matches exact stated rates. If it differs, stop and discuss again. Old journals/estimates immutable.

## Verification (offline dev/self_check)

[Runner](run_d94.py) · [mock metadata](offline-summary.json) · [tests](test_d94.py).
Preparation checkpoint: **301/301 tests PASS** (23 D94 + 36 D93 + 101 D88–91 + 52 AI-04 baseline + 77 AI-02 + 12 TOP-K). 3/3 mock pairs, 6 simulated reserved stages, 0 external calls, 0 ₽ new external cost. Mock usage estimate 0.66 ₽ is not expenditure. Checks: frozen preflight/scope/cost; exact stage projection; reservation-before-send; one-shot lease/no overwrite/no retry; both live authorization locks; zero idea; timeout/incomplete/unknown usage; excess usage; oversized Validation before reservation; schema/guard/material unknown/critical stop; redacted diagnostics, draft isolation and secret blocking. Python 3.12.16 / jsonschema 4.26.0 on Linux, Windows not run. Real model response, provider compatibility, live costs/latency, semantic quality and independent Evals NOT EVALUATED.

Safe Windows PowerShell preflight, from repo root:
    git pull --ff-only
    .\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d94-live-v0.1/run_d94.py --preflight
    .\.venv\Scripts\python.exe -m unittest discover -s Collaborator/04-ai/ideation-baseline/d94-live-v0.1 -q

Expected PREFLIGHT_OK and live_authorized=true. Historical frozen preflight-d94.json remains unchanged; CLI overlays verified authorization. Authorization version regression: **305/305 tests PASS** (27 D94 + 278 previous), including tampered authorization/no confirmations/wrong lease blocked and positive gate with a fake transport/temporary lease only. 0 actual LLM calls / 0 ₽. Account tariff/billing not independently verified. Owner runs locally exactly once.

Check existence only (never print values):
    Test-Path Env:YANDEX_API_KEY
    Test-Path Env:YANDEX_FOLDER_ID

Only if both True, preflight OK, and owner confirms account rates 0.10/0.30 RUB per 1000 tokens and accepts estimate risk:
    .\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d94-live-v0.1/run_d94.py --live --confirm-rub-tariff --accept-estimate-risk --output "$HOME/collaborator-d94-review.json"

One run, never retry even after STOPPED or interrupted. Send collaborator-d94-review.json in chat for readback; any numbered unvalidated-draft file is optional local title/description only, not accepted and not for GitHub/Sheets. If preflight or credentials/tariff differs, stop without live execution. MS-04 REVIEW, MS-05 not begun, AI-04 REVIEW. AI-05 unchanged.

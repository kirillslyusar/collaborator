# ID-04.1 — local model comparison after D80 smoke

> **D83 (30.12.2026): STOPPED_BY_OWNER / INCOMPLETE. Do not execute live commands in Steps 2–3.** Qwen4 selected as working baseline; 2/22 attempted, remaining attempts cancelled. Historical instructions below are retained for reproducibility only. Do not retry, bypass the ledger or run paid calls under D79–D82. Invoice reconciliation remains pending; any new experiment requires separate authorization. Offline verification only is safe.

30.12.2026 · Issue #4 · implementation REVIEW, live comparison NOT RUN. First [Qwen ID2-07 report](reports/id04-d80-qwen-smoke-2026-12-30.md) is preserved. Existing D77/D79/D80 scope, two approved model aliases, fixed synthetic cases, prompts and max 22 attempts (including smoke), no retries. 100 RUB target, 300 RUB maximum acceptable total, not additional budget.

## Step 1 — offline verification (safe now)

From local repository root, PowerShell:

```powershell
git pull --ff-only
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/v0.1.0/comparison_live.py --stage plan
.\.venv\Scripts\python.exe -m unittest discover -s Collaborator/04-ai/ideation-baseline/v0.1.0 -q
```

Expected 52 test methods PASS (latest diagnostic regression included); plan uses no API. Existing AI-02 77/77 and Matching 70/70 local tests remain separate.

## Step 2 — live fixed tranche (D82 allows pending invoice)

Retain the original local smoke report `$HOME/collaborator-id04-smoke.json` and reservation `$HOME/.collaborator/id04-d80-first-attempt.json`. The runner checks case/prompt/payload hashes, contract, scope, verdict, usage and matching reservation. Account must be confirmed RUB consumption pricing for both models, credentials set locally, actual first billed RUB amount if available. D82 (owner approved 30.12.2026) permits proceeding on verified usage estimate while invoice pending. Do not invent the amount.

Five remaining fixed critique attempts: DeepSeek ID2-07, Qwen/DeepSeek ID2-08, Qwen/DeepSeek ID2-12. Explicit `--confirm-d80-estimate-risk` acknowledges the existing D80 estimated rather than hard provider budget policy; current [model catalogue](https://aistudio.yandex.ru/ru/docs/ai-studio/concepts/generation/models) lists 1,048,576 token context for both models, DeepSeek full-context illustrative cost 316.5728 RUB exceeds 300. [Release notes](https://aistudio.yandex.ru/ru/docs/ai-studio/release-notes/) describe DeepSeek 1214 context expansion; no alternative model substitution. The provider count preflight remains unavailable; do not represent the accepted estimate as guaranteed. If owner requires a hard ceiling, do not enable DeepSeek.

```powershell
$confirmed = Read-Host "Actual reconciled smoke cost in RUB (decimal point)"
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/v0.1.0/comparison_live.py --stage fixed --confirm-rub-tariff --smoke-billed-rub $confirmed --confirm-d80-estimate-risk
```

If the bill has not appeared, use this D82 alternative instead (do not supply fake billed amount):

```powershell
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/v0.1.0/comparison_live.py --stage fixed --confirm-rub-tariff --allow-pending-smoke-billing --confirm-d80-estimate-risk
```

Use either mode, not both. For subsequent generated tranche, use the same billing mode plus `--confirm-previous-reviewed`; when actual first charge appears, supply `--smoke-billed-rub` instead of pending flag, existing ledger retained and charge recorded in `smoke-billing-reconciliation.json`. Previously confirmed charges cannot be revised or erased automatically. The cumulative usage estimate never drops below prior observed costs. Only after tariff and D80 risk understood. No code automatically launches external actions outside the synthetic dev experiment. The runner stops at wrong expected verdict/finding type on fixed cases or technical error; textual explanation still requires manual comparison. Do not rerun failed attempts; retain results.

## Step 3 — generated cases

After reviewing fixed results and checking no critical miss, same local CLI with `--stage generated`, same amount and confirmation flags plus `--confirm-previous-reviewed`. Each invocation runs next eligible generation case (ID2-09/10 for each model) and up to three separate critiques; zero concepts/needs_input also preserved. Review each case before next invocation. A detected fabricated consent/hard constraint violation in generated concept stops subsequent calls. Other semantic errors or critical misses require human review; code checks contract, not full semantics. ID2-11 duplicate pair remains manual, no call.

## Guard and outputs

- Shared persistent directory `$HOME/.collaborator/id04-d80-comparison`. Immutable seed records smoke hash, billed amount and frozen case/prompt hashes. Per-attempt reservation written before HTTP; result written even on technical failure if process survives. A missing or failed result blocks all continuation. Do not delete, edit, relocate, or use another device/account to bypass ledger.
- Each request uses same D80 output limit 4000, same 60 s bounded transport, synthetic scoped payload only, no reference expected labels in model payload. No automatic retries, no user messages or publication. Aliases unpinned; immutable exact provider model version unknown.
- Cumulative spend = smoke uncached usage estimate while billing pending (otherwise max(reconciled smoke charge, smoke uncached usage estimate)) + subsequent observed input/output at uncached verified rates. No unknown cost treated as zero. Prior to each call, byte count + 1024 heuristic and output cap must fit **100 RUB target including prior usage**. Stops before sending if target estimate exceeded; any observed usage >300 ceiling is STOP. Full-context scenario > remaining ceiling requires explicit D80 estimated-risk acknowledgement. Not a hard billing guarantee and no authorization beyond 300. Failed/timeout response may be billed without known usage; stop. Actual invoice reconciliation remains separate.
- All outputs have case/model/run/snapshot/prompt/input hashes, exchange and usage. Comparison quality still REVIEW_REQUIRED and dev/self_check. No final model selection until review. Money figures are usage estimates except owner-confirmed first billed amount.
- Offline checks on Python 3.12.16: 51/51 AI-04 tests (36 existing + 12 comparison + 3 D82), 77/77 AI-02 PASS. Simulated HTTP including 22-attempt maximum, zero-concept path, fixed outcome stop, unresolved reservation, immutable seed, absent risk confirmation, estimated target and invalid cost. Reconstructed smoke payload hash matches owner-reported 0b237376847c880f9476cb04388fb407a872e05100e0df0edc17bb8b78e912c4. No external requests in development; 48/48 previous version already passed on Windows; new 51/51 Windows rerun and actual subsequent usage pending. D82 tests cover pending null billing, append-only reconciliation and conservative baseline.

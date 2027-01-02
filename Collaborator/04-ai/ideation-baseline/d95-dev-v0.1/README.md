# D95 — TOP-3: size policy and pair isolation (offline REVIEW)

**AGREED** (02.01.2027): [architecture proposal](https://github.com/kirillslyusar/collaborator/issues/4#issuecomment-8313398517), accepted by owner in chat. **AGREED**: live execution on the frozen TOP-3, public research transfer and estimated budget accepted in chat. [Authorization](authorization-d95.json) binds the frozen preflight.

## Minimal change

- Same D92 rank and D93 immutable contexts, aliases, semantic DTO, Qwen4 alias, separate validation, evidence assembly and real AI-02 block. D95 uses a separate runner derived from D94; previous runner and one-shot lease unchanged.
- The inherited internal 6,000-byte concept gate is still the default for D88–D94. D95 explicitly uses the enclosing 24,000-byte assembled body cap. Before reserving Validation, serialize the actual complete request with the same canonical UTF-8 serializer as transport and require <=40,000 bytes. DTO/full body cap remains 24,000 bytes; max output 6,000 tokens. Never truncate an idea, evidence, conditions or unknowns. Logs include actual wire, assembled body and concept byte counts when available; pre-reservation rejections record actual Validation size.
- Brief prompt additions request concise content, not arbitrary technical IDs; preserve material information. The exact DTO is reassembled and checked again against the same digest before Validation. All alias, scope, evidence, bilateral, availability, provenance and material unknown guards remain.
- Pair-local only: completed provider result with known, within-reserve usage and a recognized technical parse/schema/size code (see preflight); also actual oversized Validation wire before reservation. Reject the pair, no retry, proceed to remaining partners. No idea skips Validation. Recognizable critical signals even in schema-invalid DTOs, scope/evidence failures, unsafe pass, provider/transport failure, unknown usage, budget excess or I/O stop globally. Local unvalidated title/description quarantine remains bounded and private. No accepted real proposals; all outputs marked hybrid-dev.
- Historical experiments D88–D94 are STOPPED/consumed: no retry or journal reset. No contract, research profile, TOP-K rank, Sheets or issue closure changed.

## Offline result

333/333 technical tests passed at offline checkpoint (28 new, 305 regression); after live authorization 32/32 D95 tests passed (4 additional authorization cases, 305 prior regression unchanged); Python 3.12; zero external LLM requests, zero new spend. Test transport and temporary leases only. Regression covers D94 historical 6,000-byte guard, long content >6,000 bytes reaching actual Validation wire intact, oversized Validation wire skipped before reservation, local invalid Ideation/Validation format and continuation, critical signal in invalid DTO, scope/material/secret/usage/transport and no retry guards. Not evidence of live model quality.

Run locally (PowerShell, from repo root, no paid calls):

```powershell
Push-Location Collaborator/04-ai/ideation-baseline/d95-dev-v0.1
..\..\..\..\.venv\Scripts\python.exe -m unittest test_d95 -q
..\..\..\..\.venv\Scripts\python.exe run_d95.py --preflight
Pop-Location
```

## Live protocol — AGREED, executed / consumed

Frozen [preflight](preflight-d95.json), Pure Sense × FUTURO, Смена, Барн in that order, rank 97.95918 each, experimental hybrid-dev only. Up to 3 Ideation + 3 Validation (if guarded), one-shot new lease `d95-top3-review-v01`, no retries. Same Qwen4, public research context transfer explicitly authorized for this run. Usage estimate D88–D94 7.7411 ₽; worst new estimate 35.4144 ₽; combined 43.1555 ₽, agreed combined target 50 ₽. Historical RUB rate assumption input 0.10/output 0.30 per 1,000 tokens, local confirmation required; estimate is not actual billing or provider hard cap. LIVE_APPROVED=true only with the [pinned authorization](authorization-d95.json); both CLI and inner runner enforce it. Owner executed locally once: [live result](live-result-d95-2027-01-02.md), lease consumed, do not run again. No live invocation executed by this workspace. No real AI-02 readiness and no automatic export. Product owner reviews eligible dev concepts and validation findings before transfer to Matching Evaluation. MS-04 REVIEW; MS-05 not started; AI-04 REVIEW.

## Historical one-shot Windows execution (consumed — do not run again)

From the repository root, use existing .venv and existing private environment variables (never paste keys into chat):

```powershell
git pull --ff-only
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d95-dev-v0.1/run_d95.py --preflight
```

Expected `PREFLIGHT_OK`, `live_authorized: true`; if preflight fails, stop. Confirm in the Yandex account that RUB rates are 0.10 input / 0.30 output per 1000 tokens; if different or unknown, stop. Actual billing remains unknown; no hard provider cap. With the matching tariff and accepted estimate risk:

```powershell
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d95-dev-v0.1/run_d95.py --live --confirm-rub-tariff --accept-estimate-risk --output "$HOME/collaborator-d95-review.json"
```

One run only, including if STOPPED/interrupted. Do not reset the lease or retry D88–D95. Upload the local `collaborator-d95-review.json` to the project chat; optional numbered unvalidated draft files are private and not accepted or exported. Do not share credentials. Product review and transfer to Matching Evaluation follow readback, not automatic.

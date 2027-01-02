# D95 — TOP-3: size policy and pair isolation (offline REVIEW)

**AGREED** (02.01.2027): [architecture proposal](https://github.com/kirillslyusar/collaborator/issues/4#issuecomment-8313398517), accepted by owner in chat. **PROPOSED**: new live execution, separate consent required.

## Minimal change

- Same D92 rank and D93 immutable contexts, aliases, semantic DTO, Qwen4 alias, separate validation, evidence assembly and real AI-02 block. D95 uses a separate runner derived from D94; previous runner and one-shot lease unchanged.
- The inherited internal 6,000-byte concept gate is still the default for D88–D94. D95 explicitly uses the enclosing 24,000-byte assembled body cap. Before reserving Validation, serialize the actual complete request with the same canonical UTF-8 serializer as transport and require <=40,000 bytes. DTO/full body cap remains 24,000 bytes; max output 6,000 tokens. Never truncate an idea, evidence, conditions or unknowns. Logs include actual wire, assembled body and concept byte counts when available; pre-reservation rejections record actual Validation size.
- Brief prompt additions request concise content, not arbitrary technical IDs; preserve material information. The exact DTO is reassembled and checked again against the same digest before Validation. All alias, scope, evidence, bilateral, availability, provenance and material unknown guards remain.
- Pair-local only: completed provider result with known, within-reserve usage and a recognized technical parse/schema/size code (see preflight); also actual oversized Validation wire before reservation. Reject the pair, no retry, proceed to remaining partners. No idea skips Validation. Recognizable critical signals even in schema-invalid DTOs, scope/evidence failures, unsafe pass, provider/transport failure, unknown usage, budget excess or I/O stop globally. Local unvalidated title/description quarantine remains bounded and private. No accepted real proposals; all outputs marked hybrid-dev.
- Historical experiments D88–D94 are STOPPED/consumed: no retry or journal reset. No contract, research profile, TOP-K rank, Sheets or issue closure changed.

## Offline result

333/333 technical tests passed (28 new, 305 regression); Python 3.12; zero external LLM requests, zero new spend. Test transport and temporary leases only. Regression covers D94 historical 6,000-byte guard, long content >6,000 bytes reaching actual Validation wire intact, oversized Validation wire skipped before reservation, local invalid Ideation/Validation format and continuation, critical signal in invalid DTO, scope/material/secret/usage/transport and no retry guards. Not evidence of live model quality.

Run locally (PowerShell, from repo root, no paid calls):

```powershell
Push-Location Collaborator/04-ai/ideation-baseline/d95-dev-v0.1
..\..\..\..\.venv\Scripts\python.exe -m unittest test_d95 -q
..\..\..\..\.venv\Scripts\python.exe run_d95.py --preflight
Pop-Location
```

## Next live protocol — PROPOSED, NOT authorized

Frozen [preflight](preflight-d95.json), Pure Sense × FUTURO, Смена, Барн in that order, rank 97.95918 each, experimental hybrid-dev only. Up to 3 Ideation + 3 Validation (if guarded), one-shot new lease `d95-top3-review-v01`, no retries. Same Qwen4, public research context transfer requires explicit authorization. Usage estimate D88–D94 7.7411 ₽; worst new estimate 35.4144 ₽; combined 43.1555 ₽, proposed combined target 50 ₽. Historical RUB rate assumption input 0.10/output 0.30 per 1,000 tokens, local confirmation required; estimate is not actual billing or provider hard cap. No new paid invocation now: LIVE_APPROVED=false, no authorization file; both CLI and inner runner block. Separate owner approval and pinned authorization, then local run. No real AI-02 readiness and no automatic export. Product owner reviews eligible dev concepts and validation findings before transfer to Matching Evaluation. MS-04 REVIEW; MS-05 not started; AI-04 REVIEW.

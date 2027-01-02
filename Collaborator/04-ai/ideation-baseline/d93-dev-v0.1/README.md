# D93 — compact Ideation → Validation / offline integration

**AGREED, 02.01.2027 (owner confirmed in chat) · implemented / REVIEW.** [Issue #4](https://github.com/kirillslyusar/collaborator/issues/4) · [D93 proposal](https://github.com/kirillslyusar/collaborator/issues/4#issuecomment-8312585778) · [Issue #8](https://github.com/kirillslyusar/collaborator/issues/8).
The approval is for offline implementation only, not live calls or acceptance of AI-04/MS-04. D88–D91 stopped permanently; journals unchanged. No sheet or profile writes, no actions.

## Implementation

- [prepare_top_k.py](prepare_top_k.py): recompute D92 TOP-3 from pinned D87 expanded+EXP and compare saved selection. Project the selected candidates into the existing D87 review preparation in memory (original handoff unchanged). Use existing admitted strict/documented attributes, frozen source evidence, synthetic overlay, original AI-02 exchange preflight; no fabricated prior. Refuse optimization mode because inherited preparation uses asserts. The original real AI-02 exploration preflight is BLOCKED_MATCHING_SCOPE for all three; D93 output is a hybrid-dev artifact, never an AI-02 real exchange. No live eligibility inferred.
- [semantic_dto.py](semantic_dto.py) / [schema](semantic-dto-v0.1.json): deterministic pair-local A/B nonresource, R resource, G goal, F format aliases; model gets no technical ID fields. Only selected aliases resolve back to pinned attributes/declarations and evidence. Generic issues keep severity/text with empty object_refs (already valid in the existing body schema). Findings can select attribute aliases when relevant; no invalid supplied refs discarded. Resource selected once, exact union into technical evidence basis, unchanged original body schema/scope guards and availability checks. Python creates IDs and assembly; no semantic repair or inferred availability. Unknowns retain text and material flag in the DTO; final body preserves both as labeled text. Any material unknown in either stage precludes pass, including nonresource conditions. Known unavailable material resources and critical/consent/constraint findings require reject per inherited guard.
- [Ideation prompt](ideation-v0.1.md) / [Validation prompt](validation-v0.1.md): separate calls, one or zero ideas per partner, bilateral business semantics, no actions. Validation takes the exact frozen context + guarded idea; verifies context digest, prior body and idea lineage; no self-approval.
- [offline_review.py](offline_review.py): only local ReplayTransport, no live option/credential access/ledger, no retries. Stops on error, non-ok or critical. Zero idea skips Validation. Records input/context/prompt/schema hashes, mock attempts, elapsed local time, unknown provider tokens/latency/billing explicitly, actual external calls=0. Mock text is artificial technical scaffolding, not recommended ideas/partner claims. Output file must be new.

## Verification (dev / self_check, not independent Evals)

| Partner | Rank | Strict | Documented | Mock stages | Mock verdict |
|---|---:|---:|---:|---|---|
| FUTURO / COL-0442 | 97.95918 | 5 | 8 | Ideation + Validation | revise |
| Смена / COL-0472 | 97.95918 | 6 | 14 | Ideation + Validation | revise |
| Барн / COL-0787 | 97.95918 | 5 | 10 | Ideation + Validation | revise |

3/3 contexts, 6/6 scripted mock stages guarded. 0 actual LLM calls, newly incurred LLM cost 0 ₽; prior estimates D88–D91 6.5629 ₽ remain unchanged, actual billing unknown. All three mock verdicts are fixtures, not assessments of generated business ideas. [Metadata readback](offline-summary.json) contains no real unvalidated D91 draft, no mock business text.

**278/278 tests PASS:** 36 new D93 + 101 D88–D91 + 52 AI-04 baseline + 77 AI-02 + 12 TOP-K. Tests: schema artifact equality, pinned and deterministic selection/context, wrong/out-of-scope/duplicate aliases and kind, bilateral evidence, resources and synthetic origin, missing fields, no arbitrary refs in issues, exact finding links, material unknown/unavailable, critical/unsupported/fabricated consent/constraint, chain cross-pair/tampering, zero idea, malformed/oversize, technical containment of prompt-injection fixture, live CLI disallowed/no overwrite, stop/no retry, mock orchestration. Regression outputs that mention costs/models from previous tests are simulated provider replies with temporary ledgers. No new provider call.

Run from repo root on Windows (already prepared .venv):
```powershell
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d93-dev-v0.1/offline_review.py --mock --output "$HOME/collaborator-d93-mock.json"
.\.venv\Scripts\python.exe -m unittest discover -s Collaborator/04-ai/ideation-baseline/d93-dev-v0.1 -q
.\.venv\Scripts\python.exe -m unittest discover -s Collaborator/04-ai/ideation-baseline/d87-review-v0.1 -q
.\.venv\Scripts\python.exe -m unittest discover -s Collaborator/04-ai/ideation-baseline/v0.1.0 -q
.\.venv\Scripts\python.exe -m unittest discover -s Collaborator/04-ai/contracts/v0.2.0 -q
.\.venv\Scripts\python.exe -m unittest discover -s Collaborator/04-ai/matching-baseline/top-k-dev-v0.1 -q
```
Commands executed here with Python 3.12.16 / jsonschema 4.26.0 on Linux; matching Windows checkout support uses inherited pinned-text CRLF normalization, Windows commands not run here.

## Limitations / next Human Gate

The guards establish structural provenance, not semantic truth of free text, true availability or commercial attractiveness. The mock injection case tests containment (no action), not LLM resistance. Qwen4 alias remains target only; real semantic output, prompt compatibility, latency, tokens, actual billing and independent Evals NOT EVALUATED. No AI-02 real-chain demo implied by this experiment; existing baseline remains unchanged. Prior scores are experimental, 0 confirmed eligibility. No live D93 runner or lease yet. After owner review of offline adapter, propose a new bounded live protocol (TOP-3, at most 6 calls, no automatic retries, updated tariff/reservation, strict stops, separate new ledger and authorization); then implement live transport using existing Yandex infrastructure and run locally only with approval. Do not rerun D88–D91 or copy the quarantined D91 draft. MS-04 REVIEW, MS-05 not begun, AI-04 REVIEW, AI-05 unchanged.

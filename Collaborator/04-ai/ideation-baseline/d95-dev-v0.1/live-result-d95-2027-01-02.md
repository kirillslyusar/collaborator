# D95 — live COMPLETED_WITH_PAIR_REJECTIONS

02.01.2027 · [#4](https://github.com/kirillslyusar/collaborator/issues/4) / [#8](https://github.com/kirillslyusar/collaborator/issues/8). Owner-supplied report `collaborator-d95-review.json`, SHA-256 `a3e5753c23183fa945ca4ddeaff4ec8cbb1830c8478bef6b9166046e134242da`, run ID `61172680-5baa-420e-a534-902571672f43`. Metadata and aggregate findings only; no raw generated proposals or private report copied.

## Observed outcome

Hybrid-dev only, Qwen4 alias-unpinned, all three D92 TOP-3 partners rank 97.95918, 6/6 reserved live attempts (3 Ideation / 3 Validation), provider completed all 6, all usage known, no global stop, no retries, actual billing null.

| Partner | Ideation | Concept bytes | Validation wire bytes | Validation | Usage estimate ₽ |
|---|---|---:|---:|---|---:|
| FUTURO COL-0442 | OK | 6567 | 23748 | PAIR_TECHNICAL_REJECTED / OUTPUT_MALFORMED_JSON | 2.3752 |
| Смена COL-0472 | OK | 6736 | 28533 | OK / revise | 2.8469 |
| Барн COL-0787 | OK | 5654 | 23810 | OK / revise | 2.3818 |

3/3 Ideation bodies accepted by technical guards; 2/3 Validation bodies accepted by technical guards, both revise; 0 pass, 0 verified proposals, 0 product acceptances. FUTURO draft is technically assembled but has no Validation verdict; do not treat as validated. No raw model response for the malformed JSON, so cause not conclusively determined: provider status completed, output 2782 tokens including 1673 reasoning, below configured 6000. No evidence of token-cap truncation. No scope/evidence/material-unknown bypass.

Two concepts exceeded old 6000-byte cap and proceeded to Validation, all actual Validation wire sizes <=40000, all retained bodies <=24000. Pair isolation worked: first local technical failure did not stop remaining two pairs. This confirms observed live behavior for this small dev sample, not independent model quality or real AI-02 readiness.

## Economics

23,431 input + 17,536 output tokens (10,827 reasoning included in output); summed call latency 59.85 s, not end-to-end wall time. Per-stage cost Ideation 3.0847 ₽ / Validation 4.5192 ₽. Total new estimate **7.6039 ₽**, combined D88–D95 **15.3450 ₽**, against agreed estimated combined target 50 ₽. Average new per attempted pair 2.5346 ₽. Historical 0.10/0.30 ₽ per 1000 tokens, local confirmation flag true; actual invoice not verified and no provider hard cap. Zero new external calls in readback.

| Attempt | Component | Input | Output | Estimated ₽ | Latency s |
|---|---|---:|---:|---:|---:|
| 1 | Ideation FUTURO | 3026 | 2768 | 1.1330 | 8.98 |
| 2 | Validation FUTURO | 4076 | 2782 | 1.2422 | 9.54 |
| 3 | Ideation Смена | 3963 | 2305 | 1.0878 | 7.97 |
| 4 | Validation Смена | 5027 | 4188 | 1.7591 | 13.86 |
| 5 | Ideation Барн | 3224 | 1805 | 0.8639 | 6.49 |
| 6 | Validation Барн | 4115 | 3688 | 1.5179 | 13.02 |

## Readback and limitations

Recomputed frozen preflight and matched owner authorization, model, pair order, ranks, context/prompt/schema digests, all three Ideation input hashes, actual recorded body and concept sizes, token reserves and usage arithmetic. Rechecked stored 3 Ideation and 2 Validation bodies with D95 scope/evidence/bilateral/availability and critical guards; no guard failure on those bodies. Validation input hashes present but exact semantic DTO ordering cannot be independently reconstructed from assembled stored bodies; raw responses absent. Report consistency is not independent verification of provider or invoice.

Business HYPOTHESIS: all three proposals share the event / sensory perfume session pattern, with different positioning. Concrete but limited differentiation; in two technically valid Validation outputs, unknown partner availability, budget/conditions, safety, new unapproved taxonomy codes, and multilingual artifacts are flagged. A high Rank Score and synthetic preferences do not establish real readiness or audience demand. No product verdict from owner yet.

## Next (PROPOSED)

Review Смена and Барн as dev drafts with explicit revise verdict, not publishable matches. FUTURO can be discussed separately as unvalidated, not exported as checked. After owner review, transfer eligible proposal drafts and their revise/unknown status to Matching Evaluation. Track format robustness, linguistic quality, idea diversity and per-stage economics in AI-05 without expanding scope; do not change Qwen4, guards, scores, profiles or contracts now. D88–D95 consumed, no rerun/reset; new paid experiments require separate approval. MS-04 REVIEW, MS-05 not accepted, AI-04 REVIEW, Issues open.

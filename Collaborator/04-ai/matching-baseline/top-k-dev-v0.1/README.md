# D92 — TOP-K shortlist from ranked partners (dev-only)

02.01.2027 · owner AGREED product priority: inexpensive deterministic matching over network, LLM generation only for 3–5 highest-scoring partners. Owner liked the business idea in D91 local unvalidated draft and reported no missing content. This is one qualitative product signal only, not acceptance of D91 technical result, Validation, scoring quality, or full MS-04. No business draft text copied into repository or Sheets. [D91 stop](../../ideation-baseline/d87-review-v0.1/live-result-d91-2027-01-02.md), [#8](https://github.com/kirillslyusar/collaborator/issues/8), [#4](https://github.com/kirillslyusar/collaborator/issues/4).

## Scope and policy
- AI-03 calculates rankings with existing rules (D84–D87); select TOP-K after score and applicable blocks. No LLM per pair, no score changes. AI-04 only later proposes concrete idea and validates separately. AI-05 independent quality evaluation remains in scope.
- Offline dev projection of pinned D87 expanded+EXP sensitivity only, synthetic goals/formats, expert hypotheses, no production or AI-02 exchange. Source score exact, no probability. MS-05 not started; MS-04 Human Gate remains open.
- K=3 default dev parameter, K=4/5 supported. Sort exact rank descending and stable project ID for ties (existing D85 rule); flag cutoff ties, do not silently grow paid shortlist. No numeric rank/null, known blocked pair or unavailable/zero functional score excluded; don't fill quota with unknowns or infer eligibility. Unknown readiness remains conditional; confirmed eligible false for all selected. All rows generation_allowed=false; nothing sent to LLM. Real eligibility/production admission and empiric thresholds OPEN.
- One partner once, select existing best coherent scenario, don't recalculate or blend scenario scores. Exact ranking/functional values copied, not invented. Rank/order not changed. No default diversity rule (could compare later if top K homogeneous); first four currently cultural venues with same relation, so coverage vs diversity is an open hypothesis.

## Reproducible result
[TOP-3](top3.json) and [TOP-5](top5.json), pinned source [D87 sensitivity](../ms03-functional-separation-dev-v0.1/expanded_exp.json), names from pinned projects.csv. 18 candidates, 17 numerical, 1 no rank, 0 confirmed readiness. 3 projects tied at 97.95918. Botanic Garden EXP-004 is experimental only. All selection conditional.

```text
python Collaborator/04-ai/matching-baseline/top-k-dev-v0.1/select_top_k.py --k 3
python Collaborator/04-ai/matching-baseline/top-k-dev-v0.1/select_top_k.py --k 5
```

12/12 deterministic offline tests PASS: pinned blob checks, exact top3/5, input order invariant, no generation/real admission, null/blocked/zero functional excluded, no padding, duplicate or inconsistent ranks fail closed, cutoff tie flag, bounds. Repeated outputs byte-identical to saved JSON. 0 external LLM calls. Not full baseline regression or independent Evals.

## Economics and next gate (PROPOSED)
If one Ideation + one Validation per partner, 18 eligible pairs would require up to 36 paid calls vs K=3 up to 6 (83.3% fewer), K=5 up to 10 (72.2% fewer). This is call-count illustration, not actual spend/latency forecast; zero idea needs no Validation, additional retries not approved. Costs depend on token usage/tariffs. Matching remains deterministic code; cache by profile/intent/rule versions and later index only if scale requires — not implemented.

Next step: review shortlist and simplify AI-04 transport around semantic output only, short references from closed choices and business warnings as text without arbitrary technical IDs. Deterministic evidence links, preserved unknowns and final guard, separate Validation. Freeze offline positive/negative tests, evaluate product merit, then agree a new bounded live test explicitly (no D88–D91 retries, no new paid calls until approved). Model change/Structured Outputs not approved. Keep selection separate from live adapter; no speculative architecture changes or production writes, no scope expansion. Owner accepted only business hypothesis and TOP-K principle, not a full MS-04/MS-05/AI-04 acceptance.

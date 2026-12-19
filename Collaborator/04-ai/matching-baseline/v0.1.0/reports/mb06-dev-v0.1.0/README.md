# MB-06 — developer replay / real-data readiness

19.12.2026 · Issue #3 · input/runtime snapshot: commit 447853538b413daeaea938c7989185af2618c4e7. D64–D69 unchanged; MB-R01–R04 accepted by owner (D70). MB-06.1 developer replay REVIEW; MB-06.2 real run BLOCKED. This is operational self_check/dev, NOT independent Evals, NOT owner acceptance of AI-03, NOT a product recommendation run.

## Criteria fixed for this replay

Replay existing 30 MB-04 vectors through current AI-02 request→eligibility→scoring→response, validate each valid exchange; check exact relevant expected output or mark limits of the vector (e.g. matrix-only format without rule). Invalid IDs/gates must reject, unknown must not become score 0, hard violation must not rank, every output fact ref must have checked supporting evidence. No actual user actions/real data mutation; no changing D67–D69 weights, rule assumptions or tests to fit results. No real run without verified current accepted profile/version and usable Claims. No independent benchmark: Q17 OPEN.

## Checks and result

- Python 3.12: `python -m unittest -q` from baseline directory: 60 test methods PASS (59 existing + 1 replay method, 30 subcases). 77/77 AI-02 contract tests PASS; `python validate_config.py`: PASS, original 10/10 and scoring-config corruption 10/10 (within unittest).
- 30/30 replay outcomes as explicitly adapted, no skipped vector: 17 ok (16 ranked synthetic candidates including known score 0, 1 confirmed exclusion with empty valid result), 9 needs_input without rank, 4 invalid requests rejected.
- Important limitation: I4, I5, I6 verify matrix lookup only; their requested format has no functional rule, so actual end-to-end inference is unknown/needs_input, not the matrix numeric score. E1/E2/E3 reject invalid request at AI-02 boundary; E4 uses unapproved synthetic gate rather than legacy available boolean. U1 checks analogous known/unknown direction; the exact numeric primitive remains tested by test_scoring. F5/F6 preserve all rules as HYPOTHESIS; fixture hypothesis flag describes conditional unresolved status, not rule provenance.
- Real matching launches/scores: 0; NOT EVALUATED. No independent Evals or LLM calls.

Artifacts:
- [dev-e2e-results.csv](dev-e2e-results.csv) — actual case-level replay.
- [readiness-summary.json](readiness-summary.json) — counts, blockers, input/config hashes, code-shape components and format coverage.
- [profile-readiness.csv](profile-readiness.csv) — status and blockers per 19 legacy profiles.
- [pair-code-shape.csv](pair-code-shape.csv) — all 171 unique real-profile pairs, exact code co-occurrence only, no ranks or fabricated facts. Every matching_status BLOCKED_UNMAPPED.

Reproduce from baseline directory: `python mb06_readiness.py <new_output_dir>` and `python -m unittest -q`; from ../../contracts/v0.2.0: `python -m unittest -q`.

## Real-data gate

19 owner-accepted profiles (7 QA PASS, 12 NEEDS_REVIEW); 150 attributes/evidence, 145 included in structural code inventory, 5 inactive. All 150 availability not_confirmed. Legacy evidence official_verified 137 / partner_verified 10 / unverified 2 / historical_report 1. Under accepted AI-02 legacy mapping, legacy labels are NOT usable Claim verification, and profile QA is NOT per-claim QA. CSV has no accepted current snapshot/gate/version/date/equivalence linkage, per-claim QA/knowledge/nature/current verification metadata, explicit evidence relation. Stage 3 QA reports are not full atomic versioned review records. Do not assign PASS, current, supports, approved or confirmed availability on inference. From supplied CSV metadata, zero complete contract-ready profiles/claims established; this does **not** establish that there are no useful real profiles or facts.

Next requires the separate previously deferred QA/version mapping work: identify actual accepted version and review provenance, establish per-claim verification/current/QA and evidence relation (or preserve UNKNOWN), construct contract-valid real contexts using only admitted facts. No new owner approval/date/snapshot manufactured. User should decide whether to undertake this data-readiness step in existing scope or defer proof-based real Matching; do not close Issue #3 based on this inventory.

## Real structural code inventory — NOT a ranking

Exact canonical code co-occurrence under legacy structural inclusion criteria and checked legacy evidence labels only. Both directions enumerated for each unique pair; no condition evaluation, no source re-verification, no availability, no risk resolution, no claim eligibility. All 34 rules remain hypotheses. Functionality code edge means at least one COMPLEMENTS/ENABLES endpoint pair exists in different projects; semantic edge means SEMANTIC_RELATED; substitute edge is only potential substitute signal.

- 171 unique pairs (342 possible directions). 93 functional code pairs (54.4%); 21 semantic code pairs; 107 functional or semantic code pairs (62.6%); 3 substitute code pairs (may overlap).
- Functional code graph: one connected component of 19, no structurally isolated profiles. These are graph properties of current **code inventory**, not proof of collaboration potential after checks, and not real matching or product metrics.
- 14/30 formats have at least one functional rule; 0/5 media & marketing formats. Thus a declared media-only intention currently cannot be supported by an eligible media functional scenario solely through these rules. 480 matrix cells don't guarantee 30 formats are reachable. This matters for D66 priority of format. PROPOSED: review/extend only substantiated missing rule coverage or discuss separate admissible format resolver; don't fabricate scenarios or automatically add weights. This is a product/coverage gap, not a matrix arithmetic failure. Needs owner decision before changing rules.

Q03 OPEN (efficacy, noncompetition soft numeric policy, functional primacy and format coverage). Q17 OPEN (independent Evals). No data, contracts, scoring config or runtime code changed in MB-06.

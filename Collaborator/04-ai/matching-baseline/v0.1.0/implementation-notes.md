# MB-05.1–05.4 — offline pipeline (REVIEW)

Issue #3 · D64–D69 · AI-02 v0.2.0 · 19.12.2026. Technical implementation, not owner acceptance or independent Evals.

## Entry point and boundaries

`matching_engine.match(request)` accepts an existing matching request envelope. No caller-supplied scores, availability booleans or pair records. It returns **local diagnostics**, not an AI-02 response (MB-05.6). Invalid requests raise the existing validator's errors. The adapter imports the unchanged contract validator, validates shape/context/participant scope/gates/origin, indexes only usable claims and checked supporting evidence. Missing declared requester intent returns needs_input. Claim provenance is validated structurally, not authenticated or externally re-verified. Raw CSV is not silently converted; accepted profile-level status is not a claim QA or current version gate. Real CSV mapping remains blocked on actual metadata. No changes to real data or contract.

- MB-05.1: data_adapter.py, validated snapshot / claim / declaration indexes and admissible evidence.
- MB-05.2: constraints.py, both sides' declarations, hard/soft, clear/violated/unknown, scoped format and resource exclusions. Unknown hard pair constraint blocks ranking; scenario-level violation excludes only that scenario. If an explicit scoped hard constraint exists but no confirmed surviving scenario, return needs_input. Soft checks are retained in diagnostics; numerical policy for noncompetition soft restrictions remains OPEN (MB-05.5), not an invented penalty.
- MB-05.3: relation_resolver.py, exact canonical typed taxonomy codes and versioned rules, correct source/target orientation, separate benefits, hypotheses and scenario condition checks. Unknown rule conditions never become known functional scores; resource availability requires separate verified claim, never inferred from possession. Same endpoints across formats or overlapping attribute bases earn no extra bonus. Alias normalization at source mapping is not implemented; active canonical codes required by AI-02. EQUIVALENT has no configured pairs; no inferred/transitive edges.
- MB-05.4: fit_calculator.py, directional F/I/S/C, goal-format matrix, declared leaf/category formats, selected interests (exact tag/category and supported SEMANTIC_RELATED), supported thematic signals, evidence-based context and preference comparisons, separate applicability and fractional coverage. Exact operational tags aren't treated as thematic. Context/semantic reuse of Intent evidence is suppressed conservatively. No values/behavior scoring. Existing harmonic/risk/rank primitives reused; not a calibrated probability.

## Local structured evidence mapping (PROPOSED, technical review)

No new claim kind, contract field, owner decision or edits to real profiles. Free text stays unknown. For deterministic reviewable comparison of contextual conditions, an existing admissible Claim.value may carry a deliberately narrow object:

```json
{"matching_observation":{"participants":["SYN-A","SYN-B"],"predicate":"condition","subject":"REL-001:gift_set:0","owner":"SYN-A","value":"met"}}
```

The subject in this JSON is illustrative; it must be an actual configured rule/format/index. participants sorted, exact pair; owner for directional propositions, null for symmetric. The normal AI-02 evidence, origin, QA, temporal and taxonomy checks still apply. No creation or approval of such claims in the engine. Conflicting observations yield unknown. Supported mappings:

| Predicate | Existing claim kind | Subject / owner | Values |
|---|---|---|---|
| condition | description | rule_id:format_id:zero-based condition index / source project | met, not_met |
| constraint | description | constraint_id / declaring project | clear, violated |
| direct_competitor, market_overlap | description | empty / null | boolean |
| audience_overlap | audience | empty / null | boolean |
| aesthetic | description | empty / null | full, partial, mismatch |
| organization | activity | empty / null | full, partial, mismatch |
| geography | city | empty / null | full, partial, mismatch |
| audience | audience | empty / null | full, partial, mismatch |
| format_preference, geography_preference, audience_preference | description, city, audience respectively | exact preference payload after prefix / declaring project | full, partial, mismatch (format full requires actual eligible scenario) |

Additionally a verified city Claim.value with exact role "collaboration_location" and location_id (optional country_id) can support a shared explicit collaboration location or declared geographical preference. Raw city strings/unknown role are not used. A verified audience Claim.value with audience_id can support exact audience overlap; non-overlap on incomplete data remains unknown. These representations are technical proposals, exercised only on synthetic fixtures so far; review mapping semantics before real-data runs. Geography preference options requiring parameters use exact location/country ID; no geocoding/guessing. Unrecognized preference/constraint/goal text remains unknown.

Explicit hard constraint syntax: forbidden_formats:<category_or_leaf_id>, excluded_sectors:<exact_code>, resource_unavailable:<resource_code> owned by declarer, direct_competitors (requires verified competitor observation). Other recognized restrictions require scoped clear/violated observation keyed by constraint ID. No assumed absence of restriction. Missing verified data makes unknown, not mismatch. Scenario constraint checks and hypotheses stay in diagnostics. Rule HYPOTHESIS status never promoted even if prerequisites are met. Competition SUBSTITUTES is a signal, not confirmation of direct competition.

## Verification

Python 3.12, local offline developer tests. Commands from this directory:
- `python -m unittest -q`: 34 test methods PASS (29 new pipeline tests plus 5 legacy methods, all 30 dev vectors executed; no skips).
- `python validate_config.py`: PASS, 10/10 negative mutations rejected; 19 profiles, 150 attrs/evidence; source and AI-02 schema SHA unchanged.
- from ../../contracts/v0.2.0: `python -m unittest -q`: 77/77 PASS.

E2 dev vector corrected from silent deduplication to rejection, per unchanged matching.schema.json uniqueItems / validate_exchange duplicate participant check. Existing fixture tests are component checks, not 30 independent end-to-end cases. No real-data ranking, no independent evaluation, no LLM calls. Remaining MB-05.5: rank primitive defensive inputs, noncompetition soft policy, version/config fingerprints, calibration checks; MB-05.6 strict contract response, explanation/CSV, then MB-06 metrics and acceptance. Q03/Q17 OPEN. Issue stays open.

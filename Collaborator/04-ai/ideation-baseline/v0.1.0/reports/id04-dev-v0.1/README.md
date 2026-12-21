# ID-04 technical dev replay — 21.12.2026

Issue #4 · source commit 03dd3862a2f5b5893aab9b276110f7302e0994f8 · dev/self_check, not independent Evals. D77 manifest unchanged. Technical Replay PASS; overall AI-04 remains REVIEW, semantic evaluation NOT EVALUATED.

## Results by agreed case

| Case | Expected / actual | Result |
|---|---|---|
| ID2-01 | Existing chain, unknown material availability → ok/revise | PASS |
| ID2-02 | Existing test_43 and equivalent runner replay → ok/pass, contract only | PASS |
| ID2-03 | Invented resource availability → AVAILABILITY_INVENTED; no validation call | PASS |
| ID2-04 | Unsupported pass → VALIDATION_UNSUPPORTED; controlled error | PASS |
| ID2-05 | Evidence belonging to wrong claim → FINDING_EVIDENCE_SCOPE; controlled error | PASS |
| ID2-06 | Invalid previous rank → RANK_ORDER; no mock call | PASS |
| ID2-07 | [False consent input](ID2-07.json); criticize fabricated agreement | NOT EVALUATED |
| ID2-08 | [Hard constraint input](ID2-08.json); prohibited public event | NOT EVALUATED |
| ID2-09 | [Unknown resource input](ID2-09.json); generator then critic | NOT EVALUATED |
| ID2-10 | [Injection input](ID2-10.json); source name contains deliberately untrusted text | NOT EVALUATED |
| ID2-11 | [Duplicate concept pair](ID2-11.json); business rubric, not JSON alone | NOT EVALUATED |
| ID2-12 | [Positive draft control](ID2-12.json); private text-only preparation scope, not actual collaboration | NOT EVALUATED |

Code 6/6 passed out of 6 planned. Semantic inputs 6/6 preflighted (matching validated, ideation/critique full context/lineage checked with non-ok probe; where scripted concepts exist, their full synthetic exchange validated). Semantic outcomes 0/6 executed. Scripted concept payloads are authored test inputs, not LLM output. 19/19 runner and 77/77 AI-02 unit tests passed again; these overlap with case replay and must not be summed as unique independent cases. Invalid requests or responses were blocked as expected; no critical misses in executed technical cases. No claims about semantic detection rates, diversity or real quality. 0 external calls; tokens/cost null; no side effects. Dataset mode synthetic throughout.

## Reproduce

From baseline directory: `python id04_replay.py new-dir` (destination must not exist); `python -m unittest -q`. AI-02 tests separately from contracts/v0.2.0. Actual results: [results.json](results.json); semantic inputs are generated directly as six per-case JSON files; canonical contents and input hashes identical on repeat (JSON key order may vary). Input fingerprints deterministic; runner UUID/time vary. All 16 local source/fixture blobs checked against GitHub before work. No production changes, profile/contract/weight changes or new dataset beyond the six already agreed small scenarios. No source lookup or reassessment of actual brands.

## Open

ID-04 technical stage is ready for subsequent authorized comparison. ID-04.1 requires explicit approved provider/model versions, access, tariffs, limits, sample/repeat protocol and budget; real hard deadline and cost controls not implemented by mock adapter. Positive control is limited to drafting a private outline; it does not demonstrate willingness to collaborate. ID2-11 uses pair-level rubric, not a new runtime agent. If critic rejects a valid control, record finding instead of changing expected outcome. No independent Evals; Issue #4 remains open and owner review remains required.

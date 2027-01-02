# MS-03 — Pure Sense: D85 experimental calculation

Status: dev/self_check, REVIEW; not independent evaluation, factual probability, current availability, real eligibility or production recommendations. MS-02 inputs frozen before calculating (commit 0acdfb3ec0266289cd6b76eae368ab7dc824fe96). [Issue #8](https://github.com/kirillslyusar/collaborator/issues/8). 19 identities and 25 previously scoped claims; 125 claims not admitted in historic projection. No new verification of web sources; 12 profile NEEDS_REVIEW statuses preserved; admitted atomic claims PASS and D52 gate. Source SHA and evidence refs captured in result. All goals/formats synthetic; direct-competitor preference inherited as synthetic hard constraint, actual competition unknown; conditional potential ranking is not permission to recommend or match. 0 confirmed eligible. Separate synthetic negative control excludes explicit hard prohibition without attributing competition to a real brand.

## Results

| Position* | Partner | F A/B | I A/B | Potential rank score | Rules |
|---:|---|---|---|---:|---|
| 1 | Fiancé | 100/100 | 100/100 | 100,00 | REL-006 |
| 2 | Viamore | 100/100 | 100/90 | 97,96 | REL-006, REL-021 |
| 3 | FUTURO | 100/100 | 90/100 | 97,96 | REL-010 |
| 4 | Центр современной культуры Смена | 100/100 | 90/100 | 97,96 | REL-010, REL-024 |
| 5 | Барн | 100/100 | 90/100 | 97,96 | REL-010 |
| 6 | ПиранезиЛаб | 100/100 | 40/100 | 86,36 | REL-002 |
| 7 | Community print | 100/100 | 40/100 | 86,36 | REL-002 |
| 8 | Девятнадцать | 100/100 | 90/30 | 82,29 | REL-010 |
| — | Dixon Cosmetics | — | — | — | no admitted functional rule |
| — | Самосвет | — | — | — | no admitted functional rule |
| — | La Corvette | — | — | — | no admitted functional rule |
| — | Unicorns Out | — | — | — | no admitted functional rule |
| — | НЕЗРИМАЯ ОПОРА (бывш. UNNA parfum) | — | — | — | no admitted functional rule |
| — | I trust nature | — | — | — | no admitted functional rule |
| — | Beauty Minimalist | — | — | — | no admitted functional rule |
| — | Bro Cosmetics | — | — | — | no admitted functional rule |
| — | 22\|11 Cosmetics | — | — | — | no admitted functional rule |
| — | Botanic Garden | — | — | — | no admitted functional rule |

*Equal scores sorted by project_id; order is technical, not greater business value. 8 ranked, 10 unranked, 10 scenarios; 8/18 limited coverage (44.4%). All ranked scenario functional scores happen to be 100/100 because all matched rules specify direct potential on both sides. Rank differences driven by synthetic intents; four ties at 97.96, two at 86.36. This is a material limitation, not evidence of precision or a reason to add arbitrary weights. No real competitor exclusion established. 22|11 is semantic-only; Незримая опора shares product code without proof of competition; neither receives a fabricated low score. No unsupported additional alternatives are generated. Viamore and Смена each have two distinct scored scenarios.

## Reproduction and checks

From the repo root:
```sh
cd Collaborator/04-ai/matching-baseline
python ms02-dev-v0.1/calculate_dev.py --request v0.1.0/reports/mb06-pure-sense-2026-12-20/request.json --overlay ms02-dev-v0.1/intent-overlay.json --relations ms02-dev-v0.1/attribute-relations.json --old-relations v0.1.0/attribute-relations.json --dictionaries v0.1.0/dictionaries.json --matrix v0.1.0/goal-format-matrix.json --projects ../../02-research/data/structured-profiles/projects.csv --output /tmp/ms03-result.json
```

Executed Python 3.12.16 twice, byte-identical results; in-script assertions checked 18 unique pairs, 19 overlay identities, label/code validity, distinct declarations, matrix 16×30, 34 unchanged base rule bodies, 26 scored extensions, source Git blob SHAs, scoped real claims/evidence/owner gate, direct/category format match, explicit mismatch, missing data, harmonic mean, 0/unknown/hard prohibition states. The first run rejected profile NEEDS_REVIEW; corrected checker to allow historic D52-approved limited projection with only LEGACY_QA_NEEDS_REVIEW warning, not general admission of unverified claims. Existing full contract/regression suite not rerun; actual baseline untouched; new production code not implemented. No paid LLM. See [result](result.json), [calculator](calculate_dev.py). Product review MS-04 required before MS-05.

## Owner review delivery

Existing [Matching Evaluation](https://docs.google.com/spreadsheets/d/1P3NmxOJvVDICTOMneTxogFLL-m8Sfvpjh3NW33PiwNk/edit#gid=1454868509): B23:AH41, 18 pair rows + separate synthetic negative control, headers AF6:AH6 for partner description, independently scored alternative, RU synthetic goal/format labels. Original B7:AE22 owner values unchanged; other tabs not edited/unhidden. All 19 new rows (33 cells each) read back with zero value mismatches. Dropdown for ranked partners contains only supported scenario choices and «Никакая» (one or two; never fabricate a third). Semantic/Context numeric columns and old coverage/compatibility left blank by design. Format/metadata readback done; native visual rendering not inspected. MS-04 awaits owner decision. No payment or live LLM calls.

# MS-03 expanded discovery — 2027-01-02

Status: PROPOSED / dev sensitivity, owner authorized experiment only. No AI-02 v0.2.0 contract, real profiles, active rule table or D85 scoring changed. Issue #8 remains open. No paid LLM calls. No source URLs rechecked; stored evidence records and classification statuses only.

## Results

| Variant | Scoring attributes | Ranked pairs / 18 | Scored scenarios |
|---|---:|---:|---:|
| Previous strict reproduced | 25 | 8 | 10 |
| Existing rules, wider admission | 136 | 8 | 10 |
| Wider admission and four proposed rules | 136 | 17 | 21 |

136 = 25 strict + 111 documented. 9 discovery-only pending classification (not scoreable); 5 excluded (2 duplicate, 2 unsupported, 1 historical). No partner consent or operational readiness confirmed (0 eligible). All 150 attributes have linked evidence records; linked does not mean confirmed access. Goals and collaboration formats are synthetic; rank is not a calibrated probability. Identical numbers do not establish a business preference; ranking tie-break is deterministic, not additional evidence.

Four candidates EXP-001–004 are hypotheses, selected from the dev sample, not empirically validated. EXP-002 replaces REL-027 only in the sensitivity run. EXP-001 gift set dominates new recommendations; 8 partners share rank score 97.96. Need owner review of business specificity, diversity and explicit competition preference; not promote these rules to production before independent validation. I trust nature has shared fragrance product code, competition remains unknown. UNNA has no rule: null, not zero. No claim of proven rejection.

## Verification
- Exact original 18-pair ranks, scores and scenario IDs reproduced.
- Two independent runs of the same script on identical inputs produced byte-identical full JSON.
- Assertions for missing evidence, unverified evidence, pending classification, deprecated taxonomy, unaccepted profile and unknown-vs-zero rank passed.
- Hypothetical confirmed-hard-competition policy is documented only, not an executable hard gate test in this experiment.
- Spreadsheet readback: 18 rows, 40 columns, 0 cell differences; existing rows retained. [Matching Evaluation rows 42–59](https://docs.google.com/spreadsheets/d/1P3NmxOJvVDICTOMneTxogFLL-m8Sfvpjh3NW33PiwNk/edit#gid=1454868509&range=A42:AN59). Visual layout not manually inspected.
- No production engine test suite run for this isolated dev script; production files unchanged.

## Reproducibility
All inputs are pinned to commit `11c96a6d9828c0083dfc0a5d71dadb863fcc4006` and validated against exact Git blob hashes in calculate_expanded.py. Copy these paths into a scratch directory using the names on the left (do not change originals):
- `attributes.csv` ← `Collaborator/02-research/data/structured-profiles/attributes.csv`
- `evidence.csv` ← `Collaborator/02-research/data/structured-profiles/evidence.csv`
- `taxonomy.csv` ← `Collaborator/02-research/data/structured-profiles/taxonomy.csv`
- `projects.csv` ← `Collaborator/02-research/data/structured-profiles/projects.csv`
- `request.json` ← `Collaborator/04-ai/matching-baseline/v0.1.0/reports/mb06-pure-sense-2026-12-20/request.json`
- `prior-result.json` ← `Collaborator/04-ai/matching-baseline/ms02-dev-v0.1/result.json`
- `intent-overlay.json` ← `Collaborator/04-ai/matching-baseline/ms02-dev-v0.1/intent-overlay.json`
- `relations.json` ← `Collaborator/04-ai/matching-baseline/ms02-dev-v0.1/attribute-relations.json`
- `matrix.json` ← `Collaborator/04-ai/matching-baseline/v0.1.0/goal-format-matrix.json`
- `dictionaries.json` ← `Collaborator/04-ai/matching-baseline/v0.1.0/dictionaries.json`
- `candidate-rules.json` ← `Collaborator/04-ai/matching-baseline/ms03-expanded-dev-v0.1/candidate-rules.json`
- `experiment-policy.json` ← `Collaborator/04-ai/matching-baseline/ms03-expanded-dev-v0.1/experiment-policy.json`

Run `python calculate_expanded.py --inputs /path/to/input --output /path/to/result.json`. Committed compact JSON files contain the full admission decisions, summary and each of the three variant objects. They are split from the full result by keys admission, variants and remaining metadata. All artefacts in this directory are isolated, not AI-02 runtime exchanges.

## Owner review / next proposed decision
Review rows 42–59, especially EXP-001 recommendations for Dixon, I trust nature, 22|11, Botanic Garden and contrasting Unicorns Out. Decide whether wider source-backed admission can become active policy; review or reject proposed rules separately; assess whether meaningful rank discrimination can be achieved without more Fit dimensions. No Issue closure.

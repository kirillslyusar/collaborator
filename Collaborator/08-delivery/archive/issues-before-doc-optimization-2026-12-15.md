# Исторические описания Issues — до оптимизации

Архив, не действующие требования. Актуальные задачи находятся в GitHub Issues.

# Issue #1: [Sprint 1][AI-01] Подготовить 20 проверенных профилей проектов

https://github.com/kirillslyusar/collaborator/issues/1

## Цель
Подготовить исследовательскую выборку из 20 **проверенных** профилей независимых креативных проектов для офлайн-тестирования AI Collaboration Engine. Число 20 — рабочее предложение для технического спринта, не статистически подтверждённая выборка.

## Источники
- [Исследовательская методология](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-methodology.md) — PROPOSED
- [ICP и сегменты](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/audience-segments.md) — PROPOSED
- [A-01 Research & Enrichment](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/research-agent.md) — PROPOSED
- Skills: [brand-profile-analysis](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/brand-profile-analysis/SKILL.md), [icp-classification](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/icp-classification/SKILL.md)

## Scope
1. Проверить исходные исторические CSV; не считать все записи подтверждёнными.
2. Отобрать разнообразные сегменты и проверить публичные источники, даты, подтверждения по каждому факту.
3. Нормализовать названия/URL/категории; выделить возможные дубли и спорные случаи.
4. Зафиксировать неизвестные поля и предварительную ICP-классификацию отдельно от фактов.
5. Подготовить машиночитаемые fixtures (CSV/JSON) и краткий реестр происхождения данных.

## Acceptance criteria
- [ ] 20 профилей имеют ID, название, категорию, проверенные URL/источники и дату проверки; отсутствие факта отражено как unknown/null.
- [ ] Есть evidence/provenance, спорные совпадения выделены для ревью.
- [ ] Нет придуманной готовности к коллаборации, бюджета, ресурсов или реальных партнёрств.
- [ ] Документированы ограничения качества и метод отбора; нет персональных/секретных данных.
- [ ] Ручная проверка выборки, ссылка на результат и ревью Product Owner.

**Зависимости:** доступность источников; отсутствие достаточных доказательств должно быть явно указано, а не замаскировано.

**Definition of Done:** [AGENTS.md](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/AGENTS.md) · **Статус:** Proposed/Ready for review, не Done.


## Research Agent pilot update — 2026-12-13 (Review required)

- [Pilot report, 5 projects](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-agent-pilot-5-2026-12-13.md)
- [40 evidence-per-claim records](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/research-pilot-5-evidence-2026-12-13.csv): Самосвет, Retable, Tasty Coffee, DO buro, SAMPLE; each row carries URL, date, verification and partner-availability status.
- [Research Agent rules](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-table-agent-guidelines.md) and [taxonomy candidates](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/competency-tag-taxonomy-v02.md) updated with evidence-per-claim and curatorial/art partnership distinctions.
- SAMPLE official site confirms online art sales, auction/curatorial activity, 2025–2026 art/brand collaborations and Cosmoscow 2026 participation; earlier absence-of-collabs hypothesis corrected.
- **Not done:** independent spot QA, full C1–C4, all contacts, scale/revenue, provenance acceptance for 20 profiles. Owner review pending. **Issue stays open.**


## Data readiness priority (D16, 2026-12-13)

**AGREED:** основная цель 20-профильного исследования — **достоверность, полнота, классификация и нормализуемость проектных данных**, а не количество выдуманных потенциальных пар. [Аудит текущих 40 строк / пяти проектов](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data-readiness-audit-2026-12-13.md).

**PROPOSED acceptance additions:** evidence-level locator/fragment + reviewer status + historical/current; измерения coverage по типам полей и `unknown`; таксономия `OTHER`/алиасы/дубли; role-in-collaboration; отдельный scale; проверка негативных примеров; список недостающих признаков для Matching и будущего обучения. Начать с QA текущих 5 и затем проверить разнообразные 20. Без закрытия Issue и без изменения квот/границ MVP.


## Discovery → Screening → Enrichment (D17, 2026-12-13)

**AGREED D17:** сохранить сырую базу 783 записей как широкую историческую основу; глубокое обогащение выполнять после Screening. [Операционная методика и схема-кандидат](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/discovery-screening-enrichment-pipeline.md). [Пробный журнал Lambada, 3 observations](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/lambada-discovery-pilot-2026-12-13.csv): Клеймо — possible existing COL-0234; КОЛЕЧКИ и ЧАСТИЦА — new candidates, без гарантии уникальности. **PROPOSED next acceptance:** независимый screening трёх, реестр источников и crosswalk для устойчивой дедупликации; не переписывать v09. Deep Research/QA 20 профилей продолжается, Issue OPEN.


## Discovery CSV normalization of 783 historical records — 2026-12-13

- [New Discovery-readable CSV, 783 rows / 19 columns](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_discovery_783_v01.csv) derived from immutable [v09 archive](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_unified_v09.csv).
- [Column-by-column data dictionary and method](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/README-discovery-783-v01.md). Format follows the compact Lambada Discovery pilot.
- Verified **783/783** names, catalog sources, source categories, legacy IDs, candidate official websites, old check dates/statuses match original row-by-row; **0** mismatches. **20** partial legacy checks; **763** not individually screened. **No** identity merges or new assertions about official identity, competency, partner interest or scale.
- Changes are non-destructive; owner QA and new source screening still outstanding; Issue remains **OPEN**.


## Unified working registry view — 2026-12-14 (owner review required)

- [Single working project registry (CSV, 786 rows / 35 fields)](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_working_registry_v01.csv)
- [Field dictionary, source/duplicate rules, QA and limitations](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/README-working-registry-v01.md)
- [Updated Discovery → Screening → Enrichment documentation](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/discovery-screening-enrichment-pipeline.md)
- Mapped 783/783 legacy identifiers + names without mismatch. Retained 20 partial enrichments. Added 3 Lambada discovery observations; «Клеймо» possible duplicate of COL-0234, **not merged**. 786 unique *record_id*, **not 786 verified unique identities**.
- v09 and Discovery-783 files left unchanged. Research evidence claims remain separate. Google Sheet of 20 projects not edited/synced; production master designation and stable UID remain OPEN.
- **Pending:** owner review of fields and canonical editing destination; screening/dedupe of the 3 new observations; QA/identity checks for historical pool and 20 detailed profiles. No acceptance or Issue closure implied.


## D18 approved Discovery Registry workflow — 2026-12-14

- **AGREED (Product Owner):** Discovery Registry is a **fast primary-source intake and classification table** (Veter, Lambada, other sources); reduced to **18 fields**. Process **20–30 candidates per owner-nominated source**, show batch screening/dedupe results, **wait for owner selection**, then transfer selected IDs into the existing Research Google Sheet for deep Enrichment.
- [Discovery CSV (786 candidate records × 18 fields)](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_working_registry_v01.csv); [18-field dictionary + batch protocol](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/README-working-registry-v01.md); [Decision D18](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md).
- Validated **786 row IDs unique; 786 source URLs populated (some catalog-level only); 20 IDs cross-checked against live Google Sheet and marked `исследуется`**; one possible duplicate `Клеймо → COL-0234`, not merged.
- No source batch commissioned yet in this workflow. No new Google Sheet transfers made. Legacy CSV retained as read-only evidence pending a lossless deletion audit; no autonomous invitation.
- Pending: owner to name initial source and approve a subsequent screened batch; verify identity; deepen owner-selected profiles; review for Issue acceptance. Issue stays OPEN.


## First 20 Veter Discovery screening — 2026-12-14

- [Batch report / 20 candidate review](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/discovery-veter-first20-2026-12-14.md); [updated 18-field CSV](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_working_registry_v01.csv).
- All first 20 are present in Veter's primary catalog and now have individual source URLs rather than only the generic market URL. 14 linked to corroborating official sites and marked preliminary `подходит`; six require identity/currentness review and marked `под вопросом`. Exact-name duplicate check found zero additional identical names; this does not verify unique identity.
- 4 existing Research Google Sheet IDs (COL-0003, 0006, 0007, 0017) retained, **no new Research transfers**. Proposed high discovery priority only for Unicorns Out and Fiancé; not a matching quality finding.
- Integrity: full CSV round-trip / all rows = 786, columns = 18, row-width errors = 0, unique record IDs = 786, individual URLs on 20/20. An intermediate CSV quoting issue was detected and corrected by rebuilding from verified prior commit; final readback passed.
- Needs Product Owner review/selection for deep Research; Issue remains OPEN.


## Approved transfer of Veter projects to Research Registry — 2026-12-14

- Product Owner explicitly authorized transfer of all candidates marked `identity_status=подтверждён` AND `screening_status=подходит` among the initial Veter 20.
- 14 eligible; four IDs already in Research Sheet (COL-0003, COL-0006, COL-0007, COL-0017), so only **10 new pairs of linked rows** added to Google Sheet «Проекты» and «Проверка» (rows 22–31). Existing ID fields U / A reused. Existing «Проверка» source journal preserved by inserting ten rows; its header moved to row 35.
- [Transfer report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-transfer-veter-2026-12-14.md) and [Discovery registry](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_working_registry_v01.csv) updated with ten `research_status=передан` statuses.
- No deep Enrichment, invitation or owner approval was invented. Deep Research remains pending; Issue OPEN.


## D19 Research operational roles + Unicorns Out control pilot — 2026-12-14

- **AGREED D19:** Discovery Agent (20–30 sourcing & screening) → explicit Product Owner selection → Research & Enrichment Agent (in one task: transfer + full verified fields) → Research QA / reviewer → owner acceptance. No separate second request needed to start full Enrichment once owner selected.
- Documents: [D19](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md), [research operating roles and QA](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-operations-roles.md), [Research Sheet Agent guidelines](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-table-agent-guidelines.md), [product A-01 clarified as separate](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/research-agent.md), [brand profile skill](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/brand-profile-analysis/SKILL.md), [ICP Skill D12 (replaces obsolete /100)](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/icp-classification/SKILL.md).
- **Control pilot COL-0005 Unicorns Out:** [research, evidence & QA report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-pilot-unicorns-out-2026-12-14.md). Both existing Google Sheet row 24 cards updated: official Instagram/Telegram/VK linked, contacts, capabilities, audience with historical context, C1–C4 8/8 (coverage 4/4, status preliminary), observed site activity and sources. Financial scale unknown and Network-first priority not evaluated (no pair evaluation). Readback verified, owner fields unchanged. **QA NEEDS_REVIEW**, not independently accepted.
- Discovery record COL-0005 moved to `исследуется`, 9 other newly transferred profiles still await complete Enrichment. No invitation/match.
- **Pending Product Owner review** of pilot output and source methodology; then apply same full workflow to remaining nine. Issue stays OPEN; this document update is not acceptance of 20 verified profiles.


## Research QA Skill — 2026-12-14
- Created dedicated operational [`.agents/skills/research-qa/SKILL.md`](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/research-qa/SKILL.md); **not** a new in-product A-10 agent or autonomous scheduler.
- Checks all single-sheet A:Z field blocks, sources and readback, D12 ICP C1–C4 with P/Q and coverage, D11/D23 financial scale F/G, D22 annotation priority T/U (**no pair search**), and preservation of owner-only V/W/X.
- Defines severity, PASS/NEEDS_REVIEW/BLOCKED, precise issue reporting, correction loop and re-QA, sample report schema and negative scenarios.
- Wired into [Research Operations Roles](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-operations-roles.md), [Research Agent Guidelines](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-table-agent-guidelines.md) and [Brand Profile Analysis](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/brand-profile-analysis/SKILL.md).
- **Remaining:** execute full Research and QA on actual project IDs (29 numeric ICP missing at last check), inspect real sources, verify sheet readback, and get Product Owner acceptance. Do not close issue yet.


## D24 Discovery Registry simplification — 2026-12-14
- Owner requested remove `discovered_at`, `next_action`, clarify `duplicate_of`, `priority` and redesign `research_status` as stage-1 handoff tracking.
- [Working Discovery CSV](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_working_registry_v01.csv): 786 records, **16 columns**; original data/history retained in GitHub commits.
- [Current Discovery contract](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/README-working-registry-v01.md) defines duplicate candidate (match name → verify domain/profile/activity, never auto-merge), trigger on new source or owner's stage-1 refresh, first-stage `research_status` and `priority` distinction.
- Migrated status: 749 not processed, 7 need clarification, 30 transferred to Research (checked against historically existing rows). No owner decisions invented.
- Status labels and qualitative Discovery priority calibration remain PROPOSED pending Product Owner acceptance; do not treat numeric scoring as approved. Deep Research priority remains separate D22.
- No automatic transfer, invitations or changed Google Sheet. Issue remains OPEN pending research and owner QA/acceptance.


## D25 owner approved first-stage statuses and priority — 2026-12-14
- **AGREED:** Five Discovery `research_status` values and qualitative four-level `priority` rubric (see [current README](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/README-working-registry-v01.md)).
- [D25 Decision Log](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md). Workflow docs synced; stage-one priority = priority to undertake **deep Research**, distinct from annotation priority D22.
- **No retrospective bulk rating** performed: the 786 CSV rows retain historical priority values. Re-evaluation happens on actual source rechecking / next Discovery batch. Owner still chooses which IDs to transfer; no auto-merge or auto-transfer.
- Existing 16-column CSV unchanged by this approval. Issue remains open until actual processing and owner acceptance.


## Manual Stage 0 + first 20 Veter Screening — 2026-12-14
- Owner approved manual plan and first 20 projects; source https://veterfest.ru/market (Beauty/Accessories), legacy IDs COL-0001..COL-0020.
- **Stage 0 completed:** existing Research Google Sheet still 0 projects (backup 30), 30 stale `передан в Research` statuses reset to `не обработан` before re-screening; no other IDs changed or deleted.
- **Stage 1 first batch completed:** 20/20 old rows re-screened on current public evidence; 15 `ожидает решения`, 5 `требует уточнения`, priority high 2 / medium 13 / not rated 5; 0 new IDs, 0 moves to Research.
- Added confirmed Pure Sense official URL https://puresense.me/ and corrected Fiancé priority to medium.
- [Stage 0–1 report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/manual-2026-12-14-veter-001-stage1.md), [live Discovery CSV](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_working_registry_v01.csv), [agreed manual plan](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/manual-restart-plan-v01.md).
- **STOP at Human Gate 1** until owner explicitly chooses project IDs. No deep Research or Stage 3 has been executed. Issues remain open pending later stages, QA, owner acceptance.


## Human Gate 1 approved → Stage 2 Research (15 IDs), 2026-12-14
- Owner explicitly approved all **15 confirmed IDs** from Veter Stage 1: COL-0001,0003,0004,0005,0006,0007,0008,0010,0011,0012,0013,0015,0017,0018,0019. Five `требует уточнения` remained excluded.
- Google Sheets Research Registry https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit is now **15 unique rows A:Z**. Live primary sources rechecked; C1–C4 evaluated for each: P numeric 4/4 for 15, 9 scores of 8 and 6 of 7; F/G unknown (no verifiable annual revenues); T/U annotation P1=5, P2=10.
- Stage 2 source-aware QA **self-check** (NOT independent agent): structural readback PASS 15/15; content QA PASS 11 / NEEDS_REVIEW 4 (COL-0006 rebrand to «НЕЗРИМАЯ ОПОРА», COL-0008 sparse evidence, COL-0011 about page open failure, COL-0018 about page open failure). No BLOCKED.
- Verified V/W/X owner fields **blank/unmodified**, no invitation/matches. Discovery `research_status` moved to `передан в Research` only for the 15 IDs after readback. 786 original Discovery IDs preserved.
- [Stage 2 research and QA report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/manual-2026-12-14-veter-001-stage2.md). Report includes individual findings and verified source URLs.
- **STOP at Human Gate 2**: only owner may set Research `Проекты!V=Проверено`; no Stage 3 write. Keep Issue OPEN for owner review, remaining source gaps, later workflow stages and automation.


## D36–D40 — AGREED (2026-12-15)
Провести первый Network Coverage Audit до отбора оставшихся проектов; Discovery Brief направляет отбор до 20 проверенных профилей. MVP dashboard и снимок, QA и owner review.
[Network Intelligence](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/network-intelligence.md).

---

# Issue #2: [Sprint 1][AI-02] Спроектировать JSON-контракты Research, Matching, Ideation, Validation

https://github.com/kirillslyusar/collaborator/issues/2

## Цель
Подготовить **черновые**, машинно-проверяемые JSON Schema/TypeScript contracts для офлайн-прототипа четырёх AI-функций; не утверждать производственную архитектуру.

## Источники
- [Реестр агентов](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agent-registry.md) — PROPOSED
- [Research](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/research-agent.md)
- [Matching](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/matching-agent.md)
- [Ideation](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/ideation-agent.md)
- [Validation](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/validation-agent.md)

## Scope
1. Описать версии входных/выходных схем, обязательные поля, null/unknown, ссылки на источники, предположения и предупреждения.
2. Предусмотреть общий envelope: `run_id`, `status` (ok/needs_input/error), `result`, `evidence`, `assumptions`, `warnings`, версию.
3. Зафиксировать ошибки и негативные сценарии; отсутствие источника не превращать в ноль.
4. Разделить расчёт кандидатов/идей и побочные эффекты (публикация, приглашение, мэтч).
5. Согласовать интерфейсы с будущими fixtures AI-01.

## Acceptance criteria
- [ ] Четыре схемы + примеры валидных и ошибочных payloads.
- [ ] Проверки схем автоматизированы без обращения к реальным API.
- [ ] Модель не может создать мэтч/приглашение/публикацию как побочный эффект контракта.
- [ ] OPEN-решения и предварительные предположения отдельно перечислены.
- [ ] Есть документ по версиям схем и результат проверки.

**Зависимости:** AI-01 для реалистичных примеров; схемы можно подготовить параллельно. **Приёмка:** Product Owner review, не production approval.


## Data contract dependency (D16, 2026-12-13)

Исследовательская схема для Research Agent должна **до** реализации Matching кодировать: отдельные `claim` и `evidence` (включая локатор), `project`, многозначные нормализованные компетенции/теги, ресурсы, управленческие роли, реальные кейсы, коммерческие признаки, первичные измерения масштаба, потребности и `unknown/not_applicable/historical/conflicting`, версии словарей и reviewer labels. Проектный черновик: [аудит](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data-readiness-audit-2026-12-13.md). **PROPOSED:** конкретная JSON Schema и пороги QC, не утвержденная production модель.


## Source/provenance contract extension (D17, 2026-12-13)

**PROPOSED для схемы:** source → immutable observation → identity resolution (с provisional legacy ID и будущим stable UID) → screening review → enriched claims/evidence. Один проект имеет несколько источников; при совпадении имени только `ambiguous`, не автоматический merge. Исходный `source_category` не равен подтвержденному `sector:`. Пример/границы в [pipeline](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/discovery-screening-enrichment-pipeline.md). Нужны валидные/ошибочные payloads и интегрити-тесты; Issue OPEN.


## D20 — owner-verified classification gate (2026-12-14)

**AGREED:** Project Owner marks reviewed/selected projects **«Проверено»** in Research Google Sheet «Проекты»!R; only those current IDs (column U; match «Проверка»!A) are eligible for the next **structured competency/resource/tag/need classification** step. This happens after full Enrichment and QA, *not* automatically on initial Discovery→Research transfer. `Проверено` does not mean `Пригласить`, partner consent or match.

- [Decision D20](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md), [classification taxonomy v0.2](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/competency-tag-taxonomy-v02.md), [research roles](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-operations-roles.md), [Research Agent guidelines](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-table-agent-guidelines.md).
- Google Sheets R2:R1000 validation updated to include `Проверено` without changing existing owner decisions or other options; readback verified.
- Contract implication for AI-02: model explicit owner-gate event/status and per-project `0..N` typed facts with `source_url`, `observed_at`, `evidence_status`, `partner_availability`, `taxonomy_version`, conflict/OTHER workflow, QA status and ID crosswalk. **PROPOSED** schema and storage, **OPEN** automatic sheet trigger; do not infer automatic background watcher from dropdown change.
- No project rows set to `Проверено`, no classification generated, no invitations. Issue remains OPEN.


## D22–D23: Annotation priority and financial scale provenance — 2026-12-14
**AGREED by Product Owner:** Current Research priority is **selection for subsequent competency/tag annotation**, **not pair search or collaboration feasibility**. D11 Network-first pairing retained only for a future separate workflow. New source/evidence column inserted to the right of financial scale.

- [Decision Log D22–D23](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md)
- [Approved annotation-priority methodology](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-annotation-priority-proposal-v01.md): A broad ICP, B evidenced competencies, C additional network diversity, D evidence/data quality. No weights or pairing requirement.
- [Scale S1–S6 methodology](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/scale-classification-methodology.md): only *confirmed annual revenue*, matching entity/year/perimeter and source; no inference from GMV, social metrics, or catalog.
- [Updated single-sheet A:Z contract](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-registry-single-sheet-spec.md) and [Research Agent guidelines](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-table-agent-guidelines.md).
- Google Sheet 30 records, 26 columns; F Scale, **G Scale evidence/source**; T priority for annotation, U rationale; V owner decision, X invitation. Recomputed old pair-based priority: **7 P1, 14 P2, 9 Not evaluated**; none generated from pair scenarios. All 30 scale=Unknown, with explanation in G; no invented annual revenue.
- Verified readback 30 unique COL IDs, source notes in 30/30, correct validation F/T/V, G unconstrained text, owner/invite fields unchanged. Priority P1/P2 in rows based on available historic Research evidence; **not an assertion of full Enrichment/QA acceptance**.
- **OPEN:** data-driven re-evaluation after fuller Research for the nine Discovery-only rows, production evidence/annotation storage and trigger. Issue remains OPEN.


## Mandatory ICP execution gate — 2026-12-14
- Identified **instruction inconsistency**: old `icp-classification` skill wrote text to old M and deleted «Проверка» tab; `brand-profile-analysis` referenced two tabs and paired Network-first priority. These contradicted D21–D23 and allowed 29/30 numeric ICP fields to remain blank.
- **Fixed:** [Research Guidelines §0.3](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-table-agent-guidelines.md) mandates every project complete identity, facts, financial F/G, **ICP P/Q C1–C4/coverage**, annotation priority T/U, data writeback/readback and QA; [ICP skill](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/icp-classification/SKILL.md), [profile skill](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/brand-profile-analysis/SKILL.md), [Research QA](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-operations-roles.md) and [sheet contract](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-registry-single-sheet-spec.md) now agree on A:Z.
- **Acceptance:** for each processed ID, Q has **each C1–C4 with sources and coverage**; P numeric sum 0–8 only if 4/4, otherwise empty and specific N/A in Q; skipped ICP means QA cannot PASS. T/U independent D22, no pairs; V/W/X owner-only.
- **Existing backlog:** 29/30 ICP blank; instructions fixed **but no claim that missing scores have been researched or populated**. Issue remains OPEN until after systematic re-research, readback and owner acceptance.


## D26 — Stage 3 Structured Project Registry and Classification QA (2026-12-14)
**Owner agreed:** linked GitHub data storage for Stage 3, start only on live Research Sheet V=«Проверено», v0.2 taxonomy as extensible pilot base, separate Classification QA, no overall project score/ranking.
**Created**:
- [Stage 3 contract](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/structured-project-registry-stage3.md)
- [GitHub CSV data contract](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/README.md) + six header-only CSV: projects, attributes, collaboration-cases, evidence, taxonomy, taxonomy-proposals
- [Taxonomy governance](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/stage3-taxonomy-governance.md) (OTHER → proposal → QA → owner decision → taxonomy/docs/profile migration)
- [Classification QA Skill](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/classification-qa/SKILL.md); mandatory stage 2 Research QA remains distinct.
- Synced existing v0.1/v0.2 and Research Operations/Guidelines; recorded D26.

**Not done:** no real ID was selected for a Stage 3 classification run, no substantive facts/codes were populated, no actual QA case executed. Current CSV files are schema scaffolding only. Issue remains OPEN until pilot with owner-selected projects, verified sources/readback, owner acceptance. Specific v0.2 codes and production ERD remain PROPOSED.


## D27 — Canonical 3-stage workflow and owner gates (2026-12-14)
- Owner approved prior Stage 3 docs and requested end-to-end review of agents/human gates. [Canonical workflow](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-workflow-human-gates.md) created and referenced from seven relevant instructions/data contracts.
- **Gate 1:** Owner selects Discovery IDs; only these transfer to Stage 2, no automatic move.
- **Stage 2:** Research Agent + Brand Profile Analysis + ICP Classification, then independent-method Research QA; owner-only **Gate 2 V=Проверено**.
- **Stage 3:** Classification Agent operational function + Classification QA on linked GitHub CSV; owner approves proposed taxonomy additions (OTHER → proposal → review → approval → docs/migration); owner final acceptance of research artifact, **no automatic publication or invite**.
- Distinguish **AGREED** flow / linked GitHub storage from **OPEN** implementation of final acceptance flag and auto-trigger on Google Sheet changes. No real profiles classified; Issue remains OPEN pending pilot and owner acceptance.


## D28 preparation — 2026-12-14
- **AGREED:** Stage 3 `projects.csv.owner_review_status` = `Ожидает проверки` / `Принято` / `На доработку`. Only Owner can write the final two values; do not reset on refresh.
- Future full workflow should freshly recheck public primary sources and safely overwrite **research-only fields**, preserve stable IDs, owner V/W/X and evidence history; short report for each stage.
- Added [automation runbook](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-automation-runbook.md), [research orchestrator skill](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/research-orchestrator/SKILL.md), [classification agent skill](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/classification-agent/SKILL.md). Linked Stage 1–3 docs/QA; logged D28.
- **NOT implemented:** no live unattended runner, no event trigger, no full historical reanalysis, no actual Stage 3 profiles/QA run. The owner explicitly requested the new from-scratch review only **later**, so no data rewritten now.
- Keep Issue OPEN pending implemented integration, fixture tests, piloting and owner acceptance.


## Manual restart and Stage 2 clear — 2026-12-14
- Owner requested a **manual three-stage run before automation** and approved clearing Stage 2 Research Registry completely, then reviewing the ordered plan before any actual Stage 1 work.
- **Verified backup of native Google Sheet before deletion:** https://docs.google.com/spreadsheets/d/1oM7LhR00XhctBM4NKqHRLYPVwSd1Wf9cS67gPj1iTJ4/edit — 30 rows, one former V=Проверено (COL-0005).
- **Working native Research Registry:** https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit — cleared A2:Z1000 values, headers A:Z, dropdowns, formatting retained, confirmed **0 records**.
- [Manual restart plan (PROPOSED for owner approval)](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/manual-restart-plan-v01.md): Stage 0 reconciliation of Discovery 30 stale `передан в Research` statuses (current Stage 2 empty), Stage 1 new source and Screening, Gate 1 owner IDs, Stage 2 fresh full Research+QA, Gate 2 owner V, Stage 3 classification+QA, taxonomy gate, Gate 3 owner acceptance; short report per stage.
- **Important:** Discovery CSV still contains 786 historical IDs and 30 stale transfer statuses; it has not yet been reset. Stage 3 header-only files unchanged. No new verification/ICP/classification completed. Do not start or automatically close issue until owner agrees to plan and actual work is accepted.


## Stage 3 — V=Проверено selected five / Classification QA 2026-12-14
- Re-read live Google Sheet `Проекты!A:Z`, selected **exact V=Проверено** for 5 IDs: COL-0003 Самосвет, COL-0005 Unicorns Out, COL-0010 Bro Cosmetics, COL-0012 Pure Sense, COL-0013 Botanic Garden. Ten other Research IDs were not transferred; owner V/W/X untouched.
- Created 5 [project profiles](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv), 43 [attributes](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/attributes.csv), 43 [evidence links](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/evidence.csv), and 6 [taxonomy proposals](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/taxonomy-proposals.csv) kept as `OTHER` pending owner decision.
- **Classification QA self-check PASS 5**: exact owner gate, profile/evidence/attribute relations, IDs and ICP scale passed; partner availability all `not_confirmed`; no unverified historic collaboration cases, no product rating/matching/invitations, taxonomy.csv unchanged.
- Stage 3 [short report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/manual-2026-12-14-veter-001-stage3.md). `owner_review_status=Ожидает проверки` for all 5, awaiting Human Gate 3 and 6 new-code decisions. Independent QA not run; owner acceptance pending. Issue remains OPEN.


## D29 — Stage 2/3 simplification 2026-12-15
- Product Owner requested no financial scale scoring and no scale evidence column. Native Research Sheet copied to [backup](https://docs.google.com/spreadsheets/d/1niNLt5PK4cnn3aRySLAa9RdHAk1soQUhUOTHtHC2_AI/edit), G removed and F cleared for 15 rows, one sheet now A:Y (25 columns), owner decision moved **V → U**, 5 existing owner decisions preserved.
- GitHub Stage 3 `projects.csv`: removed six ICP/scale/source fields; added three readable summaries and code pairs `competency/competency_code`, `resource/resource_code`, `tag/tag_code`. `attributes.csv` remains normalized source with 43 separate kind/code/evidence rows; `evidence.csv` unchanged 43. Four resource code blanks filled with pilot codes; one inconsistent wholesale channel normalized to kind=tag. `taxonomy.csv`: 16 pilot codes. `taxonomy-proposals.csv`: six **product/service** proposals remain historical/pending; ordinary new **tag** values no longer need owner approval after QA (D29).
- Updated current operating specs, workflow, agent skills, taxonomy governance and Decision Log **D29**. [Change report / migration QA](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage2-stage3-schema-simplification-2026-12-15.md).
- Readback/structural QA: 15 Google Sheet rows/25 columns/F empty/5 owner U verified; Stage 3 5 profiles/43 attributes/43 evidence, no orphan IDs or summary label/code mismatches. QA is self-check, not external audit; 5 `owner_review_status=Ожидает проверки`; owner acceptance still pending. Legacy historical decision entries and archival run reports preserved (prior schema explicitly superseded).
- **OPEN:** decide separately whether product/service should stay standalone kinds or be treated as tag namespaces; don't close Issue until owner accepts and requested automation tests are done.


## D30 Stage 3 product/service separate columns — 2026-12-15
- Owner asked to add `product/product_code` and `service/service_code` as separate paired fields **for every profile** (not collapse into tag). Revised [projects.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv) with 21 columns and 5 rows; derived all five kind pairs from normalized `attributes.csv`.
- Reclassified 4 existing `tag` product namespace attributes as `kind=product` keeping attribute_id/evidence_id; preserved existing `OTHER` codes and proposals for specific product/service semantics. No unsupported new codes approved. Adjusted `taxonomy.csv` kinds for `product:cosmetics` and `product:fragrance`.
- **Product evidence: 5/5**. **Service evidence: 3/5** (Unicorns Out, Pure Sense, Botanic Garden). Separate services for `COL-0003` Samocvet and `COL-0010` Bro Cosmetics **not established**, cells left empty to avoid fabrication; investigate on next Research if necessary.
- Updated Stage 3 schema README, contract, classification agent and QA skills, taxonomy governance, workflow, and [Decision Log D30](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md).
- Post-write QA self-check PASS: 5 profiles, 43 attribute/evidence links, no mismatched label/code pairs, owner status unchanged. **No owner acceptance yet; Issues remain open.**


## D31 — Explicit NULL for unknown Stage 3 kind/code pairs
- Owner agreed to literal CSV text `NULL` in **both** fields of each of the five summary pairs `competency/resource/product/service/tag` and matching `*_code` when there are **no verified attribute rows of that kind**. `NULL` is unknown, **not confirmed absence**; `OTHER` remains for a verified fact needing a taxonomy code, with evidence + proposal. ETL must convert exact `NULL` text to real SQL NULL; don't create fictional `attributes.csv` entries and don't change other fields.
- [Live Stage 3 projects.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv) updated precisely 3 pairs: COL-0003 service/service_code, COL-0005 resource/resource_code, COL-0010 service/service_code. All 5 profiles still `owner_review_status=Ожидает проверки`.
- Contract [README](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/README.md), Stage 3 spec, taxonomy governance, Agent and QA Skills, and [decision D31](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md) updated.
- Verified actual CSV readback: 5 projects, 43 attribute/evidence rows, three expected NULL pairs, label/code aggregate equality for all other pairs, valid evidence and OTHER proposal links, owner statuses unchanged. QA **self-check PASS**. Remain OPEN pending final owner acceptance and Issue #6 runner.


## Manual incremental Stage 2 → Stage 3 sync — 2026-12-15
- Owner instructed to process all newly marked Research `Проекты!U=Проверено`. Live read: 11/15 verified, five existing Stage 3 profiles untouched, **six new**: COL-0001 Dixon Cosmetics, COL-0004 La Corvette, COL-0007 I trust nature, COL-0008 Beauty Minimalist, COL-0018 Viamore, COL-0019 Fiancé. Four unverified skipped; owner U/V/W unchanged.
- Added 6 profiles, 45 typed attributes, 45 evidence rows, 5 new pilot `tag` codes and 7 `OTHER` proposals for product/service/resource. Total: 11 profiles, 88 attributes/evidence each, 21 pilot taxonomy codes and 13 proposals; no claimed collaboration cases or matches/invitations.
- Structural Classification QA self-check PASS: exact owner gate 11, label/code summary equality for five kinds, NULL vs OTHER consistency, all 88 attributes linked to evidence, owner_review_status still `Ожидает проверки`. Content gaps: Beauty Minimalist and Viamore had prior Research QA NEEDS_REVIEW; retained caution, no fabricated resources.
- [Stage 3 report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/manual-2026-12-15-stage3-verified-six.md) and [projects.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv). Runbook now documents user command **«Collaborator: Синхронизируй этап 2 → 3»** for incremental new verified IDs. Owner acceptance pending; issue remains OPEN.


## D32 — Stage 3 gap and city re-research, 2026-12-15
- Owner AGREED mandatory **Classification → Gap Analysis (five kinds + city) → targeted Research → re-Classification → semantic/structural QA**; [Decision D32](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md).
- Re-examined all 11 existing profiles. Added 12 evidence-backed new attributes and 12 evidence; totals **11 profiles/100 attributes/100 evidence/25 taxonomy proposals**. Two genuine NULL pairs remain (Dixon/Bro service), because standalone services could not be verified; not invented.
- Added `city_evidence_url` and `city_basis` to all 11 Stage 3 profiles. Filled 6 formerly blank Stage 2 city cells with provenance notes only, owner U/V/W unchanged. **City is now a geographic reference with explicit basis**, not always current headquarters (Dixon = sales city only; Fiancé = historical location). Quality flags preserved rather than asserting false certainty.
- QA readback: all 11 research U=Проверено, all five aggregate kind/code pairs match atomic attributes, all evidence/OTHER linkages intact. **Structural PASS**; semantic status **8 PASS / 3 NEEDS_REVIEW** (Dixon city, Beauty Minimalist old Research QA, Fiancé historical city/team). No owner approvals, invitations, matches.
- Updated classification agent/QA skills, Stage3 CSV contract and research runbook. [Evidence and QA report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage3-gap-city-refresh-2026-12-15.md). Owner acceptance and external confirmation of weaker city facts remain OPEN; issue stays open.


## D33 — Semantic reuse-first shared code registry
- Product Owner AGREED autonomous creation of **pilot codes for all 5 kinds**, but **only after comparing semantic meaning against all current shared `taxonomy.csv` definitions and aliases**, existing proposals and codes created in the same run. Reuse an equivalent code; create new only if none; a translation of Russian label alone is not a uniqueness test. Human Gate on final owner profile acceptance remains.
- Migrated 25 existing `OTHER` attributes: **4 reused existing/current-run equivalent codes, 21 agent-created new pilot codes**, and reconciled 4 existing legacy competency codes into the shared taxonomy. Totals: 11 profiles, 100 attributes/evidence, **46 shared taxonomy codes, 0 OTHER**, 25 historical proposals with agent-derived `qa_status` but `owner_decision` untouched. All `owner_review_status` unchanged.
- Structural readback PASS: all 100 attributes codes exist by `kind+code` in shared taxonomy; unique taxonomy keys, valid evidence links and five kind summary pairs, correct NULL, no presumed partner availability. Not independent semantic audit or production taxonomy approval; preexisting Classification QA 8 PASS / 3 NEEDS_REVIEW unchanged.
- [Migration report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage3-taxonomy-reuse-first-2026-12-15.md) · [taxonomy.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/taxonomy.csv) · [projects.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv) · Decision Log D33. Issue remains OPEN until owner profile acceptance and runner tests.


## D33 semantic taxonomy spot QA — 2026-12-15
- Per owner acceptance of proposed spot check, performed source-grounded **semantic review of 18 codes/groups in 12 cases** over current `taxonomy.csv` and corresponding `attributes.csv`/evidence URLs. [Findings / acceptance recommendations](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage3-semantic-taxonomy-qa-2026-12-15.md): 2 HIGH, 6 MEDIUM, 4 LOW, including resource vs service ambiguity (Botanic Garden), catalog vs partnership resource (Viamore), packaging takeback vs operational activity (Самосвет), narrower-than-actual definition of `product:designer_jewelry`, overly location-specific `resource:soap_factory`, historical team-resource evidence (Fiancé). Verified distinctions to preserve: individual vs B2B fragrance creation, bespoke jewelry design vs size adjustment, generalized cosmetics manufacturing resource.
- **No production taxonomy or meaning changes implemented during audit**; substantive changes are proposals pending owner decision, to avoid breaking 11 existing profile mappings. This was internal semantic consistency review, not new online verification of each source or independent QA. Issues remain OPEN; any accepted fixes require cross-project impact assessment, reaggregation, regression checks and owner final acceptance.


## D34 — semantic QA remediation applied 2026-12-15
- Product Owner approved fixing HIGH/MEDIUM Semantic Taxonomy QA issues. [D34 implementation and regression QA report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage3-semantic-fixes-2026-12-15.md).
- Reclassified Самосвет packaging takeback from service to `tag:sustainability:packaging_takeback`; corrected Beauty Minimalist catalogue code/label to avoid implying formula ownership. Made `product:designer_jewelry` and `resource:soap_factory` generic across brands, clarified tattoo design IP-rights limitations.
- Preserved source and evidence but excluded 3 inaccurate/historical resource signals from **active** Stage 3 profile: COL-0013-A07 Botanic Garden duplicate service, COL-0018-A10 Viamore wholesale catalog, COL-0019-A07 Fiancé historical (2019) jeweler network. Original rows/evidence remain with `excluded_semantic_duplicate`/`historical_unverified`; Stage 3 aggregation and Classification QA now filter these statuses. Deprecated 4 legacy pilot codes (retained for audit), created 2 replacement codes. No partner resource availability inferred.
- Readback structural QA **PASS**: 11 projects, 100 stored/97 active attributes, 100 linked evidence, 48 taxonomy codes; owner U gate remains 11, all 5 summary kind/code pairs match active attributes, all owner_review_status `Ожидает проверки`. Semantic profile quality: **6 PASS / 5 NEEDS_REVIEW**, owner acceptance pending, Issues remain OPEN.


## D36–D40 — AGREED (2026-12-15)
Предусмотреть контракты для snapshot ID, kind/code, evidence, coverage и статусов QA/owner; не вводить продуктовый score.
[Network Intelligence](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/network-intelligence.md).

---

# Issue #3: [Sprint 1][AI-03] Реализовать офлайн Matching baseline

https://github.com/kirillslyusar/collaborator/issues/3

## Цель
Создать тестируемый **офлайн-baseline** ранжирования потенциальных партнёров на проверенных профилях. Не вводить неутверждённую формулу рейтинга пользователя.

## Источники
- [A-03 Matching](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/matching-agent.md) — PROPOSED
- [Методология](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-methodology.md)
- [AI Evaluation](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/ai-evaluation.md)
- [Decision Log](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md): D01 согласован, D04 отложен.

## Scope
1. Использовать только существующие ID профилей и подтверждённые поля.
2. Добавить проверяемый минимальный baseline (фильтры/объяснимые правила); конкретные веса — исследовательский эксперимент, не утверждённый продуктовый скоринг.
3. Вернуть top кандидатов с объяснениями, неизвестными данными, допущениями и версиями.
4. Не создавать реальные мэтчи, приглашения и изменения статусов.
5. Проверить отсутствие данных, несовместимые ограничения, duplicate ID и недоступного кандидата.

## Acceptance criteria
- [ ] Запуск на локальных fixtures без production API.
- [ ] Каждая рекомендация ссылается на существующий профиль.
- [ ] Объяснение основано на проверенных полях.
- [ ] Unit tests на негативные случаи проходят.
- [ ] Зафиксирован baseline и его ограничения.

**Зависимости:** AI-01, AI-02. **Definition of Done:** [AGENTS.md](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/AGENTS.md).


## Исследовательское дополнение D15 — 2026-12-13

**AGREED:** у Research Agent отдельная группа доказанных управленческих компетенций и многомерный масштаб (финансовый S1–S6 / операционный / географический / медийный). Фактическое участие в мероприятии или коллаборации не подтверждает компетенцию организатора. Масштаб используется для проверки ограничений конкретного сценария, не является автоматическим бонусом/фильтром.

**HYPOTHESIS:** схожий масштаб повышает вероятность совместной реализации. **PROPOSED тест:** на одном наборе офлайн fixtures сравнить baseline без Scale Compatibility и объяснения с масштабом; отдельно проверить пары одинакового масштаба без полезных компетенций, S1–S5 с ограниченной серией, неизвестную выручку, известное участие без управленческой роли. Не вводить численные веса без приёмки.

**Источники:** [D15](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md), [taxonomies](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/competency-tag-taxonomy-v02.md), [Matching Agent instruction](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/matching-agent.md). **Приёмка остаётся за Product Owner; Issue OPEN.**


## Offline Matching experiment completed (research scope), 2026-12-13

- [Report — 5 projects / 10 pair hypotheses, A/B Scale Compatibility](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/matching-pilot-5-2026-12-13.md)
- [Evidence-backed candidate fixture](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/matching-pilot-five-pairs-2026-12-13.json)
- [Variant A/B comparison](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/matching-pilot-five-variant-comparison-2026-12-13.json)
- 10 unique candidate pairs: 4 strong hypotheses, 3 require more research, 3 weak. All benefits are hypothetical; no invitations or matches created.
- Scale: 0/10 pairs have verified S-class for both participants, so the similarity hypothesis cannot be confirmed/refuted; B adds explicit missing-data constraints but does not rerank or filter.
- Per-fixture structural validation passed, including 5 rejected negative cases (duplicate, self-pair, unknown ID, missing evidence URL, false real-match status).
- **Not completed toward Issue #3 AC:** executable repo-local baseline implementation, automated unit test suite, expert labels, owner acceptance. Keep issue **OPEN**.


## Matching priority correction (D16, 2026-12-13)

**AGREED:** ранжирование/подбор на 5 проектах не критерий успеха data-readiness пилота. Сохранённые 10 гипотез — иллюстративный архив, **не ground-truth, не данные для обучения**, и не доказательство работоспособности модели. Приоритет до реализации Issue #3: собрать доказательные, нормализованные 20 профилей и согласовать schema + QA по Issue #1/#2. Приемка #3 и реализация baseline остаются отдельной будущей задачей. [Аудит](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data-readiness-audit-2026-12-13.md).


## D36–D40 — AGREED (2026-12-15)
Добавить экспериментальные метрики потенциальной связности, изолированности и взаимодополняемости; не считать их реальными связями.
[Network Intelligence](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/network-intelligence.md).

---

# Issue #4: [Sprint 1][AI-04] Прототип Ideation → Validation без побочных действий

https://github.com/kirillslyusar/collaborator/issues/4

## Цель
Получить из двух проверенных профилей до трёх разных идей сотрудничества и отдельный вердикт Validation & Critic; прототип только для исследовательских прогонов.

## Источники
- [A-04 Ideation](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/ideation-agent.md) — PROPOSED
- [A-05 Validation](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/agents/validation-agent.md) — PROPOSED
- [Skill Ideation](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/collaboration-ideation/SKILL.md)
- [AI Evaluation](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/ai-evaluation.md)

## Scope
1. Принимать профили, цели, ресурсы, ограничения и неопределённости.
2. Генерировать до 3 **отличающихся** концепций с выгодой A/B, вкладом сторон, шагами, рисками, источниками и предположениями.
3. Проверять идеи на фактические ошибки, реалистичность, ограничения и неподтверждённые обещания.
4. Возвращать `pass/revise/reject` с объяснениями, не заменяя человека-модератора.
5. Фиксировать model/prompt version, токены, latency, ошибки и расходы при наличии фактических данных.

## Acceptance criteria
- [ ] Демо на тестовой паре профилей, использующее контракт AI-02.
- [ ] При отсутствии подтверждённого ресурса система не заявляет его как факт.
- [ ] Негативные случаи (недостаток данных, противоречия, prompt injection) обработаны.
- [ ] Ни один прогон не отправляет сообщения, приглашения, публикации или мэтчи.
- [ ] Вывод Validation и ограничения видны в отчёте.

**Зависимости:** AI-01, AI-02, предпочтительно AI-03. Внешние LLM API и затраты — только после разрешённой настройки.


## D36–D40 — AGREED (2026-12-15)
Проверять разнообразие сценариев сотрудничества и покрытие возможностей, не только число идей.
[Network Intelligence](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/network-intelligence.md).

---

# Issue #5: [Sprint 1][AI-05] Подготовить Golden Dataset и AI Evaluation baseline

https://github.com/kirillslyusar/collaborator/issues/5

## Цель
Организовать воспроизводимую офлайн-оценку Research/Matching/Ideation/Validation и обеспечить учёт качества и затрат. Не объявлять подтверждение продуктовой гипотезы по офлайн-метрикам.

## Источники
- [Методология AI Evaluation](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/04-ai/ai-evaluation.md) — PROPOSED
- [Experiment Plan](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/08-delivery/experiment-plan.md) — PROPOSED
- [Skill AI Evaluation](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/ai-evaluation/SKILL.md)

## Scope
1. Создать golden dataset из разнообразных кейсов: позитивные, негативные, спорные, неполные, adversarial.
2. Зафиксировать экспертную рубрику релевантности, взаимной выгоды, оригинальности, реализуемости, соответствия ресурсам, фактологичности.
3. Описать процедуру ручной разметки, расхождений и baseline.
4. Создать шаблон прогона с versioned results: вход, выход, модель/prompt, ошибки, latency, tokens, cost (если известна).
5. Разделить offline metrics и реальные outcome: взаимный интерес, приглашение, мэтч, начало совместной работы.

## Acceptance criteria
- [ ] Есть набор тестовых кейсов и правила их ревизии.
- [ ] Для каждой экспертной оценки видны основания и версия.
- [ ] Повторный запуск сохраняет идентификаторы кейсов и сопоставимую структуру результатов.
- [ ] Нет вымышленных порогов go/no-go, вероятностей и статистической значимости.
- [ ] Есть отдельная фиксация неизвестных данных и регрессий.

**Зависимости:** AI-01 и AI-02; можно подготовить шаблон до готовности реализации. Review с Product Owner.


## D36–D40 — AGREED (2026-12-15)
Добавить метрики покрытия, концентрации, динамики и качества сети; реальные outcome отдельно.
[Network Intelligence](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/network-intelligence.md).

---

# Issue #6: [Research Automation] Orchestrator 1→2→3: повторный анализ, безопасная перезапись, Human Gates и отчёты

https://github.com/kirillslyusar/collaborator/issues/6

## Цель
Реализовать исполняемый автоматизированный цикл Discovery → Research → Structured Project Registry, который после явного запуска повторно проверяет данные по актуальным публичным источникам, безопасно обновляет исследовательские поля и формирует короткий отчёт после каждого этапа. Операционные AI-агенты, не продуктовые роли A-01–A-09.

## Источники и ограничения
- D12–D27; согласование владельца от 2026-12-14: owner_review_status (Ожидает проверки / Принято / На доработку), полный будущий повторный анализ всех этапов, отчёт на каждом этапе.
- Gate 1: Owner выбирает Discovery ID для Research. Gate 2: только Owner ставит V=Проверено в Google Sheets. Gate 3: Owner принимает Stage 3 в GitHub; значения owner_review_status не заполняет агент значением Принято.
- До явного запуска не выполнять перезапись текущих 786 Discovery и 30 Research строк; не трогать V/W/X, ID, согласия и приглашения. Без удалений исторических evidence и без авто-мэтчей.
- Неизвестные факты не заменять выдумками; конфликтующие факты отправлять QA.

## План реализации
1. Контракт оркестрации: состояния, входы, ручные остановки, безопасный upsert/replace только Research-полей, snapshot+diff+rollback, идемпотентность, лимиты, retry.
2. Роли Discovery Agent, Research Agent (brand-profile, icp-classification), Research QA, Classification Agent, Classification QA; отдельный оркестратор координирует, но не сам себе утверждает Gates.
3. Интеграции live Google Sheets/GitHub/public source discovery, состояние run, отчёт после каждого этапа и ручной resume.
4. Тестовый dry-run на фикстурах → пилот на одобренных владельцем ID → acceptance.

## Критерии приёмки
- [ ] Запуск с указанием источника и режима review/refresh; нет самовольного прогона по всем данным.
- [ ] По каждому этапу summary: охват, новые/изменённые/непроверенные, ошибки/QA, ожидаемые решения, ссылки на diff.
- [ ] Gate 1/2/3 соблюдены и проверены актуальные решения владельца.
- [ ] Перезапись меняет только разрешённые поля, имеет историю/снимок и проверенный rollback; исходные ID и V/W/X сохраняются.
- [ ] Повторный запуск не плодит дубли, не сбрасывает владельческие статусы, N/A и отсутствие данных не считаются нулём.
- [ ] Есть тесты негативных сценариев, ошибки внешних источников возвращают BLOCKED, а не притворный PASS.
- [ ] Владелец посмотрел тестовые результаты; Issue закрывается только после приёмки.

## Состав файлов (предложение)
- `.agents/skills/research-orchestrator/SKILL.md`
- `.agents/skills/classification-agent/SKILL.md`
- `Collaborator/02-research/research-automation-runbook.md`
- `Collaborator/02-research/data/structured-profiles/projects.csv`, README контракт, связанные документы и тесты будущего runner.

**Статус:** OPEN — подготовка инструкций возможна сейчас; реальный непрерывный runner и доступ к источникам/интеграциям ещё требуют реализации.

## D28 preparation — 2026-12-14
- **AGREED:** Stage 3 `projects.csv.owner_review_status` = `Ожидает проверки` / `Принято` / `На доработку`. Only Owner can write the final two values; do not reset on refresh.
- Future full workflow should freshly recheck public primary sources and safely overwrite **research-only fields**, preserve stable IDs, owner V/W/X and evidence history; short report for each stage.
- Added [automation runbook](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-automation-runbook.md), [research orchestrator skill](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/research-orchestrator/SKILL.md), [classification agent skill](https://github.com/kirillslyusar/collaborator/blob/main/.agents/skills/classification-agent/SKILL.md). Linked Stage 1–3 docs/QA; logged D28.
- **NOT implemented:** no live unattended runner, no event trigger, no full historical reanalysis, no actual Stage 3 profiles/QA run. The owner explicitly requested the new from-scratch review only **later**, so no data rewritten now.
- Keep Issue OPEN pending implemented integration, fixture tests, piloting and owner acceptance.


## Manual restart and Stage 2 clear — 2026-12-14
- Owner requested a **manual three-stage run before automation** and approved clearing Stage 2 Research Registry completely, then reviewing the ordered plan before any actual Stage 1 work.
- **Verified backup of native Google Sheet before deletion:** https://docs.google.com/spreadsheets/d/1oM7LhR00XhctBM4NKqHRLYPVwSd1Wf9cS67gPj1iTJ4/edit — 30 rows, one former V=Проверено (COL-0005).
- **Working native Research Registry:** https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit — cleared A2:Z1000 values, headers A:Z, dropdowns, formatting retained, confirmed **0 records**.
- [Manual restart plan (PROPOSED for owner approval)](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/manual-restart-plan-v01.md): Stage 0 reconciliation of Discovery 30 stale `передан в Research` statuses (current Stage 2 empty), Stage 1 new source and Screening, Gate 1 owner IDs, Stage 2 fresh full Research+QA, Gate 2 owner V, Stage 3 classification+QA, taxonomy gate, Gate 3 owner acceptance; short report per stage.
- **Important:** Discovery CSV still contains 786 historical IDs and 30 stale transfer statuses; it has not yet been reset. Stage 3 header-only files unchanged. No new verification/ICP/classification completed. Do not start or automatically close issue until owner agrees to plan and actual work is accepted.


## Manual Stage 0 + first 20 Veter Screening — 2026-12-14
- Owner approved manual plan and first 20 projects; source https://veterfest.ru/market (Beauty/Accessories), legacy IDs COL-0001..COL-0020.
- **Stage 0 completed:** existing Research Google Sheet still 0 projects (backup 30), 30 stale `передан в Research` statuses reset to `не обработан` before re-screening; no other IDs changed or deleted.
- **Stage 1 first batch completed:** 20/20 old rows re-screened on current public evidence; 15 `ожидает решения`, 5 `требует уточнения`, priority high 2 / medium 13 / not rated 5; 0 new IDs, 0 moves to Research.
- Added confirmed Pure Sense official URL https://puresense.me/ and corrected Fiancé priority to medium.
- [Stage 0–1 report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/manual-2026-12-14-veter-001-stage1.md), [live Discovery CSV](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/creative_projects_working_registry_v01.csv), [agreed manual plan](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/manual-restart-plan-v01.md).
- **STOP at Human Gate 1** until owner explicitly chooses project IDs. No deep Research or Stage 3 has been executed. Issues remain open pending later stages, QA, owner acceptance.


## Human Gate 1 approved → Stage 2 Research (15 IDs), 2026-12-14
- Owner explicitly approved all **15 confirmed IDs** from Veter Stage 1: COL-0001,0003,0004,0005,0006,0007,0008,0010,0011,0012,0013,0015,0017,0018,0019. Five `требует уточнения` remained excluded.
- Google Sheets Research Registry https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit is now **15 unique rows A:Z**. Live primary sources rechecked; C1–C4 evaluated for each: P numeric 4/4 for 15, 9 scores of 8 and 6 of 7; F/G unknown (no verifiable annual revenues); T/U annotation P1=5, P2=10.
- Stage 2 source-aware QA **self-check** (NOT independent agent): structural readback PASS 15/15; content QA PASS 11 / NEEDS_REVIEW 4 (COL-0006 rebrand to «НЕЗРИМАЯ ОПОРА», COL-0008 sparse evidence, COL-0011 about page open failure, COL-0018 about page open failure). No BLOCKED.
- Verified V/W/X owner fields **blank/unmodified**, no invitation/matches. Discovery `research_status` moved to `передан в Research` only for the 15 IDs after readback. 786 original Discovery IDs preserved.
- [Stage 2 research and QA report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/manual-2026-12-14-veter-001-stage2.md). Report includes individual findings and verified source URLs.
- **STOP at Human Gate 2**: only owner may set Research `Проекты!V=Проверено`; no Stage 3 write. Keep Issue OPEN for owner review, remaining source gaps, later workflow stages and automation.


## Stage 3 — V=Проверено selected five / Classification QA 2026-12-14
- Re-read live Google Sheet `Проекты!A:Z`, selected **exact V=Проверено** for 5 IDs: COL-0003 Самосвет, COL-0005 Unicorns Out, COL-0010 Bro Cosmetics, COL-0012 Pure Sense, COL-0013 Botanic Garden. Ten other Research IDs were not transferred; owner V/W/X untouched.
- Created 5 [project profiles](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv), 43 [attributes](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/attributes.csv), 43 [evidence links](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/evidence.csv), and 6 [taxonomy proposals](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/taxonomy-proposals.csv) kept as `OTHER` pending owner decision.
- **Classification QA self-check PASS 5**: exact owner gate, profile/evidence/attribute relations, IDs and ICP scale passed; partner availability all `not_confirmed`; no unverified historic collaboration cases, no product rating/matching/invitations, taxonomy.csv unchanged.
- Stage 3 [short report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/manual-2026-12-14-veter-001-stage3.md). `owner_review_status=Ожидает проверки` for all 5, awaiting Human Gate 3 and 6 new-code decisions. Independent QA not run; owner acceptance pending. Issue remains OPEN.


## D29 — Stage 2/3 simplification 2026-12-15
- Product Owner requested no financial scale scoring and no scale evidence column. Native Research Sheet copied to [backup](https://docs.google.com/spreadsheets/d/1niNLt5PK4cnn3aRySLAa9RdHAk1soQUhUOTHtHC2_AI/edit), G removed and F cleared for 15 rows, one sheet now A:Y (25 columns), owner decision moved **V → U**, 5 existing owner decisions preserved.
- GitHub Stage 3 `projects.csv`: removed six ICP/scale/source fields; added three readable summaries and code pairs `competency/competency_code`, `resource/resource_code`, `tag/tag_code`. `attributes.csv` remains normalized source with 43 separate kind/code/evidence rows; `evidence.csv` unchanged 43. Four resource code blanks filled with pilot codes; one inconsistent wholesale channel normalized to kind=tag. `taxonomy.csv`: 16 pilot codes. `taxonomy-proposals.csv`: six **product/service** proposals remain historical/pending; ordinary new **tag** values no longer need owner approval after QA (D29).
- Updated current operating specs, workflow, agent skills, taxonomy governance and Decision Log **D29**. [Change report / migration QA](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage2-stage3-schema-simplification-2026-12-15.md).
- Readback/structural QA: 15 Google Sheet rows/25 columns/F empty/5 owner U verified; Stage 3 5 profiles/43 attributes/43 evidence, no orphan IDs or summary label/code mismatches. QA is self-check, not external audit; 5 `owner_review_status=Ожидает проверки`; owner acceptance still pending. Legacy historical decision entries and archival run reports preserved (prior schema explicitly superseded).
- **OPEN:** decide separately whether product/service should stay standalone kinds or be treated as tag namespaces; don't close Issue until owner accepts and requested automation tests are done.


## D30 Stage 3 product/service separate columns — 2026-12-15
- Owner asked to add `product/product_code` and `service/service_code` as separate paired fields **for every profile** (not collapse into tag). Revised [projects.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv) with 21 columns and 5 rows; derived all five kind pairs from normalized `attributes.csv`.
- Reclassified 4 existing `tag` product namespace attributes as `kind=product` keeping attribute_id/evidence_id; preserved existing `OTHER` codes and proposals for specific product/service semantics. No unsupported new codes approved. Adjusted `taxonomy.csv` kinds for `product:cosmetics` and `product:fragrance`.
- **Product evidence: 5/5**. **Service evidence: 3/5** (Unicorns Out, Pure Sense, Botanic Garden). Separate services for `COL-0003` Samocvet and `COL-0010` Bro Cosmetics **not established**, cells left empty to avoid fabrication; investigate on next Research if necessary.
- Updated Stage 3 schema README, contract, classification agent and QA skills, taxonomy governance, workflow, and [Decision Log D30](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md).
- Post-write QA self-check PASS: 5 profiles, 43 attribute/evidence links, no mismatched label/code pairs, owner status unchanged. **No owner acceptance yet; Issues remain open.**


## D31 — Explicit NULL for unknown Stage 3 kind/code pairs
- Owner agreed to literal CSV text `NULL` in **both** fields of each of the five summary pairs `competency/resource/product/service/tag` and matching `*_code` when there are **no verified attribute rows of that kind**. `NULL` is unknown, **not confirmed absence**; `OTHER` remains for a verified fact needing a taxonomy code, with evidence + proposal. ETL must convert exact `NULL` text to real SQL NULL; don't create fictional `attributes.csv` entries and don't change other fields.
- [Live Stage 3 projects.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv) updated precisely 3 pairs: COL-0003 service/service_code, COL-0005 resource/resource_code, COL-0010 service/service_code. All 5 profiles still `owner_review_status=Ожидает проверки`.
- Contract [README](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/README.md), Stage 3 spec, taxonomy governance, Agent and QA Skills, and [decision D31](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md) updated.
- Verified actual CSV readback: 5 projects, 43 attribute/evidence rows, three expected NULL pairs, label/code aggregate equality for all other pairs, valid evidence and OTHER proposal links, owner statuses unchanged. QA **self-check PASS**. Remain OPEN pending final owner acceptance and Issue #6 runner.


## Manual incremental Stage 2 → Stage 3 sync — 2026-12-15
- Owner instructed to process all newly marked Research `Проекты!U=Проверено`. Live read: 11/15 verified, five existing Stage 3 profiles untouched, **six new**: COL-0001 Dixon Cosmetics, COL-0004 La Corvette, COL-0007 I trust nature, COL-0008 Beauty Minimalist, COL-0018 Viamore, COL-0019 Fiancé. Four unverified skipped; owner U/V/W unchanged.
- Added 6 profiles, 45 typed attributes, 45 evidence rows, 5 new pilot `tag` codes and 7 `OTHER` proposals for product/service/resource. Total: 11 profiles, 88 attributes/evidence each, 21 pilot taxonomy codes and 13 proposals; no claimed collaboration cases or matches/invitations.
- Structural Classification QA self-check PASS: exact owner gate 11, label/code summary equality for five kinds, NULL vs OTHER consistency, all 88 attributes linked to evidence, owner_review_status still `Ожидает проверки`. Content gaps: Beauty Minimalist and Viamore had prior Research QA NEEDS_REVIEW; retained caution, no fabricated resources.
- [Stage 3 report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/manual-2026-12-15-stage3-verified-six.md) and [projects.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv). Runbook now documents user command **«Collaborator: Синхронизируй этап 2 → 3»** for incremental new verified IDs. Owner acceptance pending; issue remains OPEN.


## D32 — Stage 3 gap and city re-research, 2026-12-15
- Owner AGREED mandatory **Classification → Gap Analysis (five kinds + city) → targeted Research → re-Classification → semantic/structural QA**; [Decision D32](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/09-decisions/decision-log.md).
- Re-examined all 11 existing profiles. Added 12 evidence-backed new attributes and 12 evidence; totals **11 profiles/100 attributes/100 evidence/25 taxonomy proposals**. Two genuine NULL pairs remain (Dixon/Bro service), because standalone services could not be verified; not invented.
- Added `city_evidence_url` and `city_basis` to all 11 Stage 3 profiles. Filled 6 formerly blank Stage 2 city cells with provenance notes only, owner U/V/W unchanged. **City is now a geographic reference with explicit basis**, not always current headquarters (Dixon = sales city only; Fiancé = historical location). Quality flags preserved rather than asserting false certainty.
- QA readback: all 11 research U=Проверено, all five aggregate kind/code pairs match atomic attributes, all evidence/OTHER linkages intact. **Structural PASS**; semantic status **8 PASS / 3 NEEDS_REVIEW** (Dixon city, Beauty Minimalist old Research QA, Fiancé historical city/team). No owner approvals, invitations, matches.
- Updated classification agent/QA skills, Stage3 CSV contract and research runbook. [Evidence and QA report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage3-gap-city-refresh-2026-12-15.md). Owner acceptance and external confirmation of weaker city facts remain OPEN; issue stays open.


## D33 — Semantic reuse-first shared code registry
- Product Owner AGREED autonomous creation of **pilot codes for all 5 kinds**, but **only after comparing semantic meaning against all current shared `taxonomy.csv` definitions and aliases**, existing proposals and codes created in the same run. Reuse an equivalent code; create new only if none; a translation of Russian label alone is not a uniqueness test. Human Gate on final owner profile acceptance remains.
- Migrated 25 existing `OTHER` attributes: **4 reused existing/current-run equivalent codes, 21 agent-created new pilot codes**, and reconciled 4 existing legacy competency codes into the shared taxonomy. Totals: 11 profiles, 100 attributes/evidence, **46 shared taxonomy codes, 0 OTHER**, 25 historical proposals with agent-derived `qa_status` but `owner_decision` untouched. All `owner_review_status` unchanged.
- Structural readback PASS: all 100 attributes codes exist by `kind+code` in shared taxonomy; unique taxonomy keys, valid evidence links and five kind summary pairs, correct NULL, no presumed partner availability. Not independent semantic audit or production taxonomy approval; preexisting Classification QA 8 PASS / 3 NEEDS_REVIEW unchanged.
- [Migration report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage3-taxonomy-reuse-first-2026-12-15.md) · [taxonomy.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/taxonomy.csv) · [projects.csv](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/data/structured-profiles/projects.csv) · Decision Log D33. Issue remains OPEN until owner profile acceptance and runner tests.


## D33 semantic taxonomy spot QA — 2026-12-15
- Per owner acceptance of proposed spot check, performed source-grounded **semantic review of 18 codes/groups in 12 cases** over current `taxonomy.csv` and corresponding `attributes.csv`/evidence URLs. [Findings / acceptance recommendations](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage3-semantic-taxonomy-qa-2026-12-15.md): 2 HIGH, 6 MEDIUM, 4 LOW, including resource vs service ambiguity (Botanic Garden), catalog vs partnership resource (Viamore), packaging takeback vs operational activity (Самосвет), narrower-than-actual definition of `product:designer_jewelry`, overly location-specific `resource:soap_factory`, historical team-resource evidence (Fiancé). Verified distinctions to preserve: individual vs B2B fragrance creation, bespoke jewelry design vs size adjustment, generalized cosmetics manufacturing resource.
- **No production taxonomy or meaning changes implemented during audit**; substantive changes are proposals pending owner decision, to avoid breaking 11 existing profile mappings. This was internal semantic consistency review, not new online verification of each source or independent QA. Issues remain OPEN; any accepted fixes require cross-project impact assessment, reaggregation, regression checks and owner final acceptance.


## D34 — semantic QA remediation applied 2026-12-15
- Product Owner approved fixing HIGH/MEDIUM Semantic Taxonomy QA issues. [D34 implementation and regression QA report](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/reports/stage3-semantic-fixes-2026-12-15.md).
- Reclassified Самосвет packaging takeback from service to `tag:sustainability:packaging_takeback`; corrected Beauty Minimalist catalogue code/label to avoid implying formula ownership. Made `product:designer_jewelry` and `resource:soap_factory` generic across brands, clarified tattoo design IP-rights limitations.
- Preserved source and evidence but excluded 3 inaccurate/historical resource signals from **active** Stage 3 profile: COL-0013-A07 Botanic Garden duplicate service, COL-0018-A10 Viamore wholesale catalog, COL-0019-A07 Fiancé historical (2019) jeweler network. Original rows/evidence remain with `excluded_semantic_duplicate`/`historical_unverified`; Stage 3 aggregation and Classification QA now filter these statuses. Deprecated 4 legacy pilot codes (retained for audit), created 2 replacement codes. No partner resource availability inferred.
- Readback structural QA **PASS**: 11 projects, 100 stored/97 active attributes, 100 linked evidence, 48 taxonomy codes; owner U gate remains 11, all 5 summary kind/code pairs match active attributes, all owner_review_status `Ожидает проверки`. Semantic profile quality: **6 PASS / 5 NEEDS_REVIEW**, owner acceptance pending, Issues remain OPEN.


## D36–D40 — AGREED (2026-12-15)
Автономный runtime отложен; в Sprint 1 только ручной Network Intelligence MVP без сервера.
[Network Intelligence](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/network-intelligence.md).
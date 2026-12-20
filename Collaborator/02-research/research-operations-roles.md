# Рабочие роли исследовательского конвейера Collaborator

**D71 (20.12.2026):** обязательный [контракт действующей таблицы и правила перехода](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-automation-runbook.md#d71--единая-рабочая-google-sheet-перенос-интерфейса-d55d58-20122026). Исторические координаты и указания до переноса ниже не применять; при конфликте STOP.

**Актуально: AGREED D29, 2026-12-15.** Эти AI-агенты помогают создавать Collaborator, а не являются агентами внутри самого продукта. Источники: [Workflow](research-workflow-human-gates.md), [Research A:AC](research-registry-single-sheet-spec.md), [Stage 3](structured-project-registry-stage3.md).

| Операционная роль | Когда работает | Что обязана сделать | Граница |
|---|---|---|---|
| **Discovery Agent** | По новому источнику/ручному refresh | Проверить 20 кандидатов (D49), identity, дубли, Screening/priority; записать GitHub Discovery CSV; короткий отчёт | Не передавать в Research без владельца |
| **Research & Enrichment Agent** | После Human Gate 1 для выбранных ID | Заново проверить первоисточники, описание, официальные каналы, компетенции, аудиторию, ICP C1–C4, контакты, приоритет; записать Research Sheet A:AC, readback | **Не заполнять финансовый масштаб F**; не менять U/V/W владельца |
| **Research QA** | После каждой Research партии | Проверить факты/источники, ICP O/P, Network Contribution S/T, сохранность U/V/W и Z/AA; PASS/NEEDS_REVIEW/BLOCKED с конкретными ошибками | Не считать одну модель независимым аудитом |
| **Classification Agent** | После **Research U=«Проверено»** и поручения владельца | Из подтверждённых фактов сформировать `attributes.csv` (kind/code/label/evidence), `evidence.csv`; пересобрать сводные competency/resource/product/service/tag и *_code в `projects.csv` | Нет нового ICP, финансовой оценки, рейтинга, приглашений |
| **Classification QA** | После Stage 3 | Сверить U, типы атрибутов, evidence, справочник, пары label/code, available/unknown, дубли; PASS/NEEDS_REVIEW/BLOCKED | Не подменять приёмку владельца |
| **Research Orchestrator** | Все этапы | Следить за порядком, snapshot/diff, Human Gates и краткими отчётами | Skill, пока без автономного runtime |

## Human Gates

**Gate 1:** владелец выбирает конкретные Discovery ID → Research. **Gate 2:** только владелец выставляет `2. Проекты!U=Проверено` → Stage 3. Новые пилотные коды всех пяти kind — reuse-first и QA по D33; новые активные сегменты только с одобрением владельца по D48. **Gate 3:** `projects.csv.owner_review_status` — «Принято» или «На доработку» исключительно владелец, инициировать «Ожидает проверки» можно после QA.

[Research QA Skill](../../.agents/skills/research-qa/SKILL.md) · [Classification QA Skill](../../.agents/skills/classification-qa/SKILL.md) · [Automation Runbook](research-automation-runbook.md).

## D36–D40 — Network Intelligence Agent
Новая операционная роль: [Skill](../../.agents/skills/network-intelligence/SKILL.md), [методология](network-intelligence.md). После Stage 3 анализирует покрытие и дефициты, сохраняет снимок, обновляет Dashboard и Discovery Brief. Discovery Agent использует Brief, раздельно оценивает ICP Fit, Network Contribution и Research Readiness; Gate 1 остаётся у владельца. D33 reuse-first применяется ко всем пяти kind, а не только tag.

**D51 (AGREED):** [AI Evaluation Framework](../04-ai/ai-evaluation.md) применяется к качеству каждой операционной роли и всему workflow, включая независимую оценку самого Research QA и Classification QA. Не вводит новую роль/агента или Human Gate.

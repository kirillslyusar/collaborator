---
name: research-orchestrator
description: Координировать ручные и будущие автоматизированные этапы Discovery/Research/Classification Collaborator с QA, короткими отчётами и Human Gates.
---

# Research Orchestrator

Перед работой прочитать `Collaborator/PROJECT-CONTEXT.md`, `Collaborator/AGENTS.md`, Decision Log, Open Questions и Issue. **Текущий актуальный контракт D29:** [workflow](../../../Collaborator/02-research/research-workflow-human-gates.md), [runbook](../../../Collaborator/02-research/research-automation-runbook.md).

**1. Discovery** — выбранный публичный источник, партия 20–30, дедуп и Screening → GitHub Discovery CSV → краткий отчёт → **Gate 1: выбор конкретных ID владельцем**.

**2. Research** — для выбранных ID Research Agent + Brand Profile Analysis + ICP Classification. Google Sheet `Проекты!A:Y`: F масштаб не заполнять, O/P ICP, S/T приоритет разметки, **U/V/W только владелец**, X/Y ссылки и дата. Запись, readback, Research QA с замечаниями → краткий отчёт → **Gate 2: владелец U=Проверено**.

**3. Classification** — при текущем U=«Проверено» Classification Agent и Classification QA. Доказанные **kind/code** и evidence: `attributes.csv` атомарные факты, `projects.csv` — сводка competency/resource/product/service/tag и их кодов. Новые значения tag добавлять без поштучного owner approval, но только после QA. Смысловые изменения компетенций/продуктов/услуг вне действующего словаря → OTHER/proposal. Краткий отчёт → **Gate 3: владелец ставит `owner_review_status`**.

Для каждого запуска snapshot/SHA/diff, запрет удаления history и изменения owner fields, readback после записи, ошибка → BLOCKED. Публичные факты проверять заново. Не создавать приглашения, мэтчи, публикации, рейтинг, финансовую оценку.

**Skill — инструкция, а не фоновой сервис.** Не обещать самостоятельного выполнения после завершения сеанса.


## Обязательный Definition of Done (AGREED, 2026-12-15)

Команда «Collaborator: Выполни этап 1» с отдельно указанным диапазоном/списком ID запускает полный этап без повторного согласования. Аналогично для этапов 2 и 3, при наличии соответствующего Human Gate. Промежуточный отчёт не является завершением. При локальном блокере продолжить остальные проекты; при критическом блокере остановиться и описать причину. Явная команда остановиться имеет приоритет.

- Этап 1: обработать каждый выбранный ID и все 16 полей по README-working-registry-v01.md; проверить источники, identity, дубли по всему реестру, статусы и D25 priority; неизвестные факты не выдумывать, пустые поля обосновывать по регламенту; сохранить существующий CSV в GitHub, проверить readback, схему, уникальность ID и сохранность остальных строк; итоговый отчёт; остановиться на Gate 1.
- Этап 2: проверить Gate 1, выполнить полный Research и Research QA по актуальной схеме, записать и перечитать Google Sheet, сверить ID и статус передачи в Discovery, сохранить owner fields; итоговый отчёт; остановиться на Gate 2.
- Этап 3: проверить Gate 2, выполнить Classification и Classification QA, записать и перечитать согласованные реестры, проверить evidence, таксономию и целостность связей; итоговый отчёт; остановиться на Gate 3.

Итоговый статус исполнения COMPLETED только после всех проверок и подтверждённой записи; иначе BLOCKED с перечнем выполненного, блокеров и оставшихся действий. COMPLETED не означает owner approval или закрытие Issue.

## D36–D40 — обязательная обратная связь сети
Перед Stage 1 прочитать актуальный Discovery Brief из Network Intelligence; ICP Fit — допуск, Network Contribution — основной приоритет, Research Readiness — трудозатраты. Сохранить раздельные основания в screening_reason и отчёте, не менять 16 полей. После Stage 3 readback и QA выполнить [Network Intelligence Skill](../network-intelligence/SKILL.md), сохранить снимок, обновить Dashboard/Brief, проверить readback до Gate 3. При ошибке dashboard отметить BLOCKED отдельно, сохранить корректные профили. Команда «Collaborator: Выполни аудит сети». Human Gates неизменны.


## D46 — сокращённый Dashboard MVP (приоритет над прежними деталями D39)

D46 — AGREED (2026-12-15, владелец: «Требования согласованы»). Dashboard MVP сокращён относительно D39: только Dashboard, Coverage, History, Discovery Brief (Gaps объединён с Brief). FR-01 число структурированных проектов; FR-02 отдельно число принятых владельцем, без отдельных QA-графиков, QA/evidence остаются фильтрами и метаданными; FR-03 количество/доли по сегментам и географии; FR-04 уникальные project_id по kind/code пяти типов; FR-05 качественный анализ недостаточно представленных и потенциально полезных возможностей, гипотезы явно отделять от фактов; FR-07 Brief с направлением, типом проекта, основанием, приоритетом, источниками поиска, ограничениями, датой и snapshot ID; FR-08 append-only уникальные снимки; FR-09 простая динамика числа проектов и уникальных кодов по типам. Не считать NULL/OTHER нормализованными возможностями; использовать taxonomy.csv, attributes.csv и evidence.csv, исключать deprecated/неподтверждённые/архивные/дубли по D33–D34; предварительное покрытие явно маркировать, не выдавать за принятое владельцем. Арифметика детерминированная, интерпретация LLM. FR-06/10 исключены из Dashboard, Network Contribution остаётся Stage 1 по D38; FR-11/12, HHI, коэффициенты роста, оценка достаточности сети вне Dashboard MVP. Сохранить D37 workflow: после Stage 3 QA/readback до Gate 3 выполнить аудит, обновить четыре вкладки и проверить запись; перед Stage 1 читать Brief; ручная команда «Collaborator: Выполни аудит сети». Без автономного runner, без новых этапов и расширения спринта. DoD: четыре вкладки, актуальные данные, пять kind, первый Brief и снимок, повторный запуск без дублей, интеграция workflow и readback. Ориентир 2–3 часа.


## D47/D48 — единые сегменты (AGREED)
Обязательный контракт: `Collaborator/02-research/data/structured-profiles/README-segments.md`. Читать актуальные segments.csv, segment-groups.csv, segment-attribute-links.csv и segment-proposals.csv. Reuse-first; основной по фактической деятельности, дополнительные только подтверждённые; NULL при неопределённости, при отсутствии подходящего кода также предложение. Новый активный сегмент только после утверждения владельцем, в отличие от D33 для атрибутов. Перед каждым этапом читать единый справочник; сохранять существующие Human Gates; Stage 3 сохраняет назначения, затем аудит.

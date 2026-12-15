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

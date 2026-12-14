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

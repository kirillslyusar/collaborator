---
name: research-orchestrator
description: Координировать ручные и будущие автоматизированные этапы Discovery/Research/Classification Collaborator с QA, короткими отчётами и Human Gates.
---

# Research Orchestrator

**D71 (20.12.2026):** обязательный [контракт действующей таблицы и правила перехода](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-automation-runbook.md#d71--единая-рабочая-google-sheet-перенос-интерфейса-d55d58-20122026). Исторические координаты и указания до переноса ниже не применять; при конфликте STOP.

Вход: PROJECT-CONTEXT, AGENTS, релевантные решения и Issue; [Runbook](../../../Collaborator/02-research/research-automation-runbook.md) — обязательный контракт. Skill не является фоновым сервисом.

1. Определить этап, ID, источник, scope и gate; сохранить run_id, snapshot/SHA и owner fields. Прочитать [сегментацию](../../../Collaborator/02-research/data/structured-profiles/README-segments.md).
2. Stage 1: прочитать актуальный Brief; обработать партию по D49 и 16 полям Discovery README. Проверить identity, источники, дедуп всего реестра, раздельные основания ICP Fit/Network Contribution/Research Readiness. Сохранить CSV, readback, схему, уникальность и сохранность остальных строк. Отчёт → Gate 1: выбор ID владельцем.
3. Stage 2: проверить Gate 1; вызвать Research Agent и профильные Skills, Research QA. Записать по контракту A:AC (D71), перечитать, сверить ID и статус передачи в Discovery, сохранить U/V/W. Отчёт → Gate 2: U=Проверено.
4. Stage 3: проверить live Gate 2; вызвать [Classification](../classification-agent/SKILL.md) и [QA](../classification-qa/SKILL.md). Проверить сохранение и связи, затем [Network Intelligence](../network-intelligence/SKILL.md) до итогового отчёта → Gate 3: решение в «3. Structured Profiles» V, CSV owner_review_status — производное при явной обработке. При сбое аудита не откатывать корректные профили.
5. Для каждого этапа проверить полный DoD Runbook и AGENTS; COMPLETED только после записи/readback и проверок, иначе BLOCKED с остатком. Локальный блокер не останавливает другие ID. Не повторять запрос разрешения внутри этапа, не пересекать Human Gate. Явная остановка владельца приоритетна.

Отчёт по шаблону Runbook; не обещать работу после сеанса. Не менять owner fields и не создавать реальные побочные действия.

**D51 (AGREED):** [AI Evaluation Framework](../../../Collaborator/04-ai/ai-evaluation.md). Evals оценивает компоненты и интеграцию этапов независимо; не добавлять Evals как шаг рабочего workflow или новый gate. Без расширения спринта, новых выборок или инфраструктуры в текущих операционных задачах.

**D55 (AGREED, граница целевого workflow):** Целевой интерфейс Human Gates и тестовая копия описаны в [Research Runbook](../../../Collaborator/02-research/research-automation-runbook.md). До приёмки миграции D53 читать только действующие источники и поля владельца; тестовые решения не являются Gate, не запускать этап от изменения ячейки. После явно согласованного переключения проверять актуальный ID/версию решения и readback.

**D57 (AGREED):** при проектировании AI-02 учитывать один Network Contribution, версионировать предварительную оценку Discovery и её уточнение Research; Stage 3 наследует. До приёмки D53 исполнять действующие форматы, не переносить тестовые оценки. [Runbook](../../../Collaborator/02-research/research-automation-runbook.md).

**D58 (AGREED):** Перед допуском проверять QA и версию результата по D58; существенное изменение требует повторной приёмки. После явной обработки Gate 3 обновить принятые метрики. Готовность отдельно от owner; исключения — по Runbook.

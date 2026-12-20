---
name: network-intelligence
description: Анализ покрытия сети Collaborator, дефицитов, динамики и приоритетов Discovery.
---

# Network Intelligence

**D71 (20.12.2026):** обязательный [контракт действующей таблицы и правила перехода](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-automation-runbook.md#d71--единая-рабочая-google-sheet-перенос-интерфейса-d55d58-20122026). Исторические координаты и указания до переноса ниже не применять; при конфликте STOP.

Вход: AGENTS, Issue, [методология](../../../Collaborator/02-research/network-intelligence.md), [контракт CSV](../../../Collaborator/02-research/data/structured-profiles/README.md), [сегменты](../../../Collaborator/02-research/data/structured-profiles/README-segments.md). Требования и формулы определены методологией, не Skill.

1. Прочитать live четыре CSV и четыре сегментных файла, SHA, Stage 2 owner statuses; проверить связи и QA/owner отдельно. Снять текущие диапазоны и metadata четырёх вкладок.
2. Детерминированно пересчитать distinct project_id по активным подтверждённым kind/code, исключения по контракту; accepted subset считать отдельно. Основные сегменты и география с неизвестными; проверить знаменатели, суммы и отсутствие дублей. Не считать NULL/OTHER возможностями.
3. Сформировать snapshot ID из методики и восьми SHA, проверить History!A:A; новый снимок append-only, повторный не дублировать. Сравнивать только сопоставимые метрики.
4. Сформировать качественный Brief по методологии: сценарии, направления, основания, приоритет, источники поиска, ограничения, дата/snapshot. Не выдавать гипотезы за дефициты или мэтчи.
5. Обновить Dashboard, Coverage, History, Discovery Brief; сохранить layout, скрытые поля и ID диаграмм. Данные и диаграммы отдельными пакетами; BAR BOTTOM_AXIS, LINE LEFT_AXIS. Диапазоны вычислять из фактических строк, не фиксированных старых чисел; очистить устаревшие хвосты.
6. Readback всех вкладок, проверить ID снимка, суммы, покрытие, Brief, диапазоны и chart metadata. Если API не возвращает spec или нет визуального доступа, явно указать непроверенное. При ошибке повторить только неуспешный пакет после перечитывания; корректные Stage 3 данные не откатывать.
7. Отчёт: snapshot, входы, метрики, гипотезы, проверки, ограничения, ссылки. COMPLETED только по DoD; при сбое BLOCKED для аудита. Перед Stage 1 передать актуальный Brief; после Stage 3 выполнить до Gate 3. Без фонового runner и owner writes.

**D51 (AGREED):** [AI Evaluation Framework](../../../Collaborator/04-ai/ai-evaluation.md). Evals отдельно оценивает детерминированные расчёты и качество LLM Brief; операционная сверка Dashboard и readback сохраняются. Без расширения спринта, новых выборок или инфраструктуры в текущих операционных задачах.

**D55 (AGREED, граница целевого workflow):** Тестовое управление Human Gates не является источником метрик Dashboard. До отдельного переключения D53 использовать текущие Stage 2/3 источники и действующие правила readback; [Runbook](../../../Collaborator/02-research/research-automation-runbook.md).

**D57 (AGREED):** единый Network Contribution D38; Discovery предварительно, Research уточняет, Stage 3 наследует. Сохранять историю и версии снимков, не пересчитывать исторический Dashboard по новой логике. До миграции D53 действующие потребители неизменны. [Runbook](../../../Collaborator/02-research/research-automation-runbook.md).

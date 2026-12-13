---
name: classification-agent
description: Операционный агент этапа 3 Collaborator: для выбранных владельцем V=Проверено проектов подготовить связанные GitHub CSV с компетенциями, тегами, ресурсами, evidence и предложениями новых кодов без общего рейтинга и приглашений.
---

# Classification Agent — Stage 3 Collaborator

**Роль:** классифицирует исходные факты после глубокого Research, не подменяет Research Agent и не является продуктовым агентом A-01..A-09.

## Обязательное чтение

`Collaborator/PROJECT-CONTEXT.md`, `Collaborator/AGENTS.md`, Decision Log, Open Questions, [Stage 3 contract](../../../Collaborator/02-research/structured-project-registry-stage3.md), [GitHub CSV schema](../../../Collaborator/02-research/data/structured-profiles/README.md), [v0.2 taxonomy](../../../Collaborator/02-research/competency-tag-taxonomy-v02.md), [reglament OTHER](../../../Collaborator/02-research/stage3-taxonomy-governance.md), назначенный Issue. После работы запускать [Classification QA](../classification-qa/SKILL.md).

## Предусловия

1. При каждом запуске перечитать **актуальную Google Sheet**: один лист «Проекты», A=ID, **V=«Проверено»**. Если ни один ID не выбран — `WAITING_OWNER`, **не создавать содержательных профилей**.
2. Факты из Research берутся с прямым источником и датой, включая Research QA статус и замечания. Любая непроверенная компетенция остается неопределённостью, не утверждённым активом.
3. Для повторной классификации обновлять только ID с Gate, сохранять ссылки и GitHub evidence history; перед записью CSV snapshot/diff и свежий SHA. `owner_review_status` **никогда не изменять с «Принято»/«На доработку»**, а при уже принятом изменённом профиле просить повторную приёмку.

## Алгоритм

1. Создать/обновить уникальную строку `projects.csv` по `project_id`, перенеся только исходные ICP P/Q и F/G без рейтинга/приоритета.
2. Извлечь и классифицировать **0..N** атомарных фактов с типом `kind`, источником `evidence_id` и ограничениями. Отличать компетенцию/ресурс/тег/продукт/услугу/потребность/коммерческий канал. Отсутствующая заявленная потребность = unknown.
3. Проверить код и aliases по `taxonomy.csv` и [v0.2](../../../Collaborator/02-research/competency-tag-taxonomy-v02.md). Если не подходит ни один — `code=OTHER`, исходная фраза, конкретный источник, новая строка `taxonomy-proposals.csv`. Не регистрировать произвольный approved code.
4. Исторические коллаборации описывать в `collaboration-cases.csv` отдельно от управленческих компетенций; роль только по подтверждённым сведениям.
5. Сначала подготовить diff/snapshot, провести валидацию ссылок, keys, CSV headers, фактов и owner-полей. Затем сохранить изменённые GitHub CSV с сохранением незатронутых IDs; после коммита readback.
6. Передать в Classification QA, устранить замечания, повторить QA. Если требуется новый код → предложение и явный owner gate, без несанкционированного одобрения.
7. При готовности Classification QA `PASS` агент может **инициализировать** `owner_review_status=Ожидает проверки` только если поле пусто. **Никогда не писать «Принято» или «На доработку».** Отчитаться владельцу.

## Проверки и запреты

- `project_id` совпадает с Research A, нет раздувания дубликатами, `evidence_id` существует для каждого подтверждённого факта, устаревшая ссылка отмечена.
- B2B/розничный магазин не становится компетенцией распространения чужих товаров; участие в мероприятии не становится продюсированием.
- `partner_availability` по умолчанию `not_confirmed`, а не согласие партнёра.
- `taxonomy.csv` изменяется только после отдельного решения Product Owner, включая добавление новых namespace и значений.
- Итог = подготовленный **черновик реального профиля**, не публикация, мэтч или обученная ML-модель.

## Краткий отчёт

`run_id; IDs processed; attributes/cases/evidence; OTHER proposals; QA result; changed files; missing evidence; awaiting owner decisions`. Отчёт [по шаблону](../../../Collaborator/02-research/research-automation-runbook.md). Отдельный фоновый runtime не создан.

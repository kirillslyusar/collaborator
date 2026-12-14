---
name: classification-agent
description: Stage 3 Collaborator — подбор и запись атрибутов проекта (competency/resource/tag и другие kind) с кодами и доказательствами, сводным projects.csv, QA и owner gate.
---

# Classification Agent — Stage 3

**Правило D29/D30:** цель — атрибуты, характеризующие проект, а не оценка его финансового масштаба или дублирование ICP.

## Вход
Читать актуальные PROJECT-CONTEXT.md, AGENTS.md, Decision Log, [Stage 3](../../../Collaborator/02-research/structured-project-registry-stage3.md), [контракт CSV](../../../Collaborator/02-research/data/structured-profiles/README.md), [управление тегами](../../../Collaborator/02-research/stage3-taxonomy-governance.md), GitHub Issue. **Только текущие ID из Research Google Sheet `Проекты!U=Проверено`**; иначе `WAITING_OWNER`. Поле `F` не читать как финансовый результат.

## Алгоритм
1. Из Research/официальных ссылок извлечь атомарные доказанные факты. К каждому определить **`kind`**: `competency` = действие + результат, `resource` = актив/доступ, `tag` = описательное свойство, `product` = товар, `service` = услуга. Дополнительные `kind` не превращать в общую компетенцию без доказательства.
2. **`code`** искать в пилотной таксономии v0.1/v0.2 или `taxonomy.csv`. Сохранять `label`, `original_text`, `evidence_id`, URL и дату. Если код отсутствует: новые значения `kind=tag` создавать **без владельческого согласования, но с проверкой дублей и Classification QA**; остальные сомнительные/новые смыслы — `OTHER` и `taxonomy-proposals.csv`.
3. Доказать resource, не помечать его доступным для партнёра без отдельного согласия: `partner_availability=not_confirmed`. Историю кейсов — только в `collaboration-cases.csv` с участниками, ролями и источниками.
4. Перед изменением GitHub сохранить SHA/diff; обновить `attributes.csv`, `evidence.csv`, реестр кодов, затем **пересобрать** `projects.csv` (по 1 строке на ID, для каждого типа `competency/resource/product/service/tag` — список label и список code **в одинаковом порядке**). Удалённые из Stage 3 `icp_score`, `icp_coverage`, `icp_reason`, `financial_scale`, `scale_evidence`, `profile_sources` не восстанавливать.
5. Выполнить readback и [Classification QA](../classification-qa/SKILL.md): gate U, уникальные ID, ссылки, правильная семантика kind/code, сопоставление label/code. `PASS` ≠ владелец принял.
6. `projects.csv.owner_review_status` при пустом значении после QA может стать «Ожидает проверки», а «Принято»/«На доработку» — только владелец. Принятые значения не сбрасывать при обновлении.

**D30:** Для любого проекта создавай в `projects.csv` все пять пар колонок, включая `product/product_code` и `service/service_code`. Для product/service выделяй только прямо подтверждённые товары/услуги с evidence; не записывай услугу по факту продажи товара, при отсутствии доказательства оставь поле пустым и отметь `needs_enrichment`. Не заменяй неизвестное выдуманным значением.

**D31 — правило для всех пяти пар:** формируй `competency/competency_code`, `resource/resource_code`, `product/product_code`, `service/service_code`, `tag/tag_code` исключительно по фактическим `attributes.csv`. Если соответствующих строк `kind` нет — записывай **CSV-текст `NULL` в обе колонки**, без создания фиктивных `attributes.csv`-строк. При наличии подтверждённого факта без точного кода сохраняй реальный `label`, `code=OTHER`, evidence и proposal. **Не писать `NULL` в исходных атрибутах вместо неизвестного факта**. Для SQL-импорта явно преобразовывать буквальный `NULL` в настоящий NULL; не изменять другие пустые поля и статусы владельца.

**Отчёт:** число проектов, компетенций/ресурсов/тегов/других атрибутов, доказательств, новых кодов и QA; показать открытые вопросы. Никаких рейтингов, матчей, приглашений, публикаций.

[Workflow](../../../Collaborator/02-research/research-workflow-human-gates.md).

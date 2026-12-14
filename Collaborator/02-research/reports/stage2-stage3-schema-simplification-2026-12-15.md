# D29 — обновление Research и Structured Project Registry

**Дата:** 2026-12-15. **Статус:** выполнено, структурная/семантическая самопроверка PASS; приёмка владельцем профилей Stage 3 ещё не выполнена.

## Этап 2: Google Sheets

Рабочий [Research Registry](https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit): удалена прежняя колонка G «Масштаб — основание и источник». Колонка F «Масштаб (S1–S6)» технически осталась **пустой** у всех 15 проектов, валидация финансовых значений удалена. Актуально **25 колонок A:Y**; **U решение владельца**, V комментарий, W приглашения, O/P ICP, S/T приоритет, X/Y источники/дата. Пять текущих U=«Проверено» сохранены.

Перед изменением сделана [резервная копия](https://docs.google.com/spreadsheets/d/1niNLt5PK4cnn3aRySLAa9RdHAk1soQUhUOTHtHC2_AI/edit).

## Этап 3: GitHub

Упрощён [projects.csv](../data/structured-profiles/projects.csv) — 5 профилей, ровно такие поля:
`project_id,project_name,city,category,description,official_url,competency,competency_code,resource,resource_code,tag,tag_code,last_verified_at,classification_status,classification_qa_status,owner_review_status,source_research_url`.

Удалено: `icp_score`, `icp_coverage`, `icp_reason`, `financial_scale`, `scale_evidence`, `profile_sources`.

Три пары `competency/competency_code`, `resource/resource_code`, `tag/tag_code` — **человекочитаемая сводка** для каждого проекта. Одной позиции слева соответствует одна позиция справа (разделитель ` | `). Эти значения **генерируются из** [attributes.csv](../data/structured-profiles/attributes.csv), не вводятся вручную независимо от пофактной таблицы. [evidence.csv](../data/structured-profiles/evidence.csv) сохраняет подтверждения каждой записи по `evidence_id`.

**Фактические записи:** 43 атрибута (`tag=28`, `competency=5`, `resource=4`, `product=1`, `service=5`), 43 evidence. Ранее один `sales_channel:wholesale` имел отдельный `kind=sales_channel`; приведён к `kind=tag`, чтобы описательные торговые каналы классифицировались согласованно. Четырём ресурсам назначены пилотные описательные коды `resource:...`; [taxonomy.csv](../data/structured-profiles/taxonomy.csv) содержит 16 пилотных значений, статус `pilot_proposed` **не является утверждением production онтологии**.

**Новые значения `kind=tag`** теперь не требуют отдельного согласования Product Owner, но обязаны иметь первоисточник, уникальный смысл и пройти Classification QA. **Шесть ранее созданных заявок остаются** в [taxonomy-proposals.csv](../data/structured-profiles/taxonomy-proposals.csv), поскольку относятся к новым `kind=product/service`, а не к новым тегам. Их кодирование и возможное упрощение типов можно решать отдельно; заявок на новые `kind=tag` для этой партии нет.

## Самопроверка после изменений

- Google Sheets readback: **15 строк, 25 полей, F пустая у 15/15, U=«Проверено» для прежних 5/5**.
- GitHub CSV: все заголовки и ширины строк корректны, уникальные ID; **5 проектов, 43 атрибута, 43 evidence, 16 кодов taxonomy, 6 proposals**.
- Для каждого проекта пересобраны все пары `label/code` по `kind=competency/resource/tag`; несоответствий **0**.
- Ссылки `attribute.evidence_id → evidence.evidence_id`, `evidence.claim_ref → attribute.attribute_id`, `project_id` валидны: **0 сиротских записей**.
- `partner_availability=not_confirmed` у всех атрибутов; `owner_review_status=Ожидает проверки` у всех пяти, решения Product Owner не изменены.
- **QA PASS — автоматизированная структурная/контрактная самопроверка, не независимый внешний QA и не повторный аудит каждого исходного публичного утверждения.**

## Обновлённые инструкции

[Research Registry Contract](../research-registry-single-sheet-spec.md) · [Research Agent](../research-table-agent-guidelines.md) · [Research QA Skill](../../../.agents/skills/research-qa/SKILL.md) · [Stage 3](../structured-project-registry-stage3.md) · [CSV Contract](../data/structured-profiles/README.md) · [Taxonomy Governance](../stage3-taxonomy-governance.md) · [Decision Log D29](../../09-decisions/decision-log.md). Обновлены смежные операционные Skills и workflow. Архивные D11/D23 и отчёты старого запуска сохранены для аудита, но **не действуют** как инструкция.

**Следующий шаг:** владелец просматривает пять итоговых профилей и может принять или вернуть на доработку. Отдельно определить, следует ли объединять `product/service` в теги или хранить их отдельными `kind` — это **ещё не согласованное изменение**, в D29 его не выполняли. Никакого матчинг-рейтинга или приглашений.

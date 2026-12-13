# Structured Project Registry — контракт GitHub CSV (этап 3)

**Состояние:** схемы и пустые CSV созданы для пилота. **Профили реальных проектов не создаются**, пока нет Research Google Sheets V=«Проверено». Это операционные данные подготовки к продукту, а не production база.

**Входные и выходные Human Gates:** [сквозной workflow](../../research-workflow-human-gates.md). **Финальная приёмка владельцем** хранится в `projects.csv` → `owner_review_status`, отдельно от `classification_qa_status` (решение D28). Согласованы: `Ожидает проверки` (инициализируется после QA при пустом поле), `Принято` и `На доработку` (**только владелец**). Поле не сбрасывать при повторном Research/Classification; для существенно изменённого ранее принятого профиля нужен новый review владельца. [Runbook повтора и отчётов](../../research-automation-runbook.md).

## Файлы и ключи

- [projects.csv](projects.csv) — `project_id` уникален и должен существовать в Research Registry A с V=«Проверено» на момент последней санкционированной классификации.
- [attributes.csv](attributes.csv) — `attribute_id` уникален; `project_id` ссылается на `projects.csv`; `evidence_id` (если доказанный факт) ссылается на `evidence.csv`; формат `code` для тегов `namespace:value`, для компетенций — устойчивый идентификатор.
- [collaboration-cases.csv](collaboration-cases.csv) — `case_id` уникален; `project_id` ссылается на `projects.csv`; `evidence_id` обязателен при подтверждённом событии; роль `organizer/participant/unknown` не угадывать.
- [evidence.csv](evidence.csv) — `evidence_id` уникален, `project_id` ссылается на `projects.csv`, `claim_ref` = `attribute_id` / `case_id` / `project_id`, URL/локатор/дата/status для проверяемых фактов. Не создавать свидетельство без реально просмотренного источника.
- [taxonomy.csv](taxonomy.csv) — `code` уникален в своём `kind`, `namespace` для тегов, `status` = `pilot_proposed` или `approved` / `deprecated`. `pilot_proposed` не равно официально согласованному словарю. **Пустой словарь на старте**: v0.2 остаётся читаемым Markdown-источником; заполнять значения только при пилотном выделении фактов.
- [taxonomy-proposals.csv](taxonomy-proposals.csv) — `proposal_id` уникален, заявка на `OTHER`, не итоговое решение.

## Поля файлов (точный порядок)

### projects.csv

`project_id,project_name,city,category,description,official_url,icp_score,icp_coverage,icp_reason,financial_scale,scale_evidence,profile_sources,last_verified_at,classification_status,classification_qa_status,owner_review_status,source_research_url`

### attributes.csv

`attribute_id,project_id,kind,code,label,original_text,evidence_id,evidence_status,partner_availability,constraints,taxonomy_version,classification_status`

`kind`: `competency`, `resource`, `tag`, `need`, `product`, `service`, `sales_model`, `sales_channel`, `distribution`, `sales_capability`, `scale_dimension`, `operation`. `evidence_status`: `official_verified/public_other/inferred/unverified/conflicting`. Для подтверждённой доступности партнёрам — только с отдельным proof; по умолчанию `not_confirmed`.

### collaboration-cases.csv

`case_id,project_id,case_label,participants,project_role,result,event_date,evidence_id,evidence_status,comments`

Отсутствие публичных кейсов не означает, что коллабораций нет.

### evidence.csv

`evidence_id,project_id,claim_ref,claim_text,source_url,source_locator,source_type,observed_at,checked_at,evidence_status,limitations`

Источник должен описывать именно субъект и факт; поиск по ссылке или агрегатор сам по себе недостаточен для сильного claim.

### taxonomy.csv

`kind,namespace,code,label,definition,aliases,status,version,decision_ref,updated_at`

Не использовать коды, выведенные агентом, в `approved` без решения владельца; `pilot_proposed` — только для экспериментального сопоставления, а не для подтверждённой онтологии.

### taxonomy-proposals.csv

`proposal_id,kind,proposed_code,namespace,definition,aliases,example_project_id,source_evidence_id,reason,overlap_with,qa_status,owner_decision,decision_date,affected_project_ids`

## Обязательные правила целостности

1. `project_id` точное значение из Research Google Sheets A, без перенумерации; `project_id` отсутствующий в Research — ошибка.
2. При записи проанализировать **актуальную** Research Sheet V; нельзя автоматически переносить строку только по старому CSV.
3. Для подсчёта `icp_score` использовать **только** исходные Research P/Q, без вычисления нового рейтинга: при coverage<4/4 score пуст.
4. Каждый `attribute_id` и `case_id` уникален; подтверждённый атрибут/кейс связан с `evidence_id`; ссылка в `evidence.csv` действительно проверялась.
5. `code=OTHER` только с `original_text`, source и предложением в `taxonomy-proposals.csv`; не маскировать это значением существующего кода.
6. `classification_qa_status` = `PASS`/`NEEDS_REVIEW`/`BLOCKED`; исследовательский QA предыдущего этапа — другой результат.
7. **`owner_review_status`** = `Ожидает проверки` / `Принято` / `На доработку`; `Принято`/`На доработку` пишет исключительно Product Owner, а после QA разрешается впервые выставить только `Ожидает проверки` в пустом поле. Нельзя автоматически менять уже принятые решения.
8. `classification_status` = `draft`/`qa_review`/`ready_for_owner_review` или `blocked`; не считать `ready_for_owner_review` разрешением на публикацию.
9. Не хранить `research_priority`/Matching-score/универсальную оценку качества бренда; не писать в Google Sheets V/W/X.
10. Изменение смысла существующих кодов и добавление новых — через [регламент](../../stage3-taxonomy-governance.md) с owner gate.

## Расширение и QA

[Общий контракт третьего этапа](../../structured-project-registry-stage3.md); [таксономия v0.2](../../competency-tag-taxonomy-v02.md); [Classification QA](../../../../.agents/skills/classification-qa/SKILL.md). Все текущие CSV содержат только заголовки: это не подтверждённые данные о брендах.

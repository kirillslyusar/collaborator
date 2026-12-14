---
name: classification-qa
description: QA типизированных атрибутов Collaborator Stage 3, сопоставления competency/resource/product/service/tag с code, доказательств, таксономии и Human Gate.
---

# Classification QA — Stage 3

**AGREED D29:** цель таблицы — характеризующие проект атрибуты, а не ICP/масштаб. Актуальная Research Google Sheet: **A ID, U решение владельца «Проверено»**. Проверять каждый раз live, не по старым V.

## Проверить
1. В Research каждому `projects.csv.project_id` соответствует **текущий U=«Проверено»**, нет дублирующихся ID.
2. В `projects.csv` **нет** полей `icp_score/icp_coverage/icp_reason/financial_scale/scale_evidence/profile_sources`. Есть `competency/competency_code`, `resource/resource_code`, `product/product_code`, `service/service_code`, `tag/tag_code` и сохранены owner-поля/identity.
3. Проверять наличие **всех пяти пар колонок** у каждого проекта (competency/resource/product/service/tag). Значение `product/service` допускается только с доказательством, отсутствующее не выдумывать; неподтверждённая группа требует **`NULL/NULL`** и указания пробела в отчёте QA, не утверждения «услуг нет».
4. Сводные значения `projects.csv` побуквенно пересобираются из `attributes.csv` соответствующих `kind`, **один label соответствует одному code в том же порядке**; пустая выборка `kind` = обе колонки сводной пары должны содержать буквальный `NULL`, **не отрицание факта**.
5. Каждый отдельный атрибут имеет уникальный `attribute_id`, допустимый `kind`, непустой code (или `OTHER` + proposal), `label`, источник `evidence_id`. Смысл кода соответствует факту, `tag` не превращается в компетенцию по отрасли.
6. В `evidence.csv` все `claim_ref` и project_id связаны, URL поддерживают исходный факт. Недоступность/конфликт явно отмечены, не изображать подтверждение.
7. `resource`: существование ≠ доступность для партнёров; default `not_confirmed`. Продажа собственных товаров не становится дистрибуцией чужих товаров.
8. Новые **значения `tag`** можно добавлять без Owner approval, но только после обнаружения дублей/aliases, привязки к evidence и Classification QA, с записью в `taxonomy.csv` как пилотного значения. Новый смысл компетенции, услуги, продукта или ресурса — proposal/review, не автоматическая продуктовая онтология.
9. Кейсы в `collaboration-cases.csv` подтверждаются участниками, датой и ролью. Отсутствие кейса не означает отсутствие прошлых коллабораций.
10. `owner_review_status` не назначен агентом «Принято»/«На доработку». Research U/V/W не изменены.
11. Общий рейтинг, мэтчи, приглашения, публикации отсутствуют.

**D31 — обязательные негативные проверки:** (a) нет записей `kind` → `NULL/NULL`; (b) одна сторона `NULL`, другая известна → ошибка; (c) известный `label` и `code=OTHER` → допустимо только с evidence и taxonomy proposal; (d) буквальный `NULL` не является ни тегом, ни SQL NULL до ETL; (e) **не создавать атрибут с `label/code=NULL` в `attributes.csv`**; (f) не превращать `OTHER`, `not_confirmed` или `NEEDS_REVIEW` в `NULL`. При наличии фактов в `attributes.csv` сводные списки обязательны и должны совпадать.

## D32 — Quality Gate для пробелов и города

- Все пять kind проверяются **содержательно**. Для каждого оставшегося NULL нужен след целевого поиска, фактически проверенные страницы, причина отсутствия доказательств и следующий способ проверки. Наличие NULL/NULL само по себе не означает полноту Research.
- Город считается исследованным только при заполненных city, city_evidence_url и city_basis. База команды, производство, юридический адрес, магазин и историческое место — разные факты. Только город доставки или историческое место без современной проверки => QA NEEDS_REVIEW, даже при непустом city.
- Structural QA (совпадение IDs, связей, агрегатов) отделять от semantic Research QA. Сведения от сторонних источников и устаревшие интервью отмечать ограничением, не выдавать за текущую деятельность.

**PASS** при достаточной доказательности, целостных связях и корректных кодах, **NEEDS_REVIEW** при подтверждённых семантических/источниковых проблемах, **BLOCKED** при отсутствии owner gate/Research/доступа. Выдавать `project_id, table, row_key, field, severity, observed, required_fix`. Если QA выполняется в том же AI-контексте — `self_check`, не независимый аудитор.

[Stage 3](../../../Collaborator/02-research/structured-project-registry-stage3.md) · [CSV контракт](../../../Collaborator/02-research/data/structured-profiles/README.md).

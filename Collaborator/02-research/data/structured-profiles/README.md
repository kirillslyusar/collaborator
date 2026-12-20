# Structured Project Registry — текущий контракт Stage 3

**D71 (20.12.2026):** обязательный [контракт действующей таблицы и правила перехода](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-automation-runbook.md#d71--единая-рабочая-google-sheet-перенос-интерфейса-d55d58-20122026). Исторические координаты и указания до переноса ниже не применять; при конфликте STOP.

**AGREED D29 (2026-12-15):** цель Stage 3 — **подобрать и сохранить характеристики каждого проекта** с проверяемыми источниками. Удалены из `projects.csv` поля `icp_score`, `icp_coverage`, `icp_reason`, `financial_scale`, `scale_evidence`, `profile_sources`. Они остаются историческими данными Research/отчётов, не атрибутами проектного профиля. Уровень масштаба больше не оценивается.

## Файлы и связи

- **[projects.csv](projects.csv)** — ровно 1 строка на `project_id` с identity, удобным **сводным перечнем** компетенций, ресурсов, продуктов, услуг, тегов и кодов, QA/приёмкой. Значения в сводных колонках **производные** от `attributes.csv`; не редактировать отдельно.
- **[attributes.csv](attributes.csv)** — основной источник истины по характеристикам: **одна характеристика = одна строка** с `kind`, `code`, `label`, `original_text`, `evidence_id`. Один проект может иметь сколько угодно характеристик одного вида.
- **[evidence.csv](evidence.csv)** — подтверждения каждой характеристики по `evidence_id`, включая ссылку, утверждение и статус проверки.
- **[taxonomy.csv](taxonomy.csv)** — словарь используемых кодов и смыслов. `pilot_proposed` не является утверждённым production-стандартом. **D33:** агент может добавлять новые пилотные коды всех пяти kind без owner gate, **только после семантического поиска во всём общем реестре** и QA. `status=pilot_agent_created` — исследовательский, не production.
- **[taxonomy-proposals.csv](taxonomy-proposals.csv)** — предложения **новых смыслов для компетенций, продуктов, услуг или ресурсов**, если нужна отдельная проверка/решение; исторические заявки сохраняются. Исторические заявки используются для аудита reuse/new; новые пилотные коды всех пяти kind теперь создаются агентом по D33 без поштучного согласования владельца.
- **[collaboration-cases.csv](collaboration-cases.csv)** — только доказанные конкретные партнёрства с ролями и ссылками, не выдумывать их отсутствие.

## Точные колонки

### projects.csv

`project_id,project_name,city,city_evidence_url,city_basis,category,description,official_url,competency,competency_code,resource,resource_code,product,product_code,service,service_code,tag,tag_code,last_verified_at,classification_status,classification_qa_status,owner_review_status,source_research_url`

`competency/resource/product/service/tag` = человекочитаемые названия, разделённые ` | `; рядом одноимённые колонки `*_code` с кодами в **том же порядке**. Это **сводка для просмотра**, а не табличная нормализация. При добавлении атрибутов пересобрать обе колонки из `attributes.csv`. Если для `kind` **не найдено подтверждённых записей**, в обеих сводных колонках этой пары ставить буквальный `NULL` (D31).

### attributes.csv

`attribute_id,project_id,kind,code,label,original_text,evidence_id,evidence_status,partner_availability,constraints,taxonomy_version,classification_status`

**Разделение:** `kind=competency` — доказанное действие и результат; `resource` — подтверждённый актив/доступ, но доступность для партнёрства отдельно; `tag` — описательное свойство (отрасль, формат, география, модель, канал); `product` — физический результат; `service` — услуга для клиента. Остальные kind `need`, `sales_model`, `sales_channel`, `distribution`, `sales_capability`, `scale_dimension`, `operation` используются только если соответствующий факт реально найден. Не путать tag с competency, факт производства со свободной мощностью, наличие B2B-страницы с услугой дистрибуции чужих товаров.

**`code`** — устойчивый машиночитаемый идентификатор характеристики (`PROD_COSMETICS`, `resource:rented_lab_access`, `sector:beauty`). `label` — название для пользователя. `OTHER` допустим только если доказанный факт нельзя однозначно классифицировать даже после семантического поиска/QA, а не из-за отсутствия кода; `original_text` и `evidence_id` обязательны. `partner_availability=not_confirmed` по умолчанию.

### evidence.csv

`evidence_id,project_id,claim_ref,claim_text,source_url,source_locator,source_type,observed_at,checked_at,evidence_status,limitations`

### taxonomy.csv

`kind,namespace,code,label,definition,aliases,status,version,decision_ref,updated_at`

### taxonomy-proposals.csv

`proposal_id,kind,proposed_code,namespace,definition,aliases,example_project_id,source_evidence_id,reason,overlap_with,qa_status,owner_decision,decision_date,affected_project_ids`

### collaboration-cases.csv

`case_id,project_id,case_label,participants,project_role,result,event_date,evidence_id,evidence_status,comments`

## Процесс и проверки

1. Только live Research `2. Проекты!U=Проверено` (A — ID); это **допуск к классификации**, а не согласие бренда.
2. Извлечь факты Research по URL, разграничить kind, определить code и status, добавить evidence. Для всех пяти kind сначала искать соответствие всему `taxonomy.csv` и aliases, затем использовать существующий code или создать новый пилотный с определением/QA по D33 **без owner approval**. Изменение значения существующего кода требует отдельного контролируемого пересмотра.
3. Сохранить `attributes.csv` и `evidence.csv`, пересобрать `projects.csv` из атрибутов, проверить уникальные ID, полноту codes и совпадение пяти пар label/code.
4. Проверить Classification QA (PASS / NEEDS_REVIEW / BLOCKED). `owner_review_status` = `Ожидает проверки` после QA (если пусто); `Принято`/ `На доработку` — только владелец.
5. Не создавать рейтинг, матчи, приглашения или публикации без отдельных решений. Исторический financial scale и ICP не добавлять в Stage 3.

[Research Runbook](../../research-automation-runbook.md) · [Classification QA](../../../../.agents/skills/classification-qa/SKILL.md).

**D30 (2026-12-15):** `product` и `service` — самостоятельные `kind`, а не `tag`. В `projects.csv` каждый проект имеет колонки `product/product_code` и `service/service_code`. Заполнять только подтверждёнными фактами с evidence, и **не выдумывать услугу** по наличию каталога; пара `service= NULL` и `service_code= NULL` значит «не установлено в текущем исследовании», а не «услуг нет». Исторические миграции и предложения сохраняются в Git и evidence.

## D31 — единое правило неизвестных значений (AGREED, 2026-12-15)

**Только для пяти сводных пар характеристик** в `projects.csv`: `competency/competency_code`, `resource/resource_code`, `product/product_code`, `service/service_code`, `tag/tag_code`. Если для проекта не существует доказанного атрибута соответствующего `kind` в `attributes.csv`, писать **строго буквальную строку `NULL` в обоих столбцах пары** (не пустую ячейку, не `0`, не `Нет`, не `false`). При появлении источника заменять пару фактическими значениями и кодами. Другие пустые поля (`city`, `owner_review_status`, даты, необязательные metadata, существующие CSV) **не мигрировать массово** этим правилом.

**Семантика:** `NULL` = характеристика не установлена или недостаточно подтверждена; **это не утверждение отсутствия**. `OTHER` применяется **только когда факт установлен и имеет evidence, но точный код таксономии пока не определён**. Допустимо `label=«Переводные временные татуировки»`, `code=OTHER`, с обязательным `taxonomy-proposals.csv`. Недопустимы `label=NULL/code=OTHER`, `label=«нет»/code=NULL` и `label=NULL/code=«подтверждённый_код»`.

**Сериализация / дальнейшая БД:** в исходном CSV `NULL` — **текстовый маркер**, не SQL NULL. ETL/импорт обязан явно преобразовать точную строку `NULL` **в настоящий SQL NULL** для пяти сводных пар; не превращать строку `OTHER` в null. В приложении можно выводить «Не установлено». Для списков нескольких значений используем ` | ` только когда атрибуты есть; `NULL` не смешивать с элементами списка. **В `attributes.csv` при отсутствии факта не создавать фиктивную запись с `kind`/`code=NULL`**: пустая выборка по kind означает неизвестное для сводного профиля.

**QA:** у каждой пары либо оба поля равны буквальному `NULL`, либо обе стороны непустые и поэлементно соответствуют доказанным `label/code` в `attributes.csv`. У пары `label` (известно) / `code=OTHER` должен быть source и taxonomy proposal. Не смешивать пять сводных маркеров со статусами QA или доступности партнёрам (`partner_availability=not_confirmed`).

## D32 — география и доисследование (AGREED, 2026-12-15)

Для **каждого** профиля обязательны `city`, `city_evidence_url`, `city_basis`. Поле `city` содержит лучший найденный географический ориентир. Поле `city_basis` сообщает, **какой именно факт доказан**: текущая база бренда `brand_declared`, местонахождение производства `current_production_base`, юрадрес `legal_entity_city`, производитель из декларации `registered_manufacturer_city`, розничная география `retailer_declared_brand_city`, историческое базирование `historical_brand_base`, только продажи `sales_city_only` и т. п. **Это разные факты, которые нельзя считать эквивалентными.** Если найден лишь слабый или исторический ориентир, у профиля `classification_qa_status=NEEDS_REVIEW` и в отчёте указан следующий способ проверки. Текущую базу или фабрику из этого не выводить.

Каждый цикл Stage 3 выполняет **Gap Analysis → целевой Research → повторную Classification → QA** по пяти парам `kind/code` и городу. Для каждого оставшегося `NULL/NULL` в отчёте указать, какие страницы проверены и почему доказательство не получено. Не подменять отсутствие данных нулём; подтверждённый факт без кода оставлять `OTHER` с evidence/proposal. QA по связям (structural) не тождественен смысловой полноте (semantic). [Отчёт пилотного повторного исследования](../../reports/stage3-gap-city-refresh-2026-12-15.md).

## D33 — reuse-first (AGREED, 2026-12-15)

**Общий реестр кодов — `taxonomy.csv`.** Для всех пяти kind алгоритм: факт+evidence → определить kind → загрузить весь общий реестр и алиасы → сопоставить смысл/объект/действие/уровень абстракции/ограничения → **переиспользовать эквивалентный code** (label может отличаться по-русски) → **только если эквивалента нет, создать новый код** со статусом `pilot_agent_created`, определением, происхождением и проверкой дублей. Исключительный `OTHER` — неразрешимая семантическая неопределённость. Существовавшие заявки в `taxonomy-proposals.csv` сохраняются для аудита; у обработанных заявок меняется `qa_status` на `agent_reused_existing_code` или `agent_created_pilot_code`, поле `owner_decision` не заполняется за владельца. Пилотные коды не означают финального утверждения продуктовой онтологии.

## D34 — семантическая очистка без потери истории (AGREED, 2026-12-15)

После выборочного QA D33 выявлены дубли и неверные границы между resource/service/tag. **Историю не удалять**: все прежние `attribute_id`, `evidence_id`, `taxonomy-proposals.csv` остаются. Для ранее ошибочного/устаревшего факта использовать в `attributes.csv.classification_status`:
- `excluded_semantic_duplicate` — факт уже представлен активным атрибутом другого типа либо не доказан как самостоятельный ресурс.
- `historical_unverified` — исторический источник без подтверждения актуальности; оставляется в хранилище, но **не включается в активный профиль**.
- `excluded_semantic_unsupported` — не подтверждён смысл утверждения, требует нового исследования.

**Правило агрегации Stage 3:** при формировании пяти пар в `projects.csv` фильтровать по `project_id` и `kind` и **исключать** записи со всеми тремя статусами выше. Не включать исключённые записи в подсчёты/сигналы Match, не создавать им `NULL`-фактов; если активных атрибутов `kind` не осталось — `NULL/NULL` (D31). `classification_qa_status=NEEDS_REVIEW` использовать при существенном источниковом/семантическом пробеле, даже когда структура корректна.

Для `taxonomy.csv`: `pilot_deprecated_*` — исторический/не назначаемый новым фактам код; `pilot_requires_current_evidence` — допустимый тип, но устаревшие подтверждения не делают ресурс текущим. Изменение определения многоразового кода требует проверки всех его использований; deprecated code не удаляется, чтобы осталась миграционная история.

История исправлений: [отчёт QA](../../reports/stage3-semantic-fixes-2026-12-15.md). Не считать производственные ресурсы доступными партнёру, пока `partner_availability=not_confirmed`.


## D47/D48 — единые сегменты (AGREED)
Обязательный контракт: `Collaborator/02-research/data/structured-profiles/README-segments.md`. Читать актуальные segments.csv, segment-groups.csv, segment-attribute-links.csv и segment-proposals.csv. Reuse-first; основной по фактической деятельности, дополнительные только подтверждённые; NULL при неопределённости, при отсутствии подходящего кода также предложение. Новый активный сегмент только после утверждения владельцем, в отличие от D33 для атрибутов. Stage 3: отдельная таблица project-segments.csv, одна строка на ID; прежняя схема projects.csv сохраняется.

## Дополнительные правила семантики и аудита
При входе проверить identity и Research QA; неподтверждённые факты не переносить. Новые коды должны быть повторно используемыми типами, не именами брендов или городов. Проверять прежние proposals и коды текущего запуска; aliases дополнять только безопасными синонимами. Фиксировать reuse/new/needs_review и matched_code. Исправление смысла существующего кода по поручению владельца требует impact analysis всех использований. Оптовый каталог не доказывает выделенный ресурс; услуга не доказывает свободную мощность; приём упаковки — экологическая практика, если нет отдельной услуги; историческое интервью не доказывает текущую команду. Услуга — подтверждённое предложение или работа для внешнего получателя, прайс не обязателен. Перед NULL проверять каталог, сертификаты, B2B, интервью, кейсы, обучение, аренду и индивидуальные заказы; не задваивать услугу по формату и результату. QA проверяет уникальность kind+code в словаре и соответствие evidence, отдельно от приёмки.

**D55 (AGREED, граница целевого workflow):** Целевой интерфейс отображения Stage 3 и QA & Review описан в [Research Runbook](../../research-automation-runbook.md). CSV сохраняют роль версионированного источника фактов; D71 Gate 3 — единственный owner input в «3. Structured Profiles» V, CSV статус отражает обработанное решение; тестовые решения в копии таблицы не меняют QA, evidence или приёмку.

**D57 (AGREED, целевая модель):** Stage 3 наследует ссылку на актуальную версию Network Contribution из Research (или маркированную предварительную оценку Discovery); не вычисляет самостоятельный приоритет и не повышает QA. Это связанная оценка, не факт и не новый физический столбец `projects.csv` до принятия миграции D53. [Runbook](../../research-automation-runbook.md).

**D58 (AGREED):** D58: новая существенно изменённая версия профиля требует повторного owner review; прежнее решение сохраняется исторически. QA и допуск отдельно; не менять действующие CSV до D53.

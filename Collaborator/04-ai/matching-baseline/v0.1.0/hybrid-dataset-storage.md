# Matching Experiment — структура данных v0.1

**D72 · AGREED · 20.12.2026 · Issue #3.** Экспериментальный контур, не production и не изменение AI-02 v0.2.0. [Google Sheet](https://docs.google.com/spreadsheets/d/1P3NmxOJvVDICTOMneTxogFLL-m8Sfvpjh3NW33PiwNk/edit) · [Основной Research / Matching Review](https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit#gid=23003).

## Решения DS-01–DS-06

- DS-01: разделяем объективный профиль (Competency, Resource, Product, Service, Tag, evidence), заявленные намерения/предпочтения, ограничения, контекст пары, события, результаты и оценки рекомендаций. Реальный профиль остаётся в принятом D52 источнике.
- DS-02: множественный выбор целей и форматов, интересы по тегам/категориям; отсутствующее значение не означает отказ. Использовать справочники MB-02, не создавать новые категории профиля.
- DS-03: журнал поведенческих событий с actor/target, временем, рекомендацией и при наличии идеей, приглашением и сотрудничеством. События не являются текущими весами Fit; будущая проверка связи с outcome, без обучения или назначения весов сейчас.
- DS-04: семь логических таблиц с идентификаторами и ссылками; первичная версия в Google Sheets, не физическая БД.
- DS-05: отдельная экспериментальная таблица; основной Research не изменяется.
- DS-06: малые dev-сценарии с реальными проектами и явно синтетическими входами для продуктового review; это не полный Hybrid/Synthetic Dataset D41–D45, не benchmark, не holdout и не доказательство реального намерения.

## Схема листов

Заголовки в строке 6, данные с 7. Имена полей приводятся как в Google Sheets. Dropdown-перечни ниже — коды экспериментального хранилища, не изменение перечислений контракта.

### Scenarios — Сценарии эксперимента

Поля: `scenario_id`, `Название`, `Режим`, `dataset_mode`, `project_a_id`, `project_b_id`, `profile_snapshot_ref`, `version`, `split`, `status`, `Гипотеза / ожидаемое поведение`.
- Режим: `exploration`, `intent_based`.
- dataset_mode: `hybrid`, `synthetic`.
- split: `dev`, `holdout`.
- status: `draft`, `ready`, `blocked`, `evaluated`.

### Intent & Preferences — Цели и предпочтения

Поля: `declaration_id`, `scenario_id`, `project_id`, `Тип`, `value_code`, `Параметр`, `state`, `origin`, `source_ref`, `Приоритет (опц.)`, `Комментарий`.
- Тип: `goal`, `format`, `interest`, `geography`, `audience`.
- state: `declared`, `unknown`.
- origin: `synthetic`.

### Constraints — Ограничения сотрудничества

Поля: `constraint_id`, `scenario_id`, `project_id`, `constraint_type`, `Параметр / объект`, `hard`, `state`, `origin`, `source_ref`, `Комментарий`.
- constraint_type: `direct_competitors`, `excluded_sectors`, `geography`, `forbidden_formats`, `resource_unavailable`, `timelines`, `production`, `legal_contractual`.
- hard: `true`, `false`.
- state: `declared`, `unknown`.
- origin: `synthetic`.

### Pair Context — Контекст конкретной пары

Поля: `observation_id`, `scenario_id`, `project_a_id`, `project_b_id`, `Критерий`, `subject_ref`, `Значение / состояние`, `origin`, `source_ref`, `Основание / комментарий`.
- Критерий: `condition`, `constraint`, `direct_competitor`, `market_overlap`, `audience_overlap`, `organization`, `geography`, `audience`, `aesthetic`, `format_preference`, `geography_preference`, `audience_preference`, `resource_availability`.
- origin: `real`, `synthetic`.

### Behavior Events — Поведенческие события

Поля: `event_id`, `scenario_id`, `actor_project_id`, `target_project_id`, `event_type`, `occurred_at (ISO)`, `recommendation_id`, `rank_at_show`, `idea_id`, `invitation_id`, `collaboration_id`, `value`, `reason`, `origin`, `source_ref`.
- event_type: `recommendation_shown`, `idea_shown`, `profile_opened`, `idea_viewed`, `active_study`, `deep_scroll`, `repeat_visit`, `social_click`, `partner_saved`, `idea_saved`, `ai_discussion`, `idea_selected`, `hidden`, `not_interested`, `complaint`, `proposal_draft`, `invite_sent`, `invite_viewed`, `invite_accepted`, `invite_declined`, `invite_expired`, `match`, `collaboration_started`, `collaboration_completed`, `collaboration_cancelled`, `repeat_collaboration`, `recommendation_feedback`, `idea_feedback`, `outcome_feedback`.
- origin: `synthetic`.

### Collaboration Outcomes — Результаты сотрудничества

Поля: `outcome_id`, `scenario_id`, `collaboration_id`, `project_a_id`, `project_b_id`, `recommendation_id`, `idea_id`, `outcome_type`, `occurred_at (ISO)`, `event_refs`, `origin`, `source_ref`, `Комментарий`.
- outcome_type: `match`, `started`, `completed`, `cancelled`, `repeat_collaboration`.
- origin: `synthetic`.

### Matching Evaluation — Оценка рекомендаций

Поля: `evaluation_id`, `scenario_id`, `run_id`, `algorithm_version`, `project_a_id`, `project_b_id`, `idea_id`, `Место`, `RankScore`, `Compatibility`, `Functional A`, `Functional B`, `Intent A`, `Intent B`, `Semantic A`, `Semantic B`, `Context A`, `Context B`, `Coverage (0–1)`, `Competition Risk`, `Готовность`, `Идея`, `Почему предложено`, `Выгода A`, `Выгода B`, `Условия / риски`, `Основания / rule_ids`, `origin`, `Решение владельца`, `Комментарий владельца`.
- Competition Risk: `no_signal`, `low`, `medium`, `high`, `unknown`.
- Готовность: `unknown`, `met`, `not_met`.
- origin: `hybrid`, `synthetic`.
- Решение владельца: `Интересно`, `Неинтересно`, `На доработку`, `Отложить`.

## Правила проверки при последующем импорте

- Уникальные идентификаторы строк; scenario_id должен существовать; project_id должен соответствовать сценарию, A/B различны. Одна декларация — один код; дедупликация по scenario/project/тип/код/параметр. Несколько целей/форматов допускаются. Коды goal/format/interest сверять с [dictionaries.json](dictionaries.json) и [tag-classification.json](tag-classification.json). Остальные параметры валидировать по применимым справочникам; unknown не превращать в false или 0.
- Происхождение и source_ref обязательны для заполненного наблюдения/декларации/события/outcome. Реальное наблюдение требует проверяемого источника и подтверждённого статуса по действующему контракту; синтетическое не использовать как evidence реального факта. hard — логический признак при конвертации; незаполненное ограничение не означает разрешение. 
- Время событий и outcome — ISO 8601 с зоной; события привязаны к показу и позиции, если применимо. Пропущенный ответ не равен отказу; факт взаимного интереса нужен для match, outcome с origin=synthetic не настоящий мэтч. Сохранять историю; входы очередного запуска фиксировать до outcome, избегать утечки целевого события в признаки.
- В Matching Evaluation origin означает режим экспериментального набора (hybrid/synthetic), не origin поля контракта. Одна строка на идею, score относится к паре/запуску; не пересчитывать его за количество идей. Место выставлять только по фактическому ранжированию, неизвестные баллы оставлять пустыми. Score/Compatibility/Fits 0–100, Coverage 0–1; Competition Risk и готовность отдельно. Идея/выгода каждой стороны/риски — гипотезы до подтверждения. Идентификатор запуска и версия алгоритма обязательны для оценок. Решение владельца — продуктовая оценка идеи, не событие пользователя.
- split=dev для текущих трёх сценариев; holdout не создан. Не применять эти примеры для оценки генеральной точности, подбора и независимой проверки на тех же данных или обучения.

## Реализация и блокер

Существующий AI-02 v0.2.0 допускает hybrid envelope, но валидатор `validate.py` требует совпадения origin намерения/поведения и origin проекта (`BEHAVIOR_OR_INTENT_ORIGIN`). Поэтому реальные D52 профили с синтетическими декларациями можно хранить и обсуждать в отдельной таблице, но нельзя передавать их в текущий engine как валидный смешанный payload. Статус автоматического intent-based запуска по таким данным: **BLOCKED_HYBRID_ORIGIN**. Не менять origin реальных профилей, не повышать QA, не обходить контракт. Возможность отдельного полностью синтетического fixture на основе абстрактных кейсов или отдельное согласование адаптера/контракта — OPEN, не реализованы.

На 20.12.2026: 3 draft dev-сценария Pure Sense × Viamore, Смена, Незримая опора; 7 синтетических деклараций только в S001. Остальные пять листов — пустые шаблоны. Никаких придуманных score, событий и outcome. Риск конкуренции в S003 — гипотеза, не факт о проектах. Google Sheets — обычные диапазоны с фильтрами и dropdown, не native table objects. После импорта readback заголовков 7/7, 3 сценариев и 7 деклараций; контрольные dropdown проверены. Сквозная валидация/прогон не выполнены.

Далее: продуктовый review сценариев, дополнение деклараций и контекста с явной маркировкой origin; согласование способа валидного intent-based dev-прогона. MB-R05–R08 остаются PROPOSED; текущий скоринг D64–D70 не меняется. Issue #3 открыт.

## Выполнение малого dev-прогона (20.12.2026)

[Отчёт D72](reports/d72-synthetic-dev-v0.1/README.md): три исходных hybrid сценария и три отдельные полностью синтетические аналога. Реальные строки score пусты, synthetic вычислены кодом, третий исключён до Fit. 102 декларации, 9 ограничений, 40 наблюдений, 10 строк продуктового review. Блокер hybrid воспроизведён; Q21 остаётся OPEN. Контракты, веса, исходные профили без изменений.

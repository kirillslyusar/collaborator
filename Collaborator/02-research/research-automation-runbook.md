# Research Automation — исполняемый контракт этапов 1–3

**AGREED D29 (2026-12-15):** Research Google Sheet A:Y (25 колонок), **финансовый масштаб не исследуется и F не заполняется**, этап 3 описывает атрибуты `kind/code` без score и масштабов. Отчёт после каждого этапа обязателен; Human Gates сохраняются. **Рабочий автономный runner пока не создан** — Issue #6.

## Роли
- Research Orchestrator — координация последовательности и остановок, снимки/диффы, отчёты, не подменяет владельца.
- Discovery Agent — новые/исторические 20 кандидатов, identity, Screening, дедуп.
- Research Agent + Skills — полноценная проверка по выбранным ID в [Google Sheets](https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit), C1–C4, evidence и QA.
- Classification Agent + Classification QA — типизированные характеристики (competency/resource/tag/product/service...) с code и evidence в GitHub, сводка `projects.csv`.

## Полное обновление (refresh_from_sources)

1. Владелец явно поручает запуск, определяет источник/объём; нельзя начинать фоном.
2. До записи snapshot рабочей Google Sheet, GitHub SHA/CSV, список ID; фиксировать `run_id` и изменения. Из архива брать только кандидатов и историю, подтверждать текущие факты заново.
3. **Stage 1:** актуализировать только фактически перепроверенные Discovery ID, без перенумерации и автоматического merge. Отчёт 1 → **STOP Gate 1** на выбор владельца.
4. **Stage 2:** только выбранные ID, Research A:Y. Оценить C1–C4 в **O/P**, приоритет S/T, источники X/Y, не заполнять F. **U/V/W никогда не записывать агентом**. Уникальный ID, readback и Research QA, отчёт 2 → **STOP Gate 2**, владелец выставляет U=«Проверено».
5. **Stage 3:** перечитать live U; только «Проверено». Из Research подтвердить факты, записать `attributes.csv` / `evidence.csv`; `projects.csv` автоматически агрегирует competency/resource/product/service/tag label+code. Сохранять неизменными `owner_review_status` и принятые ранее решения. Кодирование, Gap Analysis, география и QA — по [контракту Stage 3](data/structured-profiles/README.md). После QA/readback обновить Network Intelligence по [методологии](network-intelligence.md) до Gate 3. Отчёт 3 → **STOP Gate 3**.
6. При ошибках внешнего источника, конфликте SHA/ID/owner или невозможности достоверного readback — `BLOCKED` и отчёт; откат по проверенному снимку без затирания параллельных правок.

## Сводный шаблон короткого отчёта

```
Этап: N · run_id: ... · статус: PASS / NEEDS_REVIEW / BLOCKED / WAITING_OWNER
Обработано: ...; добавлено/обновлено: ...
Источник и evidence: ...; проверка QA и gaps: ...
GitHub/Google Sheet и diff: ...
Следующее решение владельца: [ID / U=Проверено / финальная приёмка]
```

**Запреты:** не менять owner U/V/W, не создавать Matches, не публиковать профили и приглашения, не вводить рейтинг или оценку финансов. Исторические financial scale и ICP не включать в Stage 3 профиль. QA одного AI-контекста честно маркировать `self_check`.

[Stage 3 CSV](data/structured-profiles/README.md).

## Ручная команда синхронизации — согласованный шаблон использования

**«Collaborator: Синхронизируй этап 2 → 3»** — проверить актуальную Research Google Sheet «Проекты»!U, выбрать только `Проверено` и не существующие в Stage 3 `project_id`, повторно проверить первоисточники по ним, записать 5 пар характеристик/кодов (NULL/OTHER по D31), отдельные evidence, Classification QA и короткий отчёт. **Не переписывать ранее созданные Stage 3 профили и не изменять U/V/W.** Остановиться на финальном Owner review; изменение Google Sheet без команды не запускает фоновый процесс.

Для повторного анализа уже созданного Stage 3 профиля использовать отдельную команду **«Collaborator: обнови этап 3 для COL-xxxx»**: перед изменениями сравнить старые факты и источники, выполнить safe update и QA, сохранённые owner decisions не аннулировать.



## Discovery и обратная связь
D49: стандартная партия 20. Контролируемый тест D47 — 10 существующих + 10 внешних, сверка всего реестра для обоих сценариев, без записи тестовых кандидатов в основной реестр до приёмки. Пропорция не обязательна для следующих партий. Перед Stage 1 читать актуальный Discovery Brief. Сегментация всех этапов — [единый контракт](data/structured-profiles/README-segments.md). Команда «Collaborator: Выполни аудит сети» запускает ручной аудит, не фоновый runner. При локальной ошибке Dashboard не откатывать корректные профили; зафиксировать BLOCKED для аудита и повторить его отдельно. Gate 3 — только владелец ставит «Принято» или «На доработку»; агент инициализирует пустое поле «Ожидает проверки» после QA. Приёмка не означает согласие бренда.

## D51 — граница QA / Evals
Операционный QA, readback, отчёты и Human Gates обязательны по существующему контракту. [AI Evaluation Framework](../04-ai/ai-evaluation.md) проверяет качество версий Discovery, Research, Classification, QA и Network Intelligence независимо, включая взаимодействие этапов. Не добавлять отдельный обязательный этап в каждый запуск, не менять owner fields или критерии #1, не создавать контрольные выборки, runner либо инфраструктуру в текущей задаче.

## D53 — целевая модель и план миграции (AGREED, 18.12.2026)

Направления DO-01–DO-10, целевая логическая модель и план миграции согласованы владельцем (Decision Log D53). Это целевой логический контракт для проектирования AI-02, не переключение действующих физических форматов. Точные машинные типы и версии согласуются в AI-02; A:Y, Discovery 16 полей, Stage 3 CSV и Human Gates остаются действующими до отдельной приёмки миграции.

### Логические сущности и отображения

| Сущность | Целевые логические поля | Источник/преобразование |
|---|---|---|
| Project | project_id, project_name, description, city, city_basis, city_evidence_id, last_verified_at | Stage 3; до Stage 3 предварительные факты Discovery/Research с provenance, не перезаписывать историю |
| Discovery | project_id, identity_status, duplicate_of, screening_status, screening_reason, priority, research_status, last_checked_at, snapshot_id | действующий CSV; название, город, описание, канал, сегмент и источники через связанные сущности/представление |
| Research | project_id, description, audience, audience_evidence_ids, activity, activity_evidence_ids, checked_at, run_id | A:Y; компетенции как исследовательские утверждения до классификации |
| Project Channel | channel_id, project_id, channel_type, value, evidence_id, verification_status | сайт, Instagram, Telegram, VK, официальные телефон/email; не смешивать неподтверждённые каналы |
| Source | source_id, url, name, source_type | source_name/source_url/additional_sources и X; сохранять исходные значения и роли в связях |
| Evidence | evidence_id, project_id, claim_ref, claim_text, source_id, source_locator, observed_at, checked_at, evidence_status, limitations | существующий evidence.csv; город и аудитория тоже требуют ссылок; роли discovery/research/classification сохранять |
| Project Attribute | действующий attributes.csv | атомарные факты, kind/code, evidence, availability, constraints; пять пар projects.csv генерировать, NULL/OTHER по D31 |
| Taxonomy | действующий taxonomy.csv и proposals | reuse-first, история, версии |
| Segment / Project Segment | действующие сегментные справочники и связи | D47–D48, предварительный сегмент не выдавать за подтверждённый |
| ICP Assessment | project_id, criterion, value, evidence_ids, reason, checked_at, run_id | C1–C4 из P; score только при 4/4, иначе null; не разбирать неоднозначный текст автоматически |
| Review | project_id, stage, review_type, status, comment, reviewed_at, run_id | U/V и Stage 3 QA/owner; сохранить различие QA и owner, не придумывать даты |
| Invitation | будущая сущность вне текущего scope | W архивировать без запуска коммуникаций |

Сохранять source_research_url как ссылку на происхождение до появления устойчивого идентификатора записи/версии. Порядковый номер — только отображение. Масштаб не переносить в активную модель. Существующие collaboration-cases, segment-groups, segment-attribute-links, segment-proposals и taxonomy-proposals не удалять.

### Приоритеты DO-08

D22 Research P1–P3 оценивает ценность последующей разметки после исследования; D38 Discovery Priority — Network Contribution до исследования, отдельно Research Readiness. Назначения различаются, но критерии частично совпадают. AGREED: сохранить оба показателя пока, до проверки реальных решений Gate 2. Возможное исключение P1–P3 из активного контракта — отдельное решение владельца на основании аудита; исторические оценки сохранять. Не вводить общий score.

### Зависимости и миграция

1. Инвентаризировать все CSV, заголовки, заполненность, потребителей, координаты Sheets, формулы, графики, fixtures и схемы AI-02; сохранить SHA, экспорт A:Y и owner fields. Проверенные зависимости: Research Orchestrator, Research QA, Classification Agent/QA, Network Intelligence, Runbook, Stage 3 README; полный поиск по репозиторию и формулы Dashboard ещё не проверены.
2. Согласовать точные поля, типы, ключи, unknown/conflict, правила происхождения и версию схемы. Сохранить оба показателя приоритета по DO-08; дальнейший пересмотр — отдельное решение. Не выбирать production DB.
3. На копиях построить преобразование старой схемы в новую, обратное совместимое представление A:Y и projects.csv; сверить все ID, evidence, сегменты, каналы, исходные значения, статусы и NULL. Не повышать QA. Не заменять неоднозначные данные догадками.
4. Перевести потребителей на именованные поля/версионированные адаптеры, а не жёсткие координаты; обновить Skills, QA, README, Runbook и Dashboard methodology. Проверить snapshot ID и сопоставимость истории, не переписывать старые снимки.
5. Dry-run всех трёх этапов и Dashboard на копиях, включая отрицательные сценарии, идемпотентность, readback, сохранность owner fields и отсутствие внешних действий. Сравнить детерминированные метрики до/после.
6. Только после приёмки владельцем согласовать окно переключения и rollback на сохранённые версии. Не удалять исходные данные до проверки восстановления. Физическая миграция не является автоматически новым deliverable Sprint 1; AI-02 учитывает целевую логическую модель и совместимость.

Критерии приёмки миграции (AGREED, ещё не проверены): нет потерянных ID/фактов/источников/решений владельца, все FK валидны, ICP корректен при неполноте, агрегаты совпадают, Dashboard сохраняет историю, три этапа проходят действующие Human Gates, rollback проверен. Число колонок не является критерием. 

# Research Automation — исполняемый контракт этапов 1–3

**AGREED D29 (2026-12-15):** Research Google Sheet A:Y (25 колонок), **финансовый масштаб не исследуется и F не заполняется**, этап 3 описывает атрибуты `kind/code` без score и масштабов. Отчёт после каждого этапа обязателен; Human Gates сохраняются. **Рабочий автономный runner пока не создан** — Issue #6.

## Роли
- Research Orchestrator — координация последовательности и остановок, снимки/диффы, отчёты, не подменяет владельца.
- Discovery Agent — новые/исторические 20–30 кандидатов, identity, Screening, дедуп.
- Research Agent + Skills — полноценная проверка по выбранным ID в [Google Sheets](https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit), C1–C4, evidence и QA.
- Classification Agent + Classification QA — типизированные характеристики (competency/resource/tag/product/service...) с code и evidence в GitHub, сводка `projects.csv`.

## Полное обновление (refresh_from_sources)

1. Владелец явно поручает запуск, определяет источник/объём; нельзя начинать фоном.
2. До записи snapshot рабочей Google Sheet, GitHub SHA/CSV, список ID; фиксировать `run_id` и изменения. Из архива брать только кандидатов и историю, подтверждать текущие факты заново.
3. **Stage 1:** актуализировать только фактически перепроверенные Discovery ID, без перенумерации и автоматического merge. Отчёт 1 → **STOP Gate 1** на выбор владельца.
4. **Stage 2:** только выбранные ID, Research A:Y. Оценить C1–C4 в **O/P**, приоритет S/T, источники X/Y, не заполнять F. **U/V/W никогда не записывать агентом**. Уникальный ID, readback и Research QA, отчёт 2 → **STOP Gate 2**, владелец выставляет U=«Проверено».
5. **Stage 3:** перечитать live U; только «Проверено». Из Research подтвердить факты, записать `attributes.csv` / `evidence.csv`; `projects.csv` автоматически агрегирует competency/resource/tag label+code. Сохранять неизменными `owner_review_status` и принятые ранее решения. После QA новые **значения tag** можно вводить без owner approval, не превращать в подтверждённую партнёрскую доступность. Новый сложный смысл компетенции/продукта/услуги → `OTHER`, proposal и отдельный review. Отчёт 3 → **STOP Gate 3**.
6. При ошибках внешнего источника, конфликте SHA/ID/owner или невозможности достоверного readback — `BLOCKED` и отчёт; откат по проверенному снимку без затирания параллельных правок.

## Сводный шаблон короткого отчёта

```
Этап: N · run_id: ... · статус: PASS / NEEDS_REVIEW / BLOCKED / WAITING_OWNER
Обработано: ...; добавлено/обновлено: ...
Источник и evidence: ...; проверка QA и gaps: ...
GitHub/Google Sheet и diff: ...
Следующее решение владельца: [ID / U=Проверено / сложный новый код / финальная приёмка]
```

**Запреты:** не менять owner U/V/W, не создавать Matches, не публиковать профили и приглашения, не вводить рейтинг или оценку финансов. Исторические financial scale и ICP не включать в Stage 3 профиль. QA одного AI-контекста честно маркировать `self_check`.

[Workflow](research-workflow-human-gates.md) · [Stage 3 CSV](data/structured-profiles/README.md).

## Ручная команда синхронизации — согласованный шаблон использования

**«Collaborator: Синхронизируй этап 2 → 3»** — проверить актуальную Research Google Sheet «Проекты»!U, выбрать только `Проверено` и не существующие в Stage 3 `project_id`, повторно проверить первоисточники по ним, записать 5 пар характеристик/кодов (NULL/OTHER по D31), отдельные evidence, Classification QA и короткий отчёт. **Не переписывать ранее созданные Stage 3 профили и не изменять U/V/W.** Остановиться на финальном Owner review; изменение Google Sheet без команды не запускает фоновый процесс.

Для повторного анализа уже созданного Stage 3 профиля использовать отдельную команду **«Collaborator: обнови этап 3 для COL-xxxx»**: перед изменениями сравнить старые факты и источники, выполнить safe update и QA, сохранённые owner decisions не аннулировать.

Ручной запуск 2026-12-15: шесть новых профилей, [отчёт](reports/manual-2026-12-15-stage3-verified-six.md).

## D32 — дополнительный цикл качества Stage 3

Classification → Gap Analysis пяти kind и города → целевой Research по пропускам → повторная Classification → Classification QA. Для каждого города требовать city_evidence_url и city_basis, слабую геопривязку маркировать NEEDS_REVIEW. Для каждого остаточного NULL указывать подтверждённые попытки поиска и причину. Не создавать вымышленные факты, не менять владельческие поля. Это описание ручного процесса, а не background runner.

## D33 — общий словарь кодов перед записью Stage 3

Новый Classification Agent **сначала сравнивает каждый факт с полным `taxonomy.csv` и aliases, а также с бывшими proposals и кодами текущего запуска**, выбирает семантически равный code и переиспользует его. Только при отсутствии эквивалента создаёт новый пилотный code с definition и статусом `pilot_agent_created` для любого из пяти kind; после Classification QA. Сводные поля пересобираются из `attributes.csv`. `OTHER` — исключительный случай неоднозначности, не ожидание согласования нового code. Production Matching и owner-review отдельно.

## D36–D40 — Network Intelligence
[Методология](network-intelligence.md) обязательна: перед Stage 1 читать Discovery Brief; ICP Fit — допуск, Network Contribution — приоритет, Research Readiness — трудозатраты. После Stage 3 QA/readback обновлять Dashboard, History и Discovery Brief до Gate 3. Команда «Collaborator: Выполни аудит сети». Не изменять owner fields, не создавать пары. MVP Google Sheets пока не создан; автономного runner нет.


## D46 — сокращённый Dashboard MVP (приоритет над прежними деталями D39)

D46 — AGREED (2026-12-15, владелец: «Требования согласованы»). Dashboard MVP сокращён относительно D39: только Dashboard, Coverage, History, Discovery Brief (Gaps объединён с Brief). FR-01 число структурированных проектов; FR-02 отдельно число принятых владельцем, без отдельных QA-графиков, QA/evidence остаются фильтрами и метаданными; FR-03 количество/доли по сегментам и географии; FR-04 уникальные project_id по kind/code пяти типов; FR-05 качественный анализ недостаточно представленных и потенциально полезных возможностей, гипотезы явно отделять от фактов; FR-07 Brief с направлением, типом проекта, основанием, приоритетом, источниками поиска, ограничениями, датой и snapshot ID; FR-08 append-only уникальные снимки; FR-09 простая динамика числа проектов и уникальных кодов по типам. Не считать NULL/OTHER нормализованными возможностями; использовать taxonomy.csv, attributes.csv и evidence.csv, исключать deprecated/неподтверждённые/архивные/дубли по D33–D34; предварительное покрытие явно маркировать, не выдавать за принятое владельцем. Арифметика детерминированная, интерпретация LLM. FR-06/10 исключены из Dashboard, Network Contribution остаётся Stage 1 по D38; FR-11/12, HHI, коэффициенты роста, оценка достаточности сети вне Dashboard MVP. Сохранить D37 workflow: после Stage 3 QA/readback до Gate 3 выполнить аудит, обновить четыре вкладки и проверить запись; перед Stage 1 читать Brief; ручная команда «Collaborator: Выполни аудит сети». Без автономного runner, без новых этапов и расширения спринта. DoD: четыре вкладки, актуальные данные, пять kind, первый Brief и снимок, повторный запуск без дублей, интеграция workflow и readback. Ориентир 2–3 часа.


### Network Intelligence Dashboard — реализация D46 (2026-12-15)

[Открыть Dashboard](https://docs.google.com/spreadsheets/d/1IAhlhVowGg1qhp7z1xZYgZN3Tt7PY5SCiwvGQ3-qa4c/edit). После Stage 3 Classification QA и readback, до Gate 3 выполнить ручной Network Intelligence Audit: прочитать Stage 3 projects/attributes/evidence/taxonomy и live Stage 2 owner statuses; пересчитать distinct project_id по активным kind/code; обновить Dashboard/Coverage/Discovery Brief; добавить запись History только при новом Snapshot ID (`SHA four CSV + methodology`); проверить четыре вкладки readback. Первый снимок: `NI-212f94f2-69f77e94-19826fca-bb85cdb4`. Перед Stage 1 Discovery Agent читает последний Brief и проверяет актуальность; не переносит проекты без Gate 1. Команда: «Collaborator: Выполни аудит сети». Без фона, автономного runner, новых Human Gates и изменения owner-полей.

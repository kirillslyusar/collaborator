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

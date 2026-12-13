# Stage 3 — Structured Profiles & Classification QA

**run_id:** `manual-2026-12-14-veter-001` · **дата:** 2026-12-14  
**Human Gate 2:** на момент запуска, записи и повторной проверки Research Google Sheets «Проекты»!V точно **«Проверено»** у пяти ID: `COL-0003`, `COL-0005`, `COL-0010`, `COL-0012`, `COL-0013`. Остальные 10 исследованных проектов остались в Research и **не переносились**. Владелец не давал согласия на публикацию/приглашения.

## Короткий отчёт

| Показатель | Фактически |
|---|---:|
| Проектов с текущим V=«Проверено» | **5** |
| Проектных профилей в GitHub | **5** |
| Отдельных атрибутов (компетенции, ресурсы, теги, продукты, услуги, коммерческие признаки) | **43** |
| Записей доказательств | **43** |
| Кодов `OTHER` и связанных предложений | **6** |
| Доказанных конкретных кейсов коллабораций | **0** (не равно «не было») |
| Classification QA PASS | **5** (автоматизированная самопроверка) |
| Classification QA NEEDS_REVIEW / BLOCKED | **0 / 0** |
| Ожидают владельческой приёмки | **5** |
| Новых официально утверждённых кодов таксономии | **0** |
| Изменения Research Google Sheets V/W/X | **0** |

**Структурные файлы:** [projects.csv](../data/structured-profiles/projects.csv) · [attributes.csv](../data/structured-profiles/attributes.csv) · [evidence.csv](../data/structured-profiles/evidence.csv) · [taxonomy-proposals.csv](../data/structured-profiles/taxonomy-proposals.csv) · [taxonomy.csv](../data/structured-profiles/taxonomy.csv) · [collaboration-cases.csv](../data/structured-profiles/collaboration-cases.csv).

### Разбивка по проектам

| ID | Проект | Атрибутов | OTHER | QA | Приёмка владельца |
|---|---|---:|---:|---|---|
| COL-0003 | Самосвет | 8 | 0 | PASS | Ожидает проверки |
| COL-0005 | Unicorns Out | 8 | 2 | PASS | Ожидает проверки |
| COL-0010 | Bro Cosmetics | 8 | 0 | PASS | Ожидает проверки |
| COL-0012 | Pure Sense | 9 | 2 | PASS | Ожидает проверки |
| COL-0013 | Botanic Garden | 10 | 2 | PASS | Ожидает проверки |

## Основания для классификации

| ID | Что зафиксировано | Основные первоисточники |
|---|---|---|
| COL-0003 | Собственное производство и разработка косметики в Санкт-Петербурге, сектор beauty, онлайн-каталог. Доступность производственного актива для коллабораций не установлена | https://camocvet.ru/about · https://camocvet.ru/lokalnost |
| COL-0005 | Переводные временные татуировки и кастомная печать по макету, минимум 200 единиц одного дизайна, B2B-форма на сайте | https://unicornsout.ru/yourdesign · https://unicornsout.ru/contact |
| COL-0010 | Мужская косметика, рецептуры бренда, **арендованные** мощности московской лаборатории (не собственная фабрика), B2B-страница | https://www.brocosmetics.ru/contacts · https://www.brocosmetics.ru/ |
| COL-0012 | Авторская парфюмерия незрячих парфюмеров, услуги индивидуального создания аромата и парфюмерного бара | https://puresense.me/ · https://puresense.me/catalog/meropriyatiya/sozdanie-individualnogo-aromata · https://puresense.me/catalog/meropriyatiya-uslugi/parfyumernyy-bar |
| COL-0013 | Натуральная косметика, **явно предлагаемое** контрактное производство, разработка рецептур, оптовые и корпоративные подарки | https://botanicgarden.ru/partners · https://botanicgarden.ru/ |

**Граница доказательности:** подтверждённый факт деятельности/ресурса не означает его свободную доступность для внешней коллаборации; `partner_availability=not_confirmed` у всех атрибутов. `financial_scale=Неизвестно` — без выдуманной выручки. Исследовательские P1/P2 и гипотезы пар не превращались в продуктовый score. Не было опубликовано/отправлено ни одного приглашения.

## 6 предложений новых кодов — требуют отдельного Human Gate

| Предлагаемый код | Проект | Почему не код v0.2 |
|---|---|---|
| `product:temporary_tattoo` | COL-0005 | Отдельная продуктовая категория переводных татуировок |
| `service:custom_temporary_tattoo_printing` | COL-0005 | Услуга печати по макету, не общий товар |
| `service:custom_fragrance_creation` | COL-0012 | Персональная разработка аромата |
| `service:perfume_bar` | COL-0012 | Интерактивный парфюмерный бар, не равен индивидуальной парфюмерной сессии |
| `service:contract_cosmetics_manufacturing` | COL-0013 | Контрактное производство косметики, не существующий `service:contract_roasting` |
| `service:corporate_gifts_turnkey` | COL-0013 | Комплексная услуга корпоративных подарков, не просто опт |

Все предложения лежат в `taxonomy-proposals.csv` со статусом `qa_reviewed`, `owner_decision` пуст. До решения владельца соответствующие факты остаются в `attributes.csv` с `code=OTHER`, но с текстом и источником. **`taxonomy.csv` не менялся**, поскольку владелец ещё не утверждал новых кодов и пилотные коды v0.1/v0.2 сами по себе PROPOSED.

## Classification QA (автоматизированная самопроверка)

**Структура и связи:** сверены 5 точных ID с текущим V, 43 уникальных `attribute_id`, 43 уникальных `evidence_id`, 6 предложений с `source_evidence_id`, связи `claim_ref`, отсутствие orphan-строк, отсутствие подтверждённых кейсов без доказательства. **0 структурных ошибок**.

**Смысл:** проверки `sector:beauty` не равен компетенции, `sales_channel:own_online_store` не равно чужой дистрибуции, `PROD_COSMETICS` не делает бренд владельцем чужой лаборатории, `OTHER` не считается утверждённым кодом, роль в истории коллаборации не придумана. Коды взяты из [v0.1](../competencies-and-tags-v01.md) и [v0.2](../competency-tag-taxonomy-v02.md) **как пилотная классификация**, а не новая AGREED онтология.

**QA PASS** = структурная и смысловая самопроверка подготовленных карточек, **не независимый экспертный аудит, не приёмка Product Owner и не согласие брендовых участников**.

## Следующие Human Gates

1. **Taxonomy Gate:** рассмотреть шесть предложенных кодов; согласовать/вернуть на доработку/отклонить. После утверждения обновить `taxonomy.csv`, версионированную документацию v0.2 и связанные `OTHER`, затем провести повторный QA.
2. **Human Gate 3:** в [projects.csv](../data/structured-profiles/projects.csv) владелец меняет `owner_review_status` на **«Принято»** или **«На доработку»** по каждому ID. Пока у всех **«Ожидает проверки»**. Эти значения **никогда** не ставятся агентом.
3. Не закрывать [Issue #2](https://github.com/kirillslyusar/collaborator/issues/2) и [Issue #6](https://github.com/kirillslyusar/collaborator/issues/6) без приёмки/реального исполнения оставшейся автоматизации.

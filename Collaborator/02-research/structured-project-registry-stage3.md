# Stage 3 — Structured Project Registry (GitHub)

**AGREED D29 (2026-12-15):** назначение этапа — **подбирать доказанные атрибуты каждого проекта**, а не ещё раз оценивать ICP, масштаб или привлекательность. Единый сводный профиль с пятью списками: `competency`, `resource`, `product`, `service`, `tag` и пять колонок соответствующих `code`. Подробные типизированные строки остаются в `attributes.csv` с источниками в `evidence.csv`. Коды v0.1/v0.2 — **пилот**, а не production Matching. Общий рейтинг запрещён (D04 DEFERRED).

## Вход и Human Gate 2

1. Открыть **актуальную** [Research Google Sheets](https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit): один лист «Проекты», **A — ID, U — «Решение владельца»**. Только U=«Проверено» разрешает классификацию.
2. У Research остались 25 колонок A:Y: F масштаба пустая и не вычисляется, G описание, L компетенции, M/N аудитория и источники, O/P ICP, X/Y источники и дата. Для Stage 3 **не переносить** числовой ICP, coverage, причины ICP, финансовую оценку и общий агрегат источников.
3. Проверить identity, текущую редакцию Google Sheets и Research QA. При замечаниях от Research QA ограничить доверие к неподтверждённым фактам.
4. Не ставить U=«Проверено» самому; не менять владельческие U/V/W.

## Как устроены характеристики

| Тип `kind` | Что фиксируется | Пример |
|---|---|---|
| `competency` | Действие и результат, которые проект доказанно выполняет | `PROD_COSMETICS` — разработка и производство косметики |
| `resource` | Физический/человеческий/операционный актив либо доказанный доступ | `resource:rented_lab_access` — арендованные мощности |
| `tag` | Описательная характеристика отрасли, формата, географии, позиционирования и т.п. | `sector:beauty` |
| `product` | Конкретный выпускаемый товар | Переводные татуировки |
| `service` | Услуга клиентам/бизнесу | Контрактное производство |
| другие | `need`, `sales_channel`, `sales_model`, `distribution`, `operation` — только при доказанных отдельных фактах | B2B-канал ≠ компетенция дистрибуции чужих товаров |

Любой `kind` имеет `code` и `label`; если подходящий код не найден, `OTHER` с текстом и заявкой, кроме новых **значений `tag`**, которые агент может добавлять без Human Gate, но после Classification QA (D29). **Новые смысловые коды competency/product/service/resource** — через управляемую ревизию. Наличие ресурса не равно готовности отдать его партнёру, `partner_availability=not_confirmed` по умолчанию.

## Точные файлы

[Контракт таблиц и столбцов](data/structured-profiles/README.md):
- [projects.csv](data/structured-profiles/projects.csv): по одному проекту, читабельные списки `competency/resource/product/service/tag` и соответствующие парные `*_code`; это **производное представление**.
- [attributes.csv](data/structured-profiles/attributes.csv): нормализованные факты 0..N на `project_id`, `kind/code/label/evidence_id`.
- [evidence.csv](data/structured-profiles/evidence.csv): URL, наблюдение, проверка, статус доказательства.
- [taxonomy.csv](data/structured-profiles/taxonomy.csv): справочник кодов, `pilot_proposed` ≠ production approved.
- [taxonomy-proposals.csv](data/structured-profiles/taxonomy-proposals.csv): неразрешённые новые смыслы компетенций/продуктов/услуг/ресурсов.
- [collaboration-cases.csv](data/structured-profiles/collaboration-cases.csv): конкретные кейсы и роль только с доказательством.

**D30:** `product` и `service` выведены в отдельные колонки `projects.csv` и остаются самостоятельными `kind`. Каждому профилю предоставлены все пять пар полей, но значение должно иметь доказательство: отсутствие подтверждённой услуги обозначается буквальным `NULL` **в обеих колонках service/service_code** до повторного Research, не предположением об отсутствии услуг. В этой партии продукт подтверждён для 5/5, услуга для 3/5.

**D31 — неизвестные атрибуты:** в сводном `projects.csv` для каждой из пяти пар `kind/kind_code` записать `NULL/NULL`, если в `attributes.csv` нет подтверждённого факта соответствующего `kind`. Это буквальный CSV-маркер неизвестного, **не отсутствие характеристики и не `OTHER`**. `OTHER` допускается как код известного факта, который пока не закодирован. При импорте в будущую БД буквальный `NULL` преобразовывать в SQL NULL. Не создавать пустые фиктивные атрибуты в `attributes.csv`. [Подробный контракт](data/structured-profiles/README.md).

**Последовательность:** проверить U=Проверено → извлечь факты из Research/официальных URL → сохранить пофактные характеристики и evidence → новые теги по правилам D29 → пересобрать сводку `projects.csv` → Classification QA → приёмка владельцем в `projects.csv.owner_review_status` («Ожидает проверки»/«Принято»/«На доработку»). QA PASS не равен приёмке.

Ограничения: нет автоматических приглашений, совпадений, публикации, рейтинга. Не утверждать наличие кейсов/потребностей/партнёрской доступности без доказательств.

[Глобальный workflow](research-workflow-human-gates.md) · [Управление кодами](stage3-taxonomy-governance.md) · [Classification QA](../../.agents/skills/classification-qa/SKILL.md).

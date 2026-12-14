# D34 — исправление HIGH/MEDIUM Semantic Taxonomy QA

**Дата:** 2026-12-15. **Основание:** прямое согласие владельца («Давай») на исправление проблем из [SEM-01…08](stage3-semantic-taxonomy-qa-2026-12-15.md). **Scope:** текущие 11 проектов Stage 3, пять kind, пилотная таксономия. **AGREED — ремедиация D34; OPEN — финальная owner-приёмка профилей и новое подтверждение слабых источников.**

## Что исправлено

| Замечание | Реальное изменение | Результат в профиле |
|---|---|---|
| SEM-01 HIGH, Botanic Garden | COL-0013-A07 (`resource:contract_manufacturing_access`) → `excluded_semantic_duplicate`; сервис `service:contract_cosmetics_manufacturing` сохранён. Старый resource code помечен `pilot_deprecated_semantic_duplicate`. | `resource=NULL / resource_code=NULL`; услуга по контрактному производству сохранена. |
| SEM-06 HIGH, Fiancé | COL-0019-A07 → `historical_unverified`: интервью 2019 года не доказывает сегодняшнюю команду/доступ. Код `resource:jeweler_team_access` требует актуального доказательства. | `resource=NULL/NULL`; историческое evidence сохранено. |
| SEM-02 MEDIUM, Viamore | COL-0018-A10 «оптовый ассортимент» → `excluded_semantic_duplicate`; прежний ресурсный код deprecated, товар `product:designer_jewelry` и тег `sales_channel:wholesale` сохранены. | `resource=NULL/NULL` без дублирования оптового канала. |
| SEM-03 MEDIUM, Самосвет | COL-0003-A09 `service:packaging_takeback` → `kind=tag`, `code=sustainability:packaging_takeback`. Исторический код услуги deprecated. | `service=NULL/NULL`; экологическая программа сохранена в `tag/tag_code`. |
| SEM-04 MEDIUM, украшения | Общий `product:designer_jewelry` сохранён, но label/definition стал универсальным для разных материалов, а материалы не объявляются синонимами. | Оба бренда Viamore/Fiancé используют общий код, материалы остаются в label/исходных фактах. |
| SEM-05 MEDIUM, La Corvette | `resource:soap_factory` теперь «Мыловаренное производство» с географически нейтральным определением, независимым от Savonnerie du Midi. | У COL-0004 сохранён исходный label «Историческая мыловарня в Марселе» и его evidence. |
| SEM-07 MEDIUM, Unicorns Out | Уточнены `resource:tattoo_design_catalog` и ограничения COL-0005-A09: наличие каталога ≠ лицензия или передаваемые права. | Ресурс сохранён как внутренний актив; партнёрская доступность не подтверждена. |
| SEM-08 MEDIUM, Beauty Minimalist | COL-0008-A07 переименован в «Каталог средств и базовых ароматов для брендирования», код `resource:private_label_product_catalog`; прежний `resource:ready_to_brand_cosmetics_formulas` deprecated. | Не приписываем собственность на рецептуры/фабрику; профиль остаётся `NEEDS_REVIEW`. |

**Прочие изменения:** уточнён универсальный definition `resource:own_cosmetics_production`; по-прежнему нет автоматического права использования активов партнёрами. **Никаких новых фактов о брендах не придумано**, классификация исправлялась по уже сохранённым доказательствам. Актуальность внешних страниц повторно не проверялась.

## Исторические данные и инварианты

- **100 `attributes.csv` и 100 `evidence.csv` записей сохранены**, исходные `attribute_id`/`evidence_id` не удалены; 3 исторические/дублирующие записи исключены из активной агрегации: `COL-0013-A07`, `COL-0018-A10`, `COL-0019-A07`. Итого **97 активных атрибутов**.
- Для исключённых записей статус `excluded_semantic_duplicate` или `historical_unverified`. Алгоритм генерации `projects.csv` теперь обязан их фильтровать (обновлены CSV contract и Classification Agent/QA Skills).
- **48 строк taxonomy**, в том числе 2 новых пилотных кода `sustainability:packaging_takeback`, `resource:private_label_product_catalog`. Четыре кода deprecated, но сохранены для аудита и не могут назначаться новым активным фактам.
- **25 исторических taxonomy proposals**, запись об устаревших предложениях уточнена, `owner_decision` и `decision_date` не заполнены за владельца.
- Все `partner_availability=not_confirmed`, нет публикаций, мэтчей, приглашений или согласия бренда. Все `owner_review_status=Ожидает проверки`, Research Google Sheet не изменяли.

## Регрессионная проверка

Чтение фактически сохранённых CSV после коммитов:
- **11 projects** совпадают с **11 Research `U=Проверено`**;
- уникальные IDs, без нарушений ширины CSV;
- **100/100 атрибутов** с валидными `kind+code` в общем taxonomy (исторические deprecated допускаются только в excluded записях);
- 100/100 attribute↔evidence и project связи без потерь;
- все пять пар `kind/kind_code` каждого из 11 профилей точно пересобираются из **97 активных** атрибутов; `NULL/NULL` при отсутствии активных фактов;
- 6 оставшихся NULL-групп: COL-0003 service, COL-0010 service, COL-0013 resource, COL-0001 service, COL-0018 resource, COL-0019 resource — осознанное отсутствие подтверждённого факта, не нулевой ресурс;
- **Структурный QA PASS** (self-check). Содержательные статусы сейчас: **6 PASS / 5 NEEDS_REVIEW** (COL-0001, COL-0008, COL-0013, COL-0018, COL-0019). Не выдавать это за независимую экспертизу.

## Что проверяет владелец

1. **Botanic Garden и Viamore:** согласовать, что опубликованная услуга/оптовый каталог без отдельного доказательства не засчитывается как resource. При поступлении доказательства отдельного актива — вернуть атрибут через новый Research+QA.
2. **Fiancé:** получить свежие сведения о ювелирной команде/ресурсах, не принимать интервью 2019 года за текущие.
3. **Самосвет:** экологическая программа теперь tag, не услуга; при появлении публичного B2B-сервиса возможно добавление отдельного service с новым evidence.
4. **Beauty Minimalist:** проверить доступ/права на продуктовые формулы, отсутствие доказательства собственной фабрики.
5. **Права на дизайн Unicorns Out:** каталог — внутренний ресурс, но права для внешней коллаборации неизвестны.

[Профили](../data/structured-profiles/projects.csv) · [Атрибуты](../data/structured-profiles/attributes.csv) · [Реестр кодов](../data/structured-profiles/taxonomy.csv) · [Decision D34](../../09-decisions/decision-log.md).

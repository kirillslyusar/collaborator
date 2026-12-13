# Пробная разметка компетенций и тегов: 20 проектов

**Статус:** EXPERIMENT / PROPOSED, 2026-12-13; нормализация по AGREED D14 — собственные каналы продаж не считаются компетенциями. **Источник:** сохранённые `data/ai_fixture_profiles_20_v01.csv` и `data/ai_fixture_evidence_20_v01.csv`, преимущественно со снимком 2026-12-10. **Не выполнялась повторная проверка внешних сайтов в ходе этой разметки.** Ни одна запись не подтверждает доступность ресурсов для партнёрских проектов. Коды из v0.2 — **кандидаты**, не утверждённые значения словаря.

## Результат первой нормализации

- Профилей: **20** из 20. **Исторические метрики до доработки SAMPLE:** 32 связи и 23 кода после D14; **после ручной коррекции одной строки эти агрегаты устарели и требуют пересчёта/ревью**. Актуальный построчный пилот пяти проектов содержит 40 записей разных типов (не 40 компетенций).
- Для части профилей есть несколько компетенций (конкретная работа + распространение/сервис/аренда), для других подтверждена только одна. **Не добавлять искусственные дополнительные компетенции ради полноты.**
- Значения тегов ниже — **кандидаты для теста нормализации**, а не подтверждённые сегменты/аудитории и не основание генерировать приглашения. Некоторые теги предполагают интерпретацию заявленного профиля и требуют проверки (`sector:art` для архитектурной студии, `positioning:craft` и т. п.).

| ID | Проект | Компетенции (несколько возможны) | Теги-кандидаты | Основание из архивного профиля |
|---|---|---|---|---|
| COL-0003 | Самосвет | `PROD_COSMETICS` | `sector:beauty`, `product:cosmetics`, `production:in_house` | Заявлены собственное производство и косметические продукты. |
| COL-0006 | Unna Parfum | `PROD_PERFUME` | `sector:beauty`, `product:fragrance`, `format:brand` | В профиле указана авторская парфюмерия ручной работы. |
| COL-0007 | I trust nature | `PROD_COSMETICS`, `PROD_PERFUME` | `sector:beauty`, `product:cosmetics`, `product:fragrance` | В профиле описаны изготовление средств в семейной мастерской и парфюмерия. |
| COL-0017 | Gentle Geometry Jewelry | `DESIGN_JEWELRY` | `sector:jewelry`, `product:jewelry`, `sales_channel:own_online_store` | Публично описаны собственные дизайнерские коллекции и магазин; собственное производство серебра не утверждаем. |
| COL-0062 | Retable | `DESIGN_PRODUCT`, `RENTAL_PROPS` | `sector:ceramics`, `product:tableware`, `service:rentals`, `sales_model:b2b` | Указаны собственные эскизы посуды, аренда и B2B-поставки; керамическое производство не утверждаем. |
| COL-0106 | Ornament Mag | `MEDIA_EDITORIAL`, `MEDIA_PUBLISH` | `sector:media`, `format:publisher`, `product:magazine` | Редакция, оригинальные материалы и выпуск печатного журнала. |
| COL-0129 | ROUGH | `DESIGN_JEWELRY` | `sector:jewelry`, `product:jewelry`, `positioning:craft` | Указаны дизайнерские коллекции украшений; собственное изготовление требует уточнения. |
| COL-0220 | TEAFORNIA | `PROD_TEA_BLEND` | `sector:tea`, `product:tea_blends`, `positioning:handmade` | Публично заявлены разработка купажей и ручное изготовление чая. |
| COL-0250 | DO buro | `DESIGN_ARCHITECTURE`, `DESIGN_SPACE`, `DESIGN_PRODUCT` | `sector:art`, `format:design_studio`, `service:interior_design` | Портфолио архитектуры, интерьеров и предметных проектов. |
| COL-0440 | ПиранезиЛаб | `ART_PRINTMAKING`, `ARTIST_SUPPORT` | `sector:art`, `format:gallery`, `service:art_printing` | Заявлены печатное искусство и техническая поддержка художников. |
| COL-0442 | FUTURO | `CULTURE_EXHIBIT` | `sector:art`, `format:gallery`, `product:exhibition` | Публично описаны выставочные и кураторские проекты; наличие доступной площадки неизвестно. |
| COL-0445 | SAMPLE | `ART_CURATING`, `ART_CONSULTING`, `ART_PARTNERSHIP_PRODUCE`, `AUCTION_ORGANIZE`, `CULTURE_EXHIBIT` (коды PROPOSED) | `sector:art`, `format:online_gallery`, `product:artwork`, `sales_channel:own_online_store`, `presence:art_fair_exhibitor` | **Уточнено по официальным источникам 13.12.2026:** https://sample-art.com/ — продажа искусства; https://sample-art.com/about/ — кураторская и аукционная работа; https://sample-art.com/agency/ — кейсы с брендами; https://sample-art.com/events/ — события; https://www.cosmoscow.com/ru/news/156/ — участник Cosmoscow 2026. Состоявшиеся коллаборации есть, готовность к новой неизвестна. |
| COL-0601 | Мануфактура кофе | `PROD_COFFEE`, `PROD_PACKAGING` | `sector:coffee`, `format:roastery`, `product:coffee_beans`, `service:contract_roasting` | Заявлены контрактная обжарка и упаковка кофе. |
| COL-0608 | Tasty Coffee | `PROD_COFFEE` | `sector:coffee`, `format:roastery`, `product:coffee_beans`, `market:b2b` | Заявлены обжарка кофе и оптовые поставки заведениям. |
| COL-0609 | Macondo Coffee | `COFFEE_SOURCING`, `PROD_COFFEE` | `sector:coffee`, `format:roastery`, `product:coffee_beans` | Заявлены прямые поставки кофе с ферм и обжарка. |
| COL-0619 | Сварщица Екатерина | `PROD_COFFEE`, `HOSPITALITY` | `sector:coffee`, `format:roastery`, `format:cafe` | Заявлены обжарка кофе и собственные кофейни. |
| COL-0772 | 2MyMoods | `PROD_KNITWEAR` | `sector:fashion`, `product:knitwear`, `positioning:handmade` | Указаны изделия ручной вязки; объём производства неизвестен. |
| COL-0773 | 4Forms | `PROD_TEXTILE` | `sector:fashion`, `product:apparel`, `format:brand` | Бренд заявляет производство одежды в России; конкретный собственный цех не подтверждён. |
| COL-0774 | 5 o'COAT | `DESIGN_FASHION`, `PROD_TEXTILE` | `sector:fashion`, `product:outerwear`, `production:in_house` | Сообщается о собственном экспериментальном цехе разработки и пошива. |
| COL-0778 | 9.19 CREATORS | `DESIGN_GRAPHIC`, `PROD_CUSTOMIZATION` | `sector:fashion`, `product:merch`, `service:customization` | Заявлены графика и кастомизация изделий; техника нанесения не уточнена. |

**Исключение из архивного состояния:** строка SAMPLE актуализирована отдельно по официальным страницам 2026-12-13; остальные 19 строк остаются черновой разметкой исходных CSV. Подробные доказательства для пяти тестовых профилей: [post-row evidence](data/research-pilot-5-evidence-2026-12-13.csv).

## Проверка качества и выявленные пробелы

1. **Разделение дизайна и производства** обязательно: наличие коллекций украшений не доказывает собственное ювелирное производство. Аналогично бренд косметики ≠ контрактный производитель для третьих лиц.
2. **Новые коды, которых не было в v0.1:** `PROD_PERFUME`, `PROD_TEA_BLEND`, `DESIGN_JEWELRY`, `RENTAL_PROPS`, `DESIGN_ARCHITECTURE`, `ART_PRINTMAKING`, `ARTIST_SUPPORT`, `COFFEE_SOURCING`, `PROD_KNITWEAR`, `PROD_CUSTOMIZATION`. Это аргумент за расширяемый справочник вместо фиксированной единственной компетенции.
3. **AGREED D14: коммерческая деятельность — отдельный слой.** Собственные интернет-продажи, офлайн-торговля и B2B-поставки не являются компетенцией автоматически. Удалены 3 такие связи из пробной разметки; признаки переведены в `sales_channel:` / `sales_model:` при наличии факта. `MEDIA_PUBLISH` и `EVENT_PRODUCE` остаются кандидатами компетенций при наличии конкретного результата. Отдельная реальная услуга дистрибуции чужих товаров требует прямого подтверждения.
4. **Теги нельзя приравнивать к возможностям сотрудничать:** наличие магазина, соцсети, галереи или аудитории не подтверждает, что партнёр получит полку, рекламу, помещение или публикацию.
5. **Источник каждого факта** — в исходном CSV и журнале evidence по ID. Следующий контроль: заново открыть официальные страницы 4–5 разнородных проектов; для каждой пары «проект—компетенция» создать отдельную строку с claim, URL, датой и уровнем уверенности. До этого вся разметка имеет статус **candidate_from_fixture**, даже если исходный архив называл источник публичным.
6. **Потенциальные теги-повторы:** `format:roastery` + `sector:coffee` не означают два независимых доказательства; `product:coffee_beans` не означает опыт контрактной обжарки. Избегать двойного учёта при будущих весах.

## Что проверить Product Owner

- Достаточно ли различимы классы «дизайн» и «производство»; нужны ли подкатегории в дистрибуции/аренде/услугах.
- Какие категории тегов реально полезны для объяснения взаимной выгоды; категории могут быть многочисленными, но обоснование пары не должно сводиться к числу совпавших тегов.
- Где хранить подробные пары `project_id—competency/tag—evidence` после утверждения словаря (CSV или нормализованная таблица), не усложняя обзорный лист «Проекты».

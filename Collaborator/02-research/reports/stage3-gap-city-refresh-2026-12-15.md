# Stage 3 — D32: обязательный Gap Analysis и проверка города

**Проверка:** 2026-12-15; **scope:** все 11 профилей с текущим Research U=«Проверено». Владелец согласовал дополнительный исследовательский цикл, а не безусловное заполнение колонок. Прежние owner_review_status остались «Ожидает проверки», приглашений/мэтчей не создавалось.

## Процесс

Перечитаны Research Google Sheets и текущие CSV Stage 3; выполнен gap-анализ 5 типов competency/resource/product/service/tag, целевые поиски официальных страниц, коммерческих предложений, юридической информации/публичных брендовых карточек и повторная классификация. Наличие товара не засчитывается как собственная компетенция производить его; город продаж не выдаётся за базу команды. Перед QA сохраняются URL, формулировка факта, происхождение city и степень уверенности.

## Пополнения Stage 3

**12 новых атомарных атрибутов, 12 evidence и 12 taxonomy proposals** (новые типы ресурс/услуга/компетенция, потому временный code OTHER), без изменения существующих записей. Все 11 проектов получили city_evidence_url и city_basis. Это исследовательская разметка, не согласование новых production-кодов.

| ID | Найденное свойство | Источник и оговорка |
|---|---|---|
| COL-0005 Unicorns Out | Resource: библиотека дизайнов | https://unicornsout.ru/ — наличие каталога, но не передача прав на чужие рисунки |
| COL-0004 La Corvette | Service: экскурсии и мастер-классы; аренда семинарного зала | https://www.la-corvette.com/en/le-musee/ ; https://www.la-corvette.com/en/salle-seminaire/ |
| COL-0008 Beauty Minimalist | Competency: B2B-разработка брендированной косметической линейки; Resource: готовые формулы/ароматы; Service: запуск линейки и отдельная услуга фирменного аромата | https://beautyminimalist.pro/ — **не доказывает владение фабрикой** |
| COL-0019 Fiancé | Resource: сотрудничество с ювелирами (исторические сведения); Service: изготовление под размеры клиента | https://journal.lmbd.ru/fiance (2019); https://fiancejewelry.com/about |
| COL-0007 I trust nature | Service: персональное сопровождение/косметика под клиента | https://itrustnature.ru/shop/kosmetika-na-zakaz |
| COL-0003 Самосвет | Service: приём упаковки на переработку | https://camocvet.ru/loyalty |
| COL-0018 Viamore | Resource: подтверждённый ассортимент украшений для оптовых закупок | https://viamore.ru/wholesale — объёмы партнёрской доступности неизвестны |

**Остаточные NULL-пары** фиксируются в итоговой машинной QA ниже; правило D31 требует сохранять неизвестное при отсутствии достоверного источника. В частности, обычная продажа товаров не становится отдельной услугой только ради заполненности. Если подтверждение услуги отсутствует, не выводить её из обычной продажи товаров.

## Город: исследование каждого профиля

| ID | city | city_basis / граница достоверности | URL |
|---|---|---|---|
| COL-0001 Dixon | Москва | **sales_city_only**: на сайте доставка по Москве, **база/фабрика неизвестна**, city NEEDS_REVIEW | https://www.dixon-cosmetics.ru/dostavka/ |
| COL-0003 Самосвет | Санкт-Петербург | current_production_base: производство в центре Петербурга | https://camocvet.ru/lokalnost |
| COL-0004 La Corvette | Марсель (Франция) | current_factory_city: фабрика Savonnerie du Midi | https://www.la-corvette.com/en/faqs/ |
| COL-0005 Unicorns Out | Санкт-Петербург | brand_declared: официальный сайт прямо указывает петербургский бренд; печатное оборудование может быть вне СПб | https://unicornsout.ru/ |
| COL-0007 I trust nature | Видное (Московская область) | registered_manufacturer_city: адрес изготовителя/заявителя из декларации 2026; мастерская отдельно не установлена | https://xn----7sbajahheyaepn1ca0aveqcb0fxl.xn--p1acf/document/eaes-n-ru-d-rura11v4388726/ |
| COL-0008 Beauty Minimalist | Москва | legal_entity_city: официальный сайт указывает ИНН/ООО, московский юрадрес подтверждён независимым реестром; фабрика неизвестна | https://beautyminimalist.pro/ ; https://www.rusprofile.ru/id/11638892 |
| COL-0010 Bro Cosmetics | Москва | production_access_city: арендованная лаборатория в Москве; это не собственная лаборатория | https://www.brocosmetics.ru/contacts |
| COL-0012 Pure Sense | Москва | showroom_city: точка бренда; производство отдельно не доказано | https://puresense.me/location |
| COL-0013 Botanic Garden | Москва | research_previous_verified: значение сохранено из старого Research; текущую базу в этой итерации отдельно не проверяли | https://botanicgarden.ru/partners |
| COL-0018 Viamore | Москва | retailer_declared_brand_city: «Золотое яблоко» называет бренд московским, на официальном сайте московский корнер | https://goldapple.ru/99000044994-pyno-white-gold ; https://viamore.ru/contacts |
| COL-0019 Fiancé | Москва | **historical_brand_base**: переезд из СПб в Москву подтвердило интервью основательницы 2019 года; современный офис и производство не доказаны, NEEDS_REVIEW | https://journal.lmbd.ru/fiance |

Во [втором этапе](https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit) обновлены исключительно 6 прежде пустых значений города в колонке D и добавлены поясняющие notes в самих ячейках, без изменений U/V/W. **Заполненное поле city не эквивалентно доказанной текущей штаб-квартире.**

## Итоговый контрольный readback

**Факт:** 11 профилей, 100 атомарных attributes и 100 evidence, 25 taxonomy proposals и 21 пилотное значение taxonomy. Повторная проверка связей, агрегированных списков по всем пяти kind, city_evidence_url/city_basis и совпадения 11 Research U=Проверено выполнена, структурных нарушений **0**.

После последних двух находок осталось **ровно 2 пары NULL/NULL**: COL-0010 Bro Cosmetics — service, COL-0001 Dixon Cosmetics — service. У этих брендов изучены разделы официального сайта/контакты/предложения, однако **публичной отдельной услуги, отличной от продаж собственных товаров, не подтверждено**: https://www.brocosmetics.ru/pro ; https://www.brocosmetics.ru/contacts ; https://www.dixon-cosmetics.ru/ ; https://www.dixon-cosmetics.ru/contact/ . Запросить подтверждение у владельцев брендов; не записывать без доказательств.

**Classification QA self-check:** 8 PASS, 3 NEEDS_REVIEW (COL-0001 — городской ориентир только продажи, COL-0008 — старый Research QA и подтверждение B2B модели, COL-0019 — историческая география и состав ювелиров). Это одновременно не является независимым QA первоисточников или финальной приёмкой Product Owner.

## QA и приёмка

**Структура:** чтение всех CSV, валидация количества столбцов, 5 агрегированных label/code пар, link attribute→evidence→project, OTHER→proposal, отсутствие ложной доступности ресурса, собственный город с evidence и basis, сверка Research U. Проверки не являются независимым экспертным аудитом источников.

**Семантика:** NEEDS_REVIEW у COL-0001 (город только доставки), COL-0008 (старый Research QA NEEDS_REVIEW, требуется независимая проверка фактов), COL-0019 (город и команда по интервью 2019). Другие профили не получают автоматически подтверждение со стороны брендов; решения владельца не меняются.

**Открытые проверки:** выяснить базу Dixon напрямую по контакту, текущий адрес Fiancé и актуальный состав ювелиров, независимое подтверждение B2B-производственной модели Beauty Minimalist, отдельно перепроверить реальную мастерскую I trust nature, географию команды Botanic Garden. Не закрывать Issue до приёмки.

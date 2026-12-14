# Stage 3 — шесть новых проектов после U=«Проверено»

Дата: 2026-12-15. Запуск ручной по команде Product Owner. Живая Research Google Sheets: https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit

## Gate

Из 15 Research проектов 11 имеют точное значение «Проверено» в U. Старые пять уже были в Stage 3 (COL-0003, COL-0005, COL-0010, COL-0012, COL-0013). Перенесены **только новые шесть ID**: COL-0001, COL-0004, COL-0007, COL-0008, COL-0018, COL-0019. Четыре без отметки (COL-0006, COL-0011, COL-0015, COL-0017) не переносились. Существующие профили не переписывались; Research U/V/W не меняли.

## Сводка

| ID | Проект | Новых характеристик | Вывод и ограничения |
|---|---|---:|---|
| COL-0001 | Dixon Cosmetics | 7 | Собственное крафтовое производство; мыло и косметика; услуга NULL |
| COL-0004 | La Corvette | 7 | Marseille soap, завод Savonnerie du Midi в Марселе; услуга NULL; доступность производства для сторонних проектов неизвестна |
| COL-0007 | I trust nature | 11 | Натуральная косметика/парфюмерия, семейная мастерская, услуга разработки аромата для бизнеса |
| COL-0008 | Beauty Minimalist | 5 | Линейка унисекс-косметики; competency/resource/service NULL из-за недостаточной доказательности |
| COL-0018 | Viamore | 9 | Украшения ручной работы и индивидуальные заказы; ресурс NULL |
| COL-0019 | Fiancé | 6 | Серебряные и золотые украшения, бренд основан в Петербурге; resource/service NULL |

Новые записи: **6 projects, 45 attributes, 45 evidence, 5 taxonomy tags, 7 taxonomy proposals**. В сумме: **11 profiles, 88 attributes, 88 evidence, 21 taxonomy entries, 13 proposals**. Конкретных доказанных collaboration cases пока нет.

## Первоисточники

- Dixon: https://www.dixon-cosmetics.ru/
- La Corvette: https://www.la-corvette.com/en/faqs/ ; https://www.la-corvette.com/en/savoir-faire-engagements/
- I trust nature: https://itrustnature.ru/about ; https://itrustnature.ru/razrabotka-aromata-dlja-biznesa
- Beauty Minimalist: https://beautyminimalist.pro/ (прежний Research QA NEEDS_REVIEW по полноте исследования, сохраняется)
- Viamore: https://viamore.ru/about ; https://viamore.ru/wholesale (прежний Research QA NEEDS_REVIEW: факты доступны по официальной индексированной странице, прямая независимая перепроверка желательна)
- Fiancé: https://fiancejewelry.com/about ; https://fiancejewelry.com/

Для каждого атрибута исходный URL записан в evidence.csv. Предложения новых кодов product/service/resource оставлены OTHER до изменения таксономии владельцем; обычные новые tag добавлены по D29 без поштучного согласования.

## Classification QA

Самопроверка PASS по структуре и связям: **11/11 текущих Gate U совпадают с 11 профилями**, 88 unique attribute/evidence IDs с корректными ссылками, все пять пар kind/code воспроизводятся из attributes.csv, NULL/OTHER соблюдены. Суммарно 11 NULL-пар, 13 атрибутов OTHER с предложениями. Нет выдуманной партнёрской доступности и нет новых приглашений/мэтчей. У всех 11 profile classification_qa_status=PASS, owner_review_status=«Ожидает проверки». Это AI self-check, не независимый эксперт и не финальная приёмка.

## Human Gate 3 и короткая команда

Владелец изучает новые шесть профилей и отдельно принимает/возвращает на доработку. Финальную приёмку не выставлять автоматически.

Регулярная команда: **«Collaborator: синхронизируй этап 2 → 3»**. Она означает: перечитать live Google Sheets U, найти только U=«Проверено» и ID, которых ещё нет в Stage 3; дополнить пять типов kind/code/evidence, провести QA, отправить отчёт и остановиться на Owner review. Старые пять/другие ранее созданные Stage 3 профили **не менять**. Для переисследования существующих записей отдельная команда: **«Collaborator: обнови этап 3 для COL-xxxx»**.

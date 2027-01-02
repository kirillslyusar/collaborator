# D87 — независимый Matching Pure Sense: dev comparison

02.01.2027 · self_check COMPLETED / MS-04 REVIEW · Issue #8 OPEN. Входы и метрики зафиксированы до полного расчёта в [run-manifest.json](run-manifest.json), commit 4199641c18b6b2b7921309c5ba4cb5365006f0a9. D87 P1–P3 AGREED для dev, не production; EXP sensitivity, synthetic intents, 0 подтверждённых готовностей.

## Результаты 2×2

| Допуск и правила | Пар с F и I / 18 | Число функциональных возможностей | Совместимые format combinations | Max tie |
|---|---:|---:|---:|---:|
| strict25 / existing | 8 | 10 | 70 | 3 |
| strict25 / +EXP | 9 | 11 | 79 | 3 |
| expanded136 / existing | 8 | 10 | 70 | 3 |
| expanded136 / +EXP | 17 | 21 | 163 | 5 |

9 discovery-only, 5 excluded; 136 scoreable в эксперименте. Никакая из 163 комбинаций не является конкретной идеей: это категории формата для I, 21 — функциональные возможности. При расширении допуска без EXP покрытие не меняется. В комбинации с EXP появляются 9 дополнительных ранжируемых пар; в strict + EXP только 1 дополнительная. Новые EXP в dev, не подтверждение эмпирической закономерности. Старый sensitivity имел 8 партнёров с 97.96; в новом largest tie=5 (67.94), тройка 97.96 и тройка 55.52. Более низкая концентрация не доказывает улучшения реального качества.
Лидеры FUTURO, Смена, Барн 97.96 (равенство, stable ID), потому что площадка функционально обеспечивает применение услуги, а услуга наполнение площадки. Botanic Garden 80.96 (EXP-004), Fiancé 70, Dixon 67.94, Unicorns Out 55.52. Незримая Опора null, не ноль; общий product:fragrance также у I trust nature, не автоматический запрет; competition unknown. Rank не вероятность. Выгоды гипотезы, готовность неизвестна. Список из 3 контрастных пар для обсуждения AI-04 — [review-handoff.json](review-handoff.json), НЕ AI-02 exchange, генерация blocked по D83/контракту до отдельного рассмотрения.

## Проверки и воспроизводимость
- Python stdlib; исходные Git blob hashes всех 7 входов совпали; намеренно изменённый rubric hash отклонён. Два последовательных запуска дали байт-идентичный полный результат (`cmp`).
- Исполненные assertions: F invariant при изменении intent; unknown intent null; leaf/group; soft mismatch; synthetic confirmed pair и format hard blocks; ноль/unknown F; guards; обратное направление EXP-004; semantic not F; discovery-only not numerical; coherent max, 18 пар каждый. Actual request не содержит constraints — synthetic hard negative, не e2e тест hard parser. Правила зафиксированы в конфигурации, не доказанная полезность.
- [Matching Evaluation rows 60–77](https://docs.google.com/spreadsheets/d/1P3NmxOJvVDICTOMneTxogFLL-m8Sfvpjh3NW33PiwNk/edit#gid=1454868509&range=A60:AN77): 18×40, 0 отличий в readback; старые 18 строк 42–59 без изменений; format metadata matches source, dropdown validation passed. Ручной визуальный осмотр не выполнен; проверены нативные значения/форматы. Колонка «Идея» намеренно не содержит придуманных идей, owner idea dropdown пуст до AI-04. Предыдущие результаты сохранены.
- Новых внешних LLM вызовов 0 (0 ₽), основной engine/contract tests не запускались и runtime не менялся. Не независимый Evals.
- Временная папка: взять оригиналы по manifest, именовать как в inputs, запуск `python calculate.py --inputs /path/to/input --output /path/to/full.json`; JSON вариантов выделены из full. [run-summary.json](run-summary.json), [strict_existing.json](strict_existing.json), [strict_exp.json](strict_exp.json), [expanded_existing.json](expanded_existing.json), [expanded_exp.json](expanded_exp.json).

## Human Gate
Проверить бизнес-смысл основания и очередность (не идеи) в таблице, затем согласовать валидный способ подачи данных в AI-04. Вход hybrid-dev запрещено выдавать за real exchange; D83 не разрешает новые вызовы. Принятие MS-04/переход MS-05 отдельно; Q03 остаётся OPEN.

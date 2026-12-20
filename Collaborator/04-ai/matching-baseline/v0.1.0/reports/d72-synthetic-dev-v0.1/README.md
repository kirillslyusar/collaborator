# D72 — три пары, synthetic product review v0.1

20.12.2026 · Issue #3 · dev/self_check, не holdout, не независимые Evals, не продуктовая приёмка. [Таблица](https://docs.google.com/spreadsheets/d/1P3NmxOJvVDICTOMneTxogFLL-m8Sfvpjh3NW33PiwNk/edit#gid=1454868509). Реальные D52 профили, основной Research, контракт и веса D64–D70 неизменны. MB-R05–R08 PROPOSED.

## Метод и входы

Три исходных сценария S001–S003 (Pure Sense × Viamore, Смена, Незримая опора) дополнены явно synthetic декларациями; реальные intent-based прогоны BLOCKED_HYBRID_ORIGIN. S004–S006 — отдельные **полностью вымышленные** аналоги SYN-A × SYN-B/C/D, по одной общей заявке requester с 3 кандидатами. Не меняли origin реального профиля: ID, источники, evidence, gate тестового fixture принадлежат исключительно синтетическому пространству. Использованы существующие helpers `test_matching_output.request/add_candidate`, `test_matching_pipeline.add_claim/declaration`, существующие связи и отдельные вымышленные observations. Базовые фиктивные технические claims сохранены, не представляют реальные факты. В S004/S005 условия met, ресурс площадки confirmed, direct_competitor=false; organization/geography full, audience/aesthetic partial; направленные geography_preference full, audience_preference partial. S006: direct_competitor=true при hard запрете SYN-A. Все это вводные эксперимента, не проверенные характеристики исходных проектов. Цели и форматы общие для SYN-A; интересы/предпочтения не подменяют профиль. Нет поведения или outcome.

## Результат вычисления

| Сценарий / кандидат | Место | RankScore | Compatibility | Functional A/B | Intent A/B | Semantic A/B | Context A/B | Coverage | Риск |
|---|---:|---:|---:|---|---|---|---|---:|---|
| S005 / SYN-C | 1 | 82.7553 | 93.2980 | 100/100 | 83.6066/96.5116 | 50/50 | 87.5/87.5 | 0.774 | no_signal |
| S004 / SYN-B | 2 | 77.7046 | 87.6038 | 84/84 | 95.9016/97.0588 | 50/50 | 87.5/87.5 | 0.774 | no_signal |
| S006 / SYN-D | — | — | — | — | — | — | — | — | excluded before fit |

S005 REL-010/024: ENABLES (100); S004 REL-006/021: COMPLEMENTS (80 + 4 за дополнительный независимый сценарий = 84). Semantic 50 — заданная partial aesthetic при неизвестной тематике; context 87.5 — организация/география full, аудитория partial. Coverage берётся по меньшей стороне; K_coverage=0.887; K_risk=1 (нет сигнала, не доказательство отсутствия риска). Тестовая оценка выше у площадки за счёт функционального правила ENABLES, несмотря на более низкий Intent A. Исключённая строка не получает 0, поскольку не проходит жёсткий фильтр. Эти числа зависят от специально заданных synthetic conditions, а не свидетельствуют об эффективности ранжирования реальных проектов. Относительных реальных мест нет.

Идеи в Sheet: подарочный набор / персональная сессия (S001/S004), парфюмерный бар / презентация аромата (S002/S005); S003/S006 — отрицательный сценарий прямой конкуренции (не доказано для реальных проектов). Ручные бизнес-гипотезы для product review, не AI-04 и не генерация LLM продукта; две идеи одной пары наследуют один score только в synthetic run.

## Проверки

- Локальные runtime, конфигурация, тестовые helpers, валидатор и схемы сверены с Git blob SHA main. 60/60 matching tests, 77/77 contract tests PASS (Python 3.12).
- Один совместный synthetic request, response status ok, strict validate_exchange PASS, детерминированный повтор идентичен; 2 ranked, 1 excluded. Точных положительных значений заранее не подбирали; это dev demonstration не benchmark.
- Отдельная отрицательная проверка на копии ранее сохранённого real Exploration request: dataset_mode=hybrid, mode=intent_based, добавленная synthetic source + intent для COL-0012; `match` отклонён с BEHAVIOR_OR_INTENT_ORIGIN. Никаких правок валидатора.
- Google Sheet: существующие 3 hybrid сценария получили blocked, 3 synthetic — evaluated; 102 декларации (7 ранее + 95 добавлены), 9 constraints, 40 pair context, 10 review rows (5 hybrid без баллов и 5 synthetic, включая исключение). События/outcome не создавались. Readback всех записанных блоков успешен, hard строки проверены по userEnteredValue; wrap и контрольная validation подтверждены API. Нативная визуальная проверка не проводилась.
- Reproduce из baseline: `python matching_output.py reports/d72-synthetic-dev-v0.1/request.json <new-output-dir>`. [request.json](request.json), [response.json](response.json), [diagnostics.json](diagnostics.json), [matching-report.csv](matching-report.csv).

## Human Gate

Владелец оценивает конкретные идеи, обе выгоды, условия и ожидаемую выдачу, а не код. Отдельное решение нужно для совместимости смешанного origin (Q21) и дальнейшего пересмотра Fit/форматов, если продуктовая проверка выявит проблему (Q03). Не закрывать Issue.

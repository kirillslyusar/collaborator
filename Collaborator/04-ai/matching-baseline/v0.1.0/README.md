# MB-02 — конфигурация Matching Baseline v0.1.0

**19.12.2026 · D66 AGREED (принципы), наполнение REVIEW (owner gate), связи HYPOTHESIS.** Issue [#3](https://github.com/kirillslyusar/collaborator/issues/3). Это локальная конфигурация baseline, не новая таксономия, не AI-02 schema и не анкета/UX.

| Пункт | Артефакт |
|---|---|
| MB-02.1 | [dictionaries.json](dictionaries.json): 5 категорий / 16 целей |
| MB-02.2 | Там же: 7 категорий / 30 форматов, категория или конкретный сценарий |
| MB-02.3 | [tag-classification.json](tag-classification.json): 18 из 18 Tag; 7 доступны для явно выбираемых интересов, 11 — только профильный контекст. 4 тематические группы с реальными кодами |
| MB-02.4 | dictionaries.json: формат, география, необязательная аудитория; неизвестное отдельно от no_preference |
| MB-02.5 | [attribute-relations.json](attribute-relations.json): 5 SEMANTIC_RELATED; не заменяют Functional Fit |
| MB-02.6 | 8 типов ограничений; 34 связи (7 COMPLEMENTS, 19 ENABLES, 5 SEMANTIC_RELATED, 3 SUBSTITUTES), EQUIVALENT поддержан как тип, явных пар нет |

## Применение и границы

- Сначала разрешение точного kind+code и однозначных aliases исходной таксономии, затем направленные/симметричные правила. Каждая связь имеет ID, тип, два endpoint, условия, сценарий (для функциональных), потенциальную выгоду для A и B, rationale и HYPOTHESIS. Положительную функцию не выводить из SEMANTIC_RELATED; SUBSTITUTES — лишь риск конкуренции. Не создавать транзитивные связи.
- Таксономия v0.2-pilot, 70 кодов; 65 пригодны для ссылок конфигурации по пилотному статусу, 4 deprecated и 1 requires_current_evidence исключены. Это не означает разрешение конкретного claim. В профилях не изменять коды, доказательность, QA, availability.
- Категории интересов — UI-представление существующих Tag; четыре группы предложены на текущем узком наборе, пустые группы не создаются. Явный выбор пользователем не равен факту профиля. Gender-neutral/minimalist/handmade могут быть интересом только при явном выборе; sustainability:packaging_takeback — конкретная практика, не широкий интерес к устойчивости.
- Формат указан как предпочтение; только явно исключительный формат становится hard constraint. География — роль места и сценарий, а не простое равенство городов. Различать отсутствующую декларацию и явное «без предпочтения». Аудитория — необязательное предпочтение, неизвестная аудитория не равна несовместимости. Не выводить намерение по отрасли.
- Локальный mapping к строковым полям intent.goal / interest.description / preference.description / constraint.description и hard в неизменном v0.2.0 предложен в dictionaries.json; точный синтаксис параметров, парсер и fixtures в MB-04/05. Отдельный слой конфигурации; source_ref, origin и существующие ID обязательны; неизвестный текст не угадывать. Никаких новых полей request/response.
- Условия связей — текстовые сценарные предпосылки для ревью, не исполняемый DSL. Для применения нужны допустимые claims разных проектов, проверка ограничений и применимости; непроверенная доступность/условие — unknown, условная гипотеза, не подтверждённый факт. Автоматизация условий, веса, агрегирование, нормализация, пороги и coverage — MB-03/05, Q03 OPEN. Не присваивать числовой балл неизвестному и не удваивать основание.
- Источник гипотез: определения кодов текущей таксономии и D66; историческое исследование — контекст, не доказательство эффективности связи, не разметка outcome. Не связывать правила с конкретными реальными партнёрствами.

## Проверка

Из этой директории: `python validate_config.py` (Python 3, стандартная библиотека). Проверка разработчика, D51 self_check, не независимые Evals.

Фактический результат локально на копиях GitHub: PASS structural; уникальность ID/пар, разрешение кодов, полная классификация тегов, группы/форматы/ограничения, направления, условия, выгоды, статусы, отсутствие прямых весов и проверка неизменных полей контракта; 10/10 негативных мутаций отклонены. 19 проектов (7 PASS / 12 NEEDS_REVIEW), 150 атрибутов, 150 evidence; 34/34 правил имеют существующие коды у разных проектов при исключении исторических/исключённых атрибутов, но это **не** 34 допустимых мэтча и не проверка claim eligibility. Mapping, gates, актуальность, полнота и семантика фактов остаются MB-04; независимые Evals NOT EVALUATED.

Снимок источников (Git blob SHA):
- taxonomy.csv `bf74eae4fc63a6679331dc6d14d16b3404b4c076`
- projects.csv `2f4de8d7485bf831e958f85fcf1bfd0982b501b8`
- attributes.csv `bba37e969e3fb704508c6a328018c6d55c341488`
- evidence.csv `33d24dae0f7b3fdb9f93df47194815ca0aeeca44`
- common.schema.json `6755dfe20d8eff294c0cc30c72731190a9ea611e`
- matching.schema.json `a9dff4d36751b55971b2b8ff700b5f0628fbf4a7`

Нет запуска Matching, продуктовых LLM-вызовов, изменения реальных данных, обучения или новых datasets. Никаких действий с пользователями. Следующий gate: владелец принимает наполнение v0.1.0; затем MB-03. Q03/Q17 OPEN; Issue #3 открыт.


## Приёмка владельцем — D67, 19.12.2026

Наполнение MB-02.A–C и технические решения приняты. Связи остаются HYPOTHESIS; результаты проверок и ограничения выше неизменны. Следующий этап MB-03, предварительная модель согласована, детализация OPEN Q03.

## MB-05.1–05.4 — implementation (REVIEW)

See [implementation-notes.md](implementation-notes.md) for the read-only AI-02 request adapter, scoped hard constraints, inter-attribute resolver, four directional Fits and executed local regression checks. `matching_engine.match(request)` now accepts an AI-02 request, not arbitrary normalized pairs. No strict response/CSV yet; real CSV mapping/claim QA/gates and independent Evals remain open. Technical structured evidence mapping is PROPOSED; rules remain HYPOTHESIS.

## MB-05.5 — ranking (REVIEW)

[Implementation notes](implementation-notes.md): defensive scoring, deterministic ranks/bands, coefficient breakdown and run fingerprints. 46 test methods PASS; 30 dev vectors without skips; 77 AI-02 tests PASS. Existing weights unchanged. Noncompetition soft numeric policy and empirical effectiveness remain OPEN; MB-05.6 next.

## MB-05.6 — strict response / reporting (REVIEW)

`python matching_output.py <request.json> <new_output_directory>` produces validated AI-02 response.json, diagnostics.json and matching-report.csv. See [implementation notes](implementation-notes.md) and [synthetic sample](examples/synthetic-mb05-6/). 59/59 Matching test methods and 77/77 contract tests PASS. No actual user actions or real-profile runs. Next MB-06.

## MB-06 — verification / readiness

[Report and artifacts](reports/mb06-dev-v0.1.0/README.md): 60 developer test methods including all 30 replay outcomes, 77 contract tests, real-data readiness and non-ranked code-shape inventory. MB-06.2 real run BLOCKED by missing contractual metadata; no actual matches or ranks. Format coverage 14/30 (media 0/5), needs review. Issue open.

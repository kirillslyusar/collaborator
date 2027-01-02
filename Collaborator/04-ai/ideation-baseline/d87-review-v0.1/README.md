# D87 → AI-04: подготовка трёх пар для продуктового review

02.01.2027 · OFFLINE PREPARED / PROVIDER BLOCKED · Issue #8 MS-04 REVIEW; Issue #4 AI-04 продолжается в согласованных границах. D83: дополнительных оплачиваемых вызовов нет. Не изменение контракта, не новый рабочий pipeline, не acceptance.

## Результат preflight неизменного AI-02 v0.2.0

| Pure Sense × | Ранг D87 | Допустимые claims старого real snapshot | Исходный Matching prior | Exploration | Intent-based | Review packet strict + documented |
|---|---:|---:|---|---|---|---:|
| Смена | 97.96 | 6 | нет | MATCHING_SCOPE | MATCHING_SCOPE | 6+14=20 |
| Dixon Cosmetics | 67.94 | 5 | да (2 fact refs, semantic only) | PREFLIGHT_OK | NEEDS_DECLARED_INTENTS | 5+11=16 |
| Unicorns Out | 55.52 | 5 | нет | MATCHING_SCOPE | MATCHING_SCOPE | 5+12=17 |

Числа на пару включают атрибуты Pure Sense (повторяются между пакетами). Один excluded у Unicorns Out; не отправлять как основание. Статус PREFLIGHT_OK означает лишь проверку валидной исходной цепочки, не качество идей. В контексте реальных деклараций нет; подмена synthetic origin на real запрещена. В исходном matching не допущены Смена и Unicorns Out, создавать мнимый prior нельзя. D87 rank — hybrid-dev score, не AI-02 real exchange.

## Артефакты

- [preflight-summary.json](preflight-summary.json)
- [Смена](COL-0472.json), [Dixon](COL-0001.json), [Unicorns Out](COL-0005.json)
- [prepare_review.py](prepare_review.py)

Пакеты содержат краткие описания, реальные source-backed атрибуты и оригинальные тексты, evidence refs, URL/дату/ограничения; strict vs documented разделены. Stored evidence не re-verified. Синтетические цели/форматы отдельно origin=synthetic; функциональные гипотезы, score и применимые категории форматов не являются готовыми идеями. Доступность, согласие, ограничения и конкуренция неизвестны. Нет поля contract version/component/run_id, execution_allowed=false, ideas=null. Нельзя подавать эти JSON в production runner или напрямую в LLM до утверждения dev-protocol.

## Предлагаемый следующий шаг (PROPOSED, не исполнен)
1. Вариант A (рекомендация): отдельный минимальный dev-only adapter для трех review packets с собственным строго маркированным смешанным входом. Не менять AI-02. Использовать существующие transport, JSON output body, prompt logic и проверяемые форму/ссылки, но не создавать фиктивный contract-valid prior. Отдельный dev output и evidence validation со списком допустимых source-backed IDs и explicit assurance; documented не считать AI-02 verified facts. При проверке идеи отмечать material unknown, запрет выдуманных ресурсов/согласия, provenance, двустороннюю выгоду, различимость. Независимый Validation отдельным вызовом. До реального запуска подготовить offline tests, ledger/reservation и стоп-условия, локальный runbook (PowerShell). Согласовать отдельный dev-only протокол и разрешение на передачу этих открытых исследовательских данных провайдеру.
2. Альтернатива B: только Dixon real Exploration через неизменный runner с исходным утверждённым контекстом; нет synthetic intent и D87 rank/оснований; не отвечает цели 3-pair эксперимента. Для других реальных пар нужен новый достоверный AI-02 Matching prior, а для real intent — реальные декларации; не фабриковать.
3. Предложение пилота: Qwen4, 3 генерации по до 2 различных идей (можно 0), до 6 отдельных Validation, ≤9 попыток, без retries, остановка при critical/output contract, unknown usage, исчерпании бюджета. Предварительный ориентир 50 ₽ по оценочной политике и историческим тарифам D79 (recheck RUB перед запуском); не подтверждённая цена, без provider hard cap. Предельный размер финального запроса и расход рассчитать после фиксации prompts, не по размеру review packets. Новые платные вызовы D83 требуют отдельного разрешения; прежний comparison ledger не разблокировать. Только локально, ключи в env, без секретов в Git/отчётах.
4. После owner approval и технического preflight — генерация и Validation, записать конкретные идеи/вклады/выгоды/условия/вердикт в существующие rows 60–77 Matching Evaluation по project_id, сохранить rank партнёра, одну основную идею и альтернативы отдельно, решение владельца. Не заполнять сейчас колонку идей вручную. Не считать dev score вероятностью и не объявлять независимые Evals.

## Проверки
- 23 скопированных исходных файла сверены по Git blob SHA; реальные source URLs не проверены повторно.
- Исходный Matching exchange валиден; фактические preflight причины выше получены неизменным валидатором / runner scope. 77/77 AI-02 unit tests, 20/20 AI-04 test_runner, jsonschema 4.26.0, offline.
- Два запуска подготовки дали байт-идентичный full JSON (cmp). Ссылки attribute/evidence/project и tier проверены, все refs D87 присутствуют в соответствующем пакете, unsupported исключены, synthetic intent не попал в real exchange.
- Ни одного внешнего вызова, 0 ₽. Никаких новых идей, ни одного статуса provider/validation success. Таблица не изменена в этом шаге. Runtime/контракт/реальные профили/решения не изменены. Нет независимой оценки.

## Воспроизводимость
Входы pinned на исходный commit 6fef4e56a54532f513c58af4e974aebfad19d73a; скопировать в scratch под указанными именами:
- `handoff.json` ← `Collaborator/04-ai/matching-baseline/ms03-functional-separation-dev-v0.1/review-handoff.json` (`6ba7b3ca7bb0d2e6ec95c68a847e16e298ebb0f5`)
- `rank.json` ← `Collaborator/04-ai/matching-baseline/ms03-functional-separation-dev-v0.1/expanded_exp.json` (`247b6ef4e9c2079da8d302ed48b2f55c289ad9d8`)
- `admission.json` ← `Collaborator/04-ai/matching-baseline/ms03-expanded-dev-v0.1/admission.json` (`9637af2eb8d33e47940c44c0d154244e04969b29`)
- `overlay.json` ← `Collaborator/04-ai/matching-baseline/ms02-dev-v0.1/intent-overlay.json` (`da9cbb1d9d79456bf3000e2fb7d7f226740a03a8`)
- `attributes.csv` ← `Collaborator/02-research/data/structured-profiles/attributes.csv` (`bba37e969e3fb704508c6a328018c6d55c341488`)
- `evidence.csv` ← `Collaborator/02-research/data/structured-profiles/evidence.csv` (`33d24dae0f7b3fdb9f93df47194815ca0aeeca44`)
- `projects.csv` ← `Collaborator/02-research/data/structured-profiles/projects.csv` (`2f4de8d7485bf831e958f85fcf1bfd0982b501b8`)
- `request.json` ← `Collaborator/04-ai/matching-baseline/v0.1.0/reports/mb06-pure-sense-2026-12-20/request.json` (`8fc57e47145335a6f971407f5a945c51bc9c93c8`)
- `response.json` ← `Collaborator/04-ai/matching-baseline/v0.1.0/reports/mb06-pure-sense-2026-12-20/output/response.json` (`82878afe5161d821f990f6231b7cf8bd0325ed8f`)
Запуск `python prepare_review.py --inputs /path/to/scratch --runner-dir /path/to/repo/Collaborator/04-ai/ideation-baseline/v0.1.0 --output /path/to/prepared.json`. Скрипт использует неизменный runner и contract. Full result разделён на summary и 3 JSON packets. Следующий gate: согласование варианта A/B и бюджета/условий, затем offline implementation; фактический запуск только после готовности.


## D88 AGREED — implementation
[Локальный runbook](live-runbook.md) · [preflight](preflight-d88.json) · [live adapter](live_review.py) · [тесты](test_live_review.py). Адаптер реализован и offline проверен, платный прогон ещё не запущен. Предложение выше сохранено как исторический контекст; D88 разрешил новый ограниченный эксперимент.

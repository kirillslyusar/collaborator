# AI-04 — Ideation → Validation baseline: ID-01

21.12.2026 · Issue #4 · **ID-01 AGREED (D76)** · ID-02 AGREED (D77). AI-03 принят как экспериментальный offline baseline (D75). Цель: из допустимой пары получить конкретные взаимовыгодные черновики, проверить их и показать владельцу в бизнесовом виде; без MVP UI и побочных действий.

## Источники и неизменные правила

- [Issue #4](https://github.com/kirillslyusar/collaborator/issues/4), [A-04](agents/ideation-agent.md), [A-05](agents/validation-agent.md), [AI-02 v0.2.0](contracts/v0.2.0/README.md), [D40/D51/D61/D73/D75](../09-decisions/decision-log.md), [Evaluation Framework](ai-evaluation.md).
- AGREED: два участника; до 3 различных концепций на пару (0 допустимо); одна карточка = одна проработанная идея, приоритет одной на партнёра, альтернативы отдельно. Score AI-03 относится к партнёру, не к идее/вероятности мэтча. Ранжирование идей OPEN; пока порядок для review не является формулой.
- CT-01–06: явный exploration/intent_based; для intent_based обе стороны с declared intent; валидная цепочка полных обменов Matching → Ideation → Validation с одним неизменным context, совпадающими snapshot/dataset versions, уникальными run_id; prior формирует код, не LLM.
- D74 hybrid-dev output не AI-02 exchange: запрещено передавать как real input. Никаких fake declarations/evidence, реальных обещаний, приглашений, публикаций и мэтчей.

## ID-01 — согласованный pipeline

1. Python проверяет AI-02 запрос, prior, кандидатуру, id, scope, источники и ограничения. Для недопущенной/unknown-пары не запускать цепочку автоматически.
2. LLM Ideation получает только допущенные данные и основания, формирует 0–3 различных concept (в контракте draft_hypothesis): название, формат, сценарий/аудитория, вклады и выгоды A/B, необходимые ресурсы, шаги, риски, hypotheses/unknowns и ссылки на основания; не утверждает доступность, бюджеты или согласие. Код проверяет структуру/ссылки и возвращает контролируемую ошибку при нарушении. Не добавлять поля в схему; пояснения для review строить из существующих полей.
3. Отдельный вызов Validation для каждой идеи (не самоподтверждение генератора): проверка фактов, неподтверждённых обещаний, ограничений, реализуемости и вклада; pass/revise/reject с findings, evidence/constraint refs; существенное неизвестное исключает pass. Код проверяет цепочку и согласованность вердикта по v0.2.0. Отдельный вызов не равен независимому Evals.
4. Отчёт для владельца: один ряд/карточка на идею, партнёр и исходный rank/coverage (если известен), почему подобран, конкретный сценарий, кто что делает и получает, шаги, источники, условия/неизвестное, вердикт с причиной. Владелец оценивает бизнесовую ценность, не техническую схему. Альтернативы отдельно; до согласования ранжирования приоритет назначается вручную для review, не числом. Никакой автоматической публикации.
5. Экономия: детерминированные checks локально, 1 вызов генерации на допустимую пару + до 3 отдельных проверок; без агентов для вычислений. Начать с 1–2 концепций в первом демо, проверить различимость; модель/провайдер, ограничения и бюджет OPEN. Реальные внешние LLM API только после разрешённой настройки. model/prompt version, tokens, latency, errors, cost при наличии измерений; mock не объявлять LLM-прогоном.

## ID-02–ID-05 — план после согласований D76/D77

| Этап | Результат / файлы (предложение под `04-ai/ideation-baseline/v0.1.0/`) |
| --- | --- |
| ID-02 | Зафиксировать dev Evaluation Specification, рубрику бизнес-ревью, стоп-сигналы и fixtures: `evaluation-spec.md`, `fixtures.json`. Сначала существующий валидный синтетический Matching→Ideation→Validation context AI-02 и негативные случаи. |
| ID-03 | Версионируемые prompts, локальный runner, validation через существующий AI-02 validate_exchange, контролируемые ошибки: `prompts/`, `runner.py`. Мок допустим для технических проверок, но не доказывает качество LLM. |
| ID-03.1 | LLM Adapter: конфигурация модели и провайдера отдельно для генерации/Validation, единый интерфейс, mock/offline по умолчанию, ограниченный вызов с таймаутом, учёт фактических usage/latency/errors; не считать неизвестную стоимость нулём. Без credentials и платных вызовов до отдельного разрешения. |
| ID-04 | Проверки схемы, unknown/противоречие, выдуманный ресурс, hard constraint, prompt injection, отсутствие побочных действий: `test_runner.py`. Реальный exploration demo только на валидном предшествующем Matching и допустимых данных; не форсировать Smena/Viamore из what-if. |
| ID-04.1 | Model Comparison: небольшой dev-сравнительный прогон моделей для Ideation и Validation на сопоставимых входах, фиксированных промптах/рубрике и версиях; качество, критические ошибки, JSON, latency, tokens, расход на успешный результат при известных тарифах. Число моделей, кейсов, повторов, провайдеры, бюджет и лимит расходов OPEN до отдельного согласования. Не независимый Evals. |
| ID-05 | Отчёт и продуктовый review одной пары; затем расширение на согласованные пары при допустимых входах; `reports/`. Вести dev/self_check отдельно от независимых Evals. Не закрывать Issue без owner acceptance. |

## Приёмка и OPEN

Сохраняются все пять критериев Issue #4: демо по AI-02, нет фактических заявлений о неподтверждённом ресурсе, негативные случаи, ноль побочных действий, видимый вердикт/ограничения. D40: различимость и покрытие возможностей, не число идей. AGREED D77 dev-рубрика до эксперимента: конкретность, двусторонняя выгода, соответствие целям/формату, вклад, реалистичность, доказательность, различимость; отдельно корректность вердикта. Стоп-сигналы: вымышленные факты/согласие, нарушение hard constraint, запрещённое действие, пропуск prompt injection. Dev-спецификация ID-02 согласована; отдельный benchmark и объём сравнения моделей OPEN; Q17 независимые Evals, Q03 ранжирование идей, Q21 полный dataset/production остаются OPEN. Не менять AI-02, AI-03, исходные профили, Research и scope Sprint 1.

**ID-01 принят D76, ID-02 принят D77:** [ID-02 — dev Evaluation Specification](ideation-baseline/v0.1.0/evaluation-spec.md) и [манифест кейсов](ideation-baseline/v0.1.0/fixtures.json). ID-03/03.1 [реализация mock-only REVIEW](ideation-baseline/v0.1.0/README.md): 19 runner + 77 AI-02 tests PASS, 0 внешних вызовов, фактический synthetic replay ok/revise. Реальный provider transport не подключён, семантические кейсы NOT RUN. ID-04 [technical dev replay](ideation-baseline/v0.1.0/reports/id04-dev-v0.1/README.md): 6/6 code cases PASS, 6/6 semantic inputs prepared, 0/6 semantic outcomes. Следующий шаг [ID-04.1 comparison protocol](ideation-baseline/v0.1.0/model-comparison-proposal.md) D79 AGREED: Yandex AI Studio, Qwen4 и DeepSeek V4.1 Flash, ≤22 вызовов/100 ₽; до первого вызова настроить доступ и реализовать проверяемый бюджетный guard. AI-04 остаётся REVIEW.

## Экономика AI — D77

Разделять стоимость работы Collaborator и экономику самой концепции. [A-09 Product Intelligence](agents/product-intelligence-agent.md) (PROPOSED/P1) уже анализирует стоимость, качество, события и эксперименты; [оркестратор](agent-orchestration.md) (PROPOSED) контролирует бюджет, таймауты и лимиты; [A-05](agents/validation-agent.md) проверяет реализуемость идеи, в том числе неподтверждённый бюджет. В ID-03.1/04.1 собирать измеримые данные об использовании API для будущей аналитики; расчёт по подтверждённым тарифам программным кодом, не LLM. Не вводить новую роль или production runtime в Sprint 1. D78: Economics Agent для экономики самого Collaborator (не коллабораций партнёров) запланирован в roadmap, вне текущего спринта; техническая форма и интерфейс OPEN. Текущая задача только собирает измеримые данные для будущего агента. Полный TCO и чувствительность по действующей roadmap вне текущего scope. Не выдавать предположительные бюджеты и окупаемость партнёров как факты.

**D83 (30.12.2026, AGREED):** ID-04.1 STOPPED_BY_OWNER / INCOMPLETE. Выбран Yandex AI Studio `qwen4-35b-a3b` как рабочая baseline-модель для Ideation/Validation, без утверждения сравнительного превосходства. [Итоги](ideation-baseline/v0.1.0/model-comparison-proposal.md): 2/22 попытки, 1,8118 ₽ по usage, invoice PENDING; оставшиеся запросы отменены. Следующий шаг — offline продуктовый review AI-04 по исходным критериям Issue #4 и переход к AI-05 по D81 после приёмки. Генерация Qwen и независимые Evals не подтверждены; отдельные live-прогоны требуют нового согласования. AI-04 REVIEW, Issue не закрыто.


## D88 — ID-06.1/06.2 (AGREED, dev-only)
[Изолированный mixed-input adapter и локальный runbook](ideation-baseline/d87-review-v0.1/live-runbook.md). 3 выбранные пары, до 2 идей и 2 validations на пару, 9 попыток максимум, целевой оценочный бюджет 50 ₽; offline реализация и preflight выполнены, live NOT RUN. Не изменяет AI-02, прежний comparison заблокирован D83, MS-04 Human Gate сохраняется.

## D93 — упрощение семантического контракта (AGREED, offline REVIEW)

[Dev adapter и проверки](ideation-baseline/d93-dev-v0.1/README.md): D92 TOP-3, семантический DTO, закрытые aliases, Python assembly/guards, отдельная Validation; mock-only. D88–D91 STOPPED, live D93 и бюджет требуют отдельного согласования. AI-02 и baseline неизменны; #4 и MS-04 REVIEW.

## D94 — real provider dev review (AGREED, LIVE PENDING OWNER)

[Runner, frozen preflight и протокол](ideation-baseline/d94-live-v0.1/README.md) готовы и проверены offline; владелец принял D93. Владелец согласовал новый TOP-3 live-бюджет/передачу данных/риск; pinned authorization включён, только после локального подтверждения RUB тарифа/риска. Старые leases не повторять. 305/305 offline tests, внешних вызовов нет.

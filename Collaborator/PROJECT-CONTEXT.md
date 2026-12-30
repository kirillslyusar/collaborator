# Collaborator — контекст проекта

Актуализация: 21.12.2026. Статусы решений определяются [Decision Log](09-decisions/decision-log.md).

## Продукт
Collaborator помогает независимым брендам, студиям и креативным проектам находить партнёров, придумывать взаимовыгодные коллаборации и реализовывать их. Первый целевой интерфейс — Telegram Mini App.
- Creative Network — сеть проектов и их возможностей.
- AI Collaboration Engine — исследование, рекомендации партнёров, генерация и проверка идей.
- Collaboration Workspace — дальнейшая совместная работа.

AGREED: мэтч только после явного взаимного интереса; отдельная простая админка для модерации и наблюдения за AI-идеями. Рейтинг DEFERRED. Конкретные границы MVP, 15 UC, девять AI-ролей, Orchestrator–Worker и стек Next.js/TS/PostgreSQL не утверждены как обязательная реализация.

## Стратегия
Сначала формируем функционально разнообразную сеть и доказательные профили, затем проверяем offline AI Engine и ценность идей с реальными проектами, после этого уточняем UX и MVP. Равномерность категорий не самоцель; потенциальная взаимодополняемость не равна реальному сотрудничеству.
HYPOTHESIS: персональная идея с конкретным партнёром повышает вероятность взаимного интереса; ядро ЦА 1–3 тыс. проектов РФ не подтверждено. Curated concierge — направление проверки спроса, не утверждённый интерфейс.

## Текущий этап
Sprint 1 — подготовка данных и offline AI Collaboration Engine (Issues #1–5). Исследовательский контур работает по явным командам, автономный runtime отложен (#6).
- Discovery: единый реестр, Screening, дедупликация, выбор владельцем.
- Research: доказательное исследование выбранных ID, ICP и QA, приёмка владельцем.
- Structured Profiles: пять типов атрибутов, evidence, общая таксономия, сегменты, QA и отдельная приёмка.
- Network Intelligence: обратная связь Stage 3 → Stage 1, не четвёртый этап.

AI-01 принят владельцем 18.12.2026 (D52): пилот из 19 профилей и Dashboard, тестовая партия 10+10. Остаточная QA и ограничения функциональной проверки остаются в отчётах; приёмка не заменяет независимый Evals. AI-02 принят по D63 (77/77 offline contract tests, ограничения в отчёте). AI-03 принят владельцем как экспериментальный offline Matching baseline (D75): D64–D74, [итоговый dev-отчёт](04-ai/matching-baseline/v0.1.0/reports/d74-hybrid-dev-v0.1/README.md), 70 matching + 77 AI-02 тестов. Реальное качество/готовность партнёров, калибровка и независимые Evals не подтверждены; Q03/Q17/Q21 OPEN. Текущая задача — AI-04, [Ideation → Validation / Issue #4](https://github.com/kirillslyusar/collaborator/issues/4). [ID-01](04-ai/ideation-baseline-plan.md) AGREED D76: существующий AI-02 v0.2.0, отдельные генерация и проверка, один бизнесовый черновик на карточку (D73), без MVP UI или реальных действий. [ID-02](04-ai/ideation-baseline/v0.1.0/evaluation-spec.md) AGREED D77 (dev fixtures NOT RUN); ID-03/03.1 [локальный runner, prompts и mock-only adapter](04-ai/ideation-baseline/v0.1.0/README.md) реализованы REVIEW (19/19 + 77/77 тестов, 0 external calls); ID-04 [technical dev replay](04-ai/ideation-baseline/v0.1.0/reports/id04-dev-v0.1/README.md): 6/6 code cases PASS, 6/6 semantic inputs preflighted, 0/6 semantic runs; ID-04.1 [comparison plan](04-ai/ideation-baseline/v0.1.0/model-comparison-proposal.md) D79 AGREED: Yandex AI Studio, Qwen4 и DeepSeek V4.1 Flash, ≤22 вызовов/100 ₽; [D79 preflight](04-ai/ideation-baseline/v0.1.0/reports/id04-yandex-preflight.json) BLOCKED: нет подтверждённого жёсткого лимита входных оплачиваемых токенов; 29/29 технических тестов + 77/77 AI-02, 0 внешних вызовов. D79 checkpoint: HTTP transport, доступ/тариф аккаунта и LLM quality NOT EVALUATED; D80 уточнил целевой бюджет 100 ₽, допустимый общий предел 300 ₽ (оценочная политика); [локальный smoke Qwen ID2-07](04-ai/ideation-baseline/v0.1.0/yandex-smoke.md) выполнен владельцем 30.12.2026: [отчёт ID2-07](04-ai/ideation-baseline/v0.1.0/reports/id04-d80-qwen-smoke-2026-12-30.md), ok/reject, dev-case PASS, 1 вызов, 3222 токена, 0,6506 ₽ по usage, 8,3 с; фактическое списание не сверено. Остальные вызовы не включены. Экономика AI: учёт usage/cost; D78 Economics Agent для экономики самого Collaborator запланирован в roadmap, DEFERRED вне Sprint 1; техническая форма OPEN. Текущие числа и снимки смотреть в Dashboard, не в этом документе.

**D53–D58, AGREED:** целевая логическая модель, атомарная доказательность AI-02 и единый интерфейс Human Gates утверждены; владелец принимает проект на листе каждого из трёх этапов, QA & Review и AI Review — отдельные очереди. D57: единый Network Contribution от предварительной оценки Discovery до уточнения Research и наследования Stage 3; P1–P3 только legacy в целевой модели. D58 уточняет допуск по QA, повторное ревью версий, готовность, обработку исключений и правила AI-02. [Runbook](02-research/research-automation-runbook.md) содержит тестовую копию и границы перехода. D71: интерфейс пяти исследовательских листов перенесён в основную Google Sheet, добавлен Matching Review; readback выполнен. GitHub CSV и контракты сохраняются, полная D53 и сквозная проверка workflow OPEN. Использовать секцию D71 Runbook; тестовые копии не рабочие.

**D81 (30.12.2026, AGREED):** [ближайший рабочий спринт](08-delivery/development-plan.md) — ориентир 10 рабочих дней, завершение AI-04 и AI-05 в существующих границах с демонстрацией сквозного offline Engine. Сначала D80 локальный smoke, затем сравнение и продуктовый review, Golden Dataset и Evaluation baseline. После приёмки — проверка продуктовой ценности; отдельное исследование Research automation и онбординг; MVP UI после проверки ценности. Нового бюджета и расширения scope нет.

## Будущие направления (D41–D45, вне расширения Sprint 1)
Разделять объективный профиль, намерения, предпочтения/интересы и фактическое поведение. До рынка подготовить отдельные Hybrid/Synthetic Dataset и оценку AI; способ обучения и модель определяются экспериментами, не обязательно fine-tuning. Онбординг — отдельное исследование целей, интересов, форматов, ограничений и желаемых партнёров. Синтетические данные не являются реальными фактами или outcome. D72: [экспериментальное хранилище](04-ai/matching-baseline/v0.1.0/hybrid-dataset-storage.md) DS-01–DS-06 согласовано; семь вкладок, три dev-сценария. Реальный автоматический intent-based запуск с synthetic declarations запрещён проверкой origin. D74: отдельный dev-only hybrid adapter реализован без изменения v0.2.0; Q21 для полного датасета/production OPEN. Полноценный датасет и обучение отложены.

## AI Evaluation Framework (D51, AGREED)
Общая методология Evals для исследовательских и продуктовых AI-компонентов, алгоритмов, интеграций и сквозных сценариев: спецификация поведения, заранее согласованный benchmark и критические ошибки, smoke/dev/holdout, версионирование и независимая оценка. Операционный QA и реальный продуктовый эффект оцениваются отдельно. [Единый контракт](04-ai/ai-evaluation.md). D51 — стратегическое требование, не расширение Sprint 1: AI-05 остаётся в текущем scope, инфраструктура и дополнительные выборки не запускаются.

## Навигация
- [Правила работы](AGENTS.md) · [Решения](09-decisions/decision-log.md) · [Открытые вопросы](09-decisions/open-questions.md) · [Дорожная карта](08-delivery/development-plan.md)
- [GitHub Issues](https://github.com/kirillslyusar/collaborator/issues) · [GitHub Project](https://github.com/users/kirillslyusar/projects/1)
- [Research Runbook](02-research/research-automation-runbook.md) · [Discovery CSV](02-research/data/creative_projects_working_registry_v01.csv) · [Research Sheet](https://docs.google.com/spreadsheets/d/1rW7egy4PH_GIvn83mwTzINbxNhWJTHVaMah3Y_CpP9M/edit)
- [Stage 3 контракт](02-research/data/structured-profiles/README.md) · [Сегменты](02-research/data/structured-profiles/README-segments.md) · [Network Intelligence](02-research/network-intelligence.md) · [Dashboard](https://docs.google.com/spreadsheets/d/1IAhlhVowGg1qhp7z1xZYgZN3Tt7PY5SCiwvGQ3-qa4c/edit)
- [Продукт](01-product/product-vision.md) · [БТ](01-product/business-requirements.md) · [MVP](01-product/mvp-scope.md) · [UC](03-ux/use-cases.md) · [CJM](03-ux/customer-journey.md) · [Статусы](03-ux/collaboration-lifecycle.md)
- [AI Strategy](04-ai/ai-strategy.md) · [AI Evaluation Framework](04-ai/ai-evaluation.md) · [Роли AI](04-ai/agent-registry.md) · [Оркестрация](04-ai/agent-orchestration.md) · [Метрики](05-analytics/metrics-framework.md) · [Скоринг](05-analytics/scoring-models.md) · [Архитектура](06-architecture/system-architecture.md) · [Админка](07-admin/admin-requirements.md) · [Эксперимент](08-delivery/experiment-plan.md)

Прототипы и исторические CSV — материалы исследования, не утверждённые требования.

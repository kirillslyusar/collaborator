# Collaborator — контекст проекта

Версия 0.1 — снимок обсуждений на 09.12.2026. Не утверждённая техническая спецификация.

**Цель:** помочь независимым творческим и коммерческим проектам находить партнёров, придумывать взаимовыгодные коллаборации и реализовывать их. Первый интерфейс — Telegram Mini App. Три концептуальных слоя: Creative Network, AI Collaboration Engine, Collaboration Workspace.

**AGREED:** мэтч возникает при подтверждении интереса второй стороной; желание сотрудничать — явный положительный сигнал; отдельная простая админ-панель для модерации и наблюдения за AI-идеями. Рейтинг отложен.

**PROPOSED:** 15 UC, девять ролей AI, Orchestrator–Worker, семантический поиск, поведенческий скоринг, отдельные состояния предложения, приглашения и совместного проекта. Стек Next.js/TS/PostgreSQL. Не считать это разрешением на реализацию.

**HYPOTHESIS:** персональная идея с конкретным партнёром повышает вероятность взаимного интереса; ядро ЦА 1–3 тыс. проектов в РФ (не подтверждено). Начать с curated concierge и проверки спроса, затем каталог и сеть.

**OPEN:** правила модерации, статусы, рейтинг, видимость профиля, мультипартнёрство, уведомления, холодный старт, модель данных и API.

## Навигация
- [Продукт](01-product/product-vision.md), [БТ](01-product/business-requirements.md), [MVP](01-product/mvp-scope.md)
- [Исследование](02-research/market-research.md), [сегменты](02-research/audience-segments.md)
- [UC](03-ux/use-cases.md), [CJM](03-ux/customer-journey.md), [статусы](03-ux/collaboration-lifecycle.md)
- [AI Engine](04-ai/ai-strategy.md), [агенты](04-ai/agent-registry.md), [оркестрация](04-ai/agent-orchestration.md)
- [Аналитика](05-analytics/metrics-framework.md), [скоринг](05-analytics/scoring-models.md)
- [Архитектура](06-architecture/system-architecture.md), [админка](07-admin/admin-requirements.md)
- [План](08-delivery/development-plan.md), [эксперимент](08-delivery/experiment-plan.md)
- [Решения](09-decisions/decision-log.md), [вопросы](09-decisions/open-questions.md), [правила агентов](AGENTS.md)

Источники: обсуждения проекта, оригинальный прототип в 03-ux/assets, исторические CSV в 02-research/data. Данные не перепроверялись в интернете при подготовке архива.

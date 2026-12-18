# Системная архитектура

PROPOSED: модульный монолит на старте, отдельный worker при необходимости. Telegram Mini App и отдельная Admin UI → Backend API → Core Services (профили, предложения, приглашения, мэтчи, сообщения) / AI Engine (оркестратор, tools) / Analytics & Scoring → PostgreSQL + pgvector. Внешние интеграции: Telegram Bot, LLM API, PostHog, S3, Metabase. Scheduler запускает задачи, Notification Service доставляет. Ключевые записи транзакционные, события через надёжный механизм (outbox — предложение). AI не имеет прямого произвольного доступа к БД.

```mermaid
flowchart TD
 U[Mini App] --> B[Backend API]
 A[Admin UI] --> B
 B --> C[Core Services]
 B --> E[AI Orchestrator]
 B --> S[Analytics and Scoring]
 C --> D[(PostgreSQL)]
 S --> D
 E --> T[Authorized tools]
 T --> D
 E --> L[LLM API]
 D --> V[pgvector]
 S --> P[PostHog]
```
Физическое развёртывание, очереди, нагрузка, SLA и провайдеры OPEN.

Текущий Sprint 1 не требует развёртывания этой архитектуры. JSON-контракты и offline baseline предшествуют выбору production стека; автономный исследовательский runtime #6 отложен. [Development Plan](../08-delivery/development-plan.md).

## Сквозное требование AI Evaluation (D51, AGREED)
Проектировать AI-компоненты, детерминированную логику и их взаимодействие с проверяемыми контрактами и возможностью воспроизводимой оценки версий по [AI Evaluation Framework](../04-ai/ai-evaluation.md). Независимая оценка отделена от операционного QA и продукта; фиксация benchmark заранее, изоляция holdout, критические стоп-сигналы и версионирование результатов обязательны в дальнейшем развитии. Физическое размещение, хранилище, runner, CI, judge, release-процессы и провайдеры Eval OPEN; D51 не утверждает новый production-сервис или стек и не расширяет Sprint 1.

**D54/D55 (AGREED, граница целевого workflow):** В AI-02 учесть общий версионированный Review и разделение QA/owner/Evals по [Decision Log](../09-decisions/decision-log.md). Целевой интерфейс Google Sheets — согласованное операционное направление D55, не production runtime и не физическая миграция; [Research Runbook](../02-research/research-automation-runbook.md).

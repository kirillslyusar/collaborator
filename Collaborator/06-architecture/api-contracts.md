# Черновые API-контракты

PROPOSED, не утверждённые endpoints. JSON, серверная проверка Telegram initData, авторизация по объекту, Zod, idempotency для мутаций. Ошибки 400/401/403/404/409/429/5xx, trace_id. Примеры:

| Метод / путь | Вход → результат |
|---|---|
| POST /auth/telegram | initData → session |
| PUT /profile | поля анкеты → profile |
| GET /partners | фильтры/query → список |
| POST /ideas/generate | context, partner_id? → ideas/run_id |
| POST /collaborations | idea, поля → draft |
| POST /collaborations/:id/publish | id → moderation state |
| POST /invitations | collaboration_id, recipient_id → invitation |
| POST /invitations/:id/accept | idempotency_key → match_id/state |
| POST /invitations/:id/decline | reason? → state |
| POST /events | event envelope → accepted |
| POST /admin/moderation/:id/decision | decision, reason → state |

Сервер проверяет адресата, состояние и уникальность мэтча в транзакции. AI outputs не исполняются напрямую. Пагинация, схема ошибок, auth, чат, jobs и OpenAPI требуют проектирования.

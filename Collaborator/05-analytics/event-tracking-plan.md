# План событий

PROPOSED. Общие поля: event_id, timestamp UTC, user_id/project_id, session_id, partner_id/idea_id/collaboration_id при наличии, recommendation_id, source, rank, model_version, schema_version. Сервер — источник истины для приглашений, мэтча, запуска, завершения; клиент — видимость, скролл, активное время. Дедуп по event_id; не отправлять секреты и лишний текст диалогов. PostHog для анализа, PostgreSQL для критических событий и скоринга. Согласие, сроки хранения и удаление OPEN.

| Event | Источник |
|---|---|
| recommendation_impression | Клиент/сервер по контракту |
| partner_view | Клиент/сервер по контракту |
| collaboration_view | Клиент/сервер по контракту |
| external_link_click | Клиент/сервер по контракту |
| partner_saved | Клиент/сервер по контракту |
| idea_saved | Клиент/сервер по контракту |
| idea_generated | Сервер |
| idea_selected | Клиент/сервер по контракту |
| idea_discussed | Клиент/сервер по контракту |
| idea_edited | Клиент/сервер по контракту |
| recommendation_dismissed | Клиент/сервер по контракту |
| search_submitted | Клиент/сервер по контракту |
| filter_applied | Клиент/сервер по контракту |
| invitation_sent | Сервер |
| invitation_accepted | Сервер |
| invitation_declined | Сервер |
| match_created | Сервер |
| collaboration_started | Сервер |
| collaboration_completed | Сервер |
| onboarding_completed | Сервер |
| notification_opened | Клиент/сервер по контракту |
| active_view | Клиент/сервер по контракту |
| scroll_depth | Клиент/сервер по контракту |

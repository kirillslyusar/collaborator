# Оркестрация

PROPOSED: Orchestrator–Worker, обычный workflow на MVP. Триггер → Opportunity (если proactive) → Research/профили → Scoring → Matching → Ideation → Validation → при необходимости Human Gate → рекомендация → доставка/диалог → feedback. Для поиска без идеи часть шагов пропускается. Validation revise возвращает к Ideation с ограниченным числом итераций. При ошибке — fallback, no_action или ручная проверка. Оркестратор контролирует контекст, бюджет, таймаут, idempotency, версии, трассировку. Агенты не общаются бесконтрольно. Scheduler и Notification Service детерминированы. Конкретные лимиты не согласованы.


**Текущий Sprint 1:** только offline функции #2–5, без обязательного production оркестратора, scheduler или доставки. Операционный Research Orchestrator описан отдельно в [Runbook](../02-research/research-automation-runbook.md); автономный runtime #6 DEFERRED. Scoring в предложенной цепочке не означает утверждённый рейтинг или веса. Согласованные ограничения — [Decision Log](../09-decisions/decision-log.md).

**D51 (AGREED):** проверять взаимодействие компонентов и сквозные сценарии по [AI Evaluation Framework](ai-evaluation.md), включая контракты, неизвестное, ошибки, сохранение Human Gates и отсутствие неразрешённых действий. Не добавлять Eval в цепочку каждого рабочего запуска; runtime и scope прежние.

**AI-02 v0.1.0 (IMPLEMENTED / REVIEW):** [offline контракты и проверки](contracts/v0.1.0/README.md). D53–D58 согласованы; результат требует приёмки владельца, реализация runtime не входит в AI-02.

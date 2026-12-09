# Модель данных

PROPOSED logical model, не миграции. User, Project, Profile, Category; UserPreference, BehavioralProfile; Collaboration, Idea, Invitation, Match; CollaborationProject, Stage, Task; Conversation, Message, Notification; AgentRun, Recommendation, Generation, Validation; Event, Score, Feedback, Experiment; Moderator, ModerationDecision, AuditLog.

Project 1:N Collaboration; Collaboration 1:N Invitation; Invitation связывает инициатора и адресата, принятие создаёт Match идемпотентно; Match → CollaborationProject (правила cardinality OPEN). Recommendation связывает A/B/idea и версию модели. Event связывает actor и объект, Score хранит тип, значение, версию, время, confidence. ModerationDecision хранит объект, решение, автора, причину и время. User↔Project и мультипартнёрство OPEN. Для всех сущностей определить ID, timestamps, ownership, constraints, retention. Не создавать физическую схему до согласования.

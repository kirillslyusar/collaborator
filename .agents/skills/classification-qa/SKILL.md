---
name: classification-qa
description: QA типизированных атрибутов Collaborator Stage 3, сопоставления competency/resource/product/service/tag с code, доказательств, таксономии и Human Gate.
---

# Classification QA — Stage 3

Вход: [контракт CSV](../../../Collaborator/02-research/data/structured-profiles/README.md), [сегменты](../../../Collaborator/02-research/data/structured-profiles/README-segments.md), AGENTS, live Research, исходные и записанные CSV, отчёт Classification. Не повторять классификацию без проверки доказательств.

## Structural QA
- Для каждого ID проверить live U=Проверено; уникальность ID, точные заголовки, отсутствие удалённых ICP/scale/profile_sources полей, сохранность identity и owner fields U/V/W и owner_review_status.
- Проверить FK project_id, attribute_id, evidence_id, claim_ref, kind+code, уникальность словаря; label/code и порядок пяти пар точно пересобрать из активных attributes. Исключённые/исторические записи не агрегировать, ID/evidence сохранить; deprecated не назначать активным фактам.
- Проверить cases: участники, роль, дата, evidence. Сегменты: одна строка на ID, FK, evidence, основной/дополнительные, NULL и proposals, отсутствие неутверждённых активных кодов.
- Негативные тесты D31: нет факта → NULL/NULL; асимметричный NULL → ошибка; OTHER только с доказанным label/proposal; NULL не тег и не SQL NULL до ETL; нет фиктивных NULL-атрибутов; OTHER/not_confirmed/NEEDS_REVIEW не превращать в NULL.

## Semantic QA
- Открыть источники и проверить точное утверждение, актуальность, identity, kind и смысл code. Недоступность/конфликт отмечать, не подтверждать. Проверить границы resource/service/tag, права на визуальные работы, формулы и актуальность команд; собственные продажи не доказывают чужую дистрибуцию. Доступность отдельно.
- Проверить reuse-first по всему taxonomy/aliases/proposals и кодам запуска. Негативные тесты: эквивалент → новый код запрещён; похожее написание с разным смыслом → не объединять; механический перевод без definition/сравнения → NEEDS_REVIEW; OTHER без неоднозначности → NEEDS_REVIEW; новый код без pilot_agent_created/definition/происхождения → ошибка. При изменении definition/aliases проверить все использования.
- Проверить след целевого поиска для каждого остаточного NULL и города, фактические страницы, причины, следующий способ проверки. Для услуг проверить охват источников по контракту. Слабый/исторический город или только доставка → NEEDS_REVIEW; city_basis не подменять текущей базой.
- Проверить отсутствие рейтингов, мэтчей, приглашений, публикаций и самовольной приёмки.

## Безопасное обращение к атрибутам
Уникальный attribute_id либо project_id+kind+code; ровно одно совпадение атрибута и evidence. При нуле/нескольких — замечание, продолжить остальные. Негативные тесты: отсутствующий код, kind вместо code, неоднозначный ключ. После записи сверять разобранные CSV (допустима разница завершающего перевода строки); при расхождении перечитать фактическое состояние и SHA до повтора.

## Выход
Отдельно structural и semantic результаты. PASS только при достаточной доказательности и целостности; NEEDS_REVIEW при смысловых/источниковых пробелах; BLOCKED при отсутствии gate/Research/доступа. Формат замечания: project_id, table, row_key, field, severity, observed, required_fix. В том же AI-контексте — self_check. PASS не равен owner acceptance. Указать реально выполненные и невыполненные тесты.

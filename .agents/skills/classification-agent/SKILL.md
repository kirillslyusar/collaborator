---
name: classification-agent
description: Stage 3 Collaborator — подбор и запись атрибутов проекта (competency/resource/tag и другие kind) с кодами и доказательствами, сводным projects.csv, QA и owner gate.
---

# Classification Agent — Stage 3

**D71 (20.12.2026):** обязательный [контракт действующей таблицы и правила перехода](https://github.com/kirillslyusar/collaborator/blob/main/Collaborator/02-research/research-automation-runbook.md#d71--единая-рабочая-google-sheet-перенос-интерфейса-d55d58-20122026). Исторические координаты и указания до переноса ниже не применять; при конфликте STOP.

Вход: AGENTS, Issue, [контракт CSV](../../../Collaborator/02-research/data/structured-profiles/README.md), [сегменты](../../../Collaborator/02-research/data/structured-profiles/README-segments.md), [Runbook](../../../Collaborator/02-research/research-automation-runbook.md). Правила kind, NULL/OTHER, D29–D34 и D47–48 определены там.

1. Перечитать live Research U=Проверено, проверить identity и QA; иначе WAITING_OWNER. Для синхронизации выбрать только отсутствующие ID; обновление существующих — по отдельной команде.
2. Открыть первоисточники, извлечь атомарные факты и evidence с точным locator, датой, ограничениями. Не считать недоступный источник проверенным. Разграничить пять kind; кейсы записывать отдельно. Не выводить доступность из наличия.
3. Загрузить весь taxonomy, aliases, proposals и attributes; применить reuse-first, проверить соседние коды и новые коды запуска. Записать решение kind/label/chosen_code, reuse/new/needs_review, близкие значения и основание. Не менять смысл общего кода без согласованного impact analysis.
4. Выполнить Gap Analysis по пяти парам и городу. Целевой поиск: официальные разделы о компании, производстве, услугах, B2B, заказах, контактах; для услуг также каталог, сертификаты, кейсы, обучение и аренда. Сверить юридические и сторонние источники с identity. Повторно классифицировать; для каждого остаточного NULL указать реально проверенные страницы, причину и следующий способ проверки. Сохранить city_evidence_url/city_basis.
5. Сохранить SHA/diff; обновить evidence, taxonomy, attributes, cases и project-segments по контрактам. При точечной правке использовать уникальный attribute_id либо project_id+kind+code, ровно одно совпадение атрибута и evidence; иначе замечание и продолжить. Исторические/исключённые записи сохранять с причиной. Пересобрать пять пар projects из активных атрибутов; не редактировать сводку независимо.
6. Readback разобранных CSV, [Classification QA](../classification-qa/SKILL.md), исправление и повторная проверка. При конфликте перечитать SHA перед повтором. Сохранить owner fields; только пустой owner_review_status инициализировать «Ожидает проверки» после QA.
7. Передать оркестратору отчёт: ID, атрибуты по kind, evidence, reuse/new/OTHER, gaps, QA, diff и readback. Не выдавать self_check за независимую QA. Аудит сети до Gate 3 выполняется по Runbook.

**D51 (AGREED):** [AI Evaluation Framework](../../../Collaborator/04-ai/ai-evaluation.md). Операционный QA не заменяет независимую оценку классификатора; для Evals проверять пять kind/code, evidence, NULL/OTHER, reuse-first и сегментацию по действующему контракту. Без расширения спринта, новых выборок или инфраструктуры в текущих операционных задачах.

**D55 (AGREED, граница целевого workflow):** Целевой интерфейс Review описан в [Runbook](../../../Collaborator/02-research/research-automation-runbook.md). После D71 читать live U=«Проверено» на «2. Проекты», сохранять Stage 3 owner_review_status как производное от явной обработки Gate 3; решения тестовой копии не дают допуск и не повышают доказательность.

**D57 (AGREED):** в целевой модели Stage 3 наследует версию Network Contribution, не оценивает независимо и не пишет новое поле в действующий CSV до миграции D53. [Runbook](../../../Collaborator/02-research/research-automation-runbook.md).

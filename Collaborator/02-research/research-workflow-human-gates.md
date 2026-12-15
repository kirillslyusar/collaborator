# Collaborator — сквозной исследовательский workflow и Human Gates

**Актуально D29 — 2026-12-15.** Рабочие AI-роли создания Collaborator, не продуктовые AI-агенты A-01..A-09. [Ручной план](manual-restart-plan-v01.md) · [Research A:Y](research-registry-single-sheet-spec.md) · [Stage 3](structured-project-registry-stage3.md).

## Последовательность

```mermaid
flowchart TD
  A["Discovery Agent: источник, 20–30 проектов, Screening и дедуп"] --> B{"Gate 1: владелец выбирает COL-ID"}
  B -- "Да" --> C["Research Agent + Brand Profile Analysis + ICP Classification"]
  C --> D["Research QA: факты, ICP, источники, readback"]
  D --> E{"Gate 2: владелец ставит U=Проверено"}
  E -- "Да" --> F["Classification Agent: kind/code/evidence в GitHub"]
  F --> G["Classification QA"]
  G --> H{"Новый тег?"}
  H -- "Да" --> I["QA проверяет код и источник; добавить тег без ручного approval"]
  I --> J{"Есть новая смысловая компетенция/продукт/услуга?"}
  H -- "Нет" --> J
  J -- "Да" --> K["OTHER + taxonomy proposal, отдельное согласование смысла"]
  K --> L{"Gate 3: владелец принимает профиль"}
  J -- "Нет" --> L
```

**Stage 1 — Discovery Agent:** исследует публичный источник партиями, проверяет названия, официальные ссылки, вероятные дубли, качественный приоритет. В [Discovery CSV](data/creative_projects_working_registry_v01.csv) фиксируются source/identity/screening. Отчёт 1: количество проверенных, новых/дублей/неизвестных, список ID. **Gate 1:** только владелец выбирает конкретные ID для глубокого Research.

**Stage 2 — Research Agent:** использует Skills `brand-profile-analysis` и `icp-classification`, записывает проверенные факты в единственный Google Sheet «Проекты» **A:Y**. **F «Масштаб» не заполняется, старый G «Масштаб — источник» удалён**. В O/P — ICP, S/T — приоритет разметки, **U/V/W** — решение/комментарий/приглашение исключительно владельца, X/Y — источники/дата. **Research QA** проверяет полноту, связи, C1–C4, факт реального источника и readback, выдаёт PASS/NEEDS_REVIEW/BLOCKED. Отчёт 2. **Gate 2:** владелец ставит **U=«Проверено»**; переход не автоматический без поручения.

**Stage 3 — Classification Agent:** при текущем U=«Проверено» формирует **атрибуты проекта**: `kind=competency/resource/tag` и другие подтверждённые типы, каждый с `code` и источником. GitHub `attributes.csv` — атомарные факты, `evidence.csv` — источники, `projects.csv` — удобная сводка competency/resource/product/service/tag плюс соответствующие *_code. **Новое значение `tag` не требует твоего согласования**, но требует доказательства и Classification QA; новые нетривиальные компетенции/услуги/продукты с кодом `OTHER` могут потребовать семантического решения владельца. Нет рейтинга, оценки масштаба, мэтчинга или автоматических приглашений. Отчёт 3.

**Gate 3:** Product Owner рассматривает QA и `projects.csv.owner_review_status`, выставляет **«Принято»** или **«На доработку»**; агент может впервые выставить только **«Ожидает проверки»**. Решение не публикует профиль и не даёт согласия бренда.

## Операционные агенты

| Этап | Исполнитель | QA | Human Gate |
|---|---|---|---|
| 1 | Discovery Agent | Screening/dedup self-check | Выбор ID |
| 2 | Research Agent + профильные Skills | Research QA | Google Sheets **U=Проверено** |
| 3 | Classification Agent | Classification QA | Приёмка `owner_review_status` |
| Все | Research Orchestrator (Skill) | Контроль состояния и отчётов | Не заменяет решения владельца |

Фактический автономный runtime пока не развёрнут. Изменения Google Sheets сами не запускают Classification Agent; после каждого этапа — короткий отчёт и остановка на gate.

[Automation Runbook](research-automation-runbook.md) · [Issue #6](https://github.com/kirillslyusar/collaborator/issues/6).

## D36–D40 — контур Network Intelligence
[Методология](network-intelligence.md): Stage 3 → анализ сети, снимок и Discovery Brief → Stage 1. ICP Fit — допуск, Network Contribution — приоритет, Research Readiness — трудозатраты. Обновление dashboard после Stage 3 QA/readback до итогового отчёта. Все три Human Gates сохраняются; аналитика не заменяет решения владельца.

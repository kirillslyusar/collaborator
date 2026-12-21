# Реестр агентов

PROPOSED. Роли не обязательно отдельные процессы или автономные агенты.

| ID | Роль | Приоритет |
|---|---|---|
| A-01 | [Research & Enrichment](agents/research-agent.md) | P0 |
| A-02 | [Behavioral Intelligence](agents/behavioral-agent.md) | P1 |
| A-03 | [Matching](agents/matching-agent.md) | P0 |
| A-04 | [Collaboration Ideation](agents/ideation-agent.md) | P0 |
| A-05 | [Validation & Critic](agents/validation-agent.md) | P0 |
| A-06 | [Opportunity Discovery](agents/opportunity-agent.md) | P0 базовый |
| A-07 | [Personal Collaboration Assistant](agents/assistant-agent.md) | P1 базовый MVP |
| A-08 | [Collaboration Execution](agents/execution-agent.md) | P2 |
| A-09 | [Product Intelligence](agents/product-intelligence-agent.md) | P1 |

**D51 (AGREED):** на каждую роль при её проектировании распространяется [AI Evaluation Framework](ai-evaluation.md); профильная спецификация оценки определяет метрики, benchmark и критические ошибки. Статусы ролей остаются PROPOSED; рабочие Research/Classification/QA/Network Intelligence Skills не становятся runtime-ролями из-за Evals. Объём Sprint 1 не меняется.

**D78 (AGREED, DEFERRED):** в [roadmap](../08-delivery/development-plan.md) запланирована реализация Economics Agent для экономики самого Collaborator. Это будущая функциональная роль (ID, отдельный процесс или модуль A-09, контракт и приоритет OPEN до проектирования); не включать в Sprint 1. Не относится к оценке экономики конкретных коллабораций.

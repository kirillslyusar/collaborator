# D74 — Hybrid dev adapter v0.1 / MB-06

21.12.2026 · Issue #3 · AGREED: технический способ D73, команда владельца «реализуем адаптер». Реализация REVIEW; dev/self_check, не независимые Evals, не финальная приёмка. [Согласованное решение](../../hybrid-dev-proposal.md).

## Исполнение

- `hybrid_dev.py`, `hybrid-dev.schema.json`, `hybrid-dev-result.schema.json`: отдельный запрос и результат. Базовый AI-02 real Exploration request валидируется неизменным Snapshot/контрактом до overlay. Проверяются SHA base/source, область реальных/аналоговых сценариев, коды, ссылки/типы, дубли, согласованность целей requester. Внутренние scenario refs отделяются от real fact_refs и evidence_refs; output имеет purpose=dev, status=experimental_only, не AI-02 exchange. Источник заморожен из Google Sheet; проверка ссылок и SHA не удостоверяет подлинность данных/согласие брендов. Нельзя использовать как production/real Ideation/Validation input.
- Два небольших изменения базового runtime: `data_adapter.py` вынес проверку ресурсной доступности в метод Snapshot; `relation_resolver.py` вызывает его. Обычный путь с теми же правилами, в dev subclass можно проверять отдельно маркированное synthetic observation. Реальные атрибуты/claims/evidence и origin не редактируются. Формула, конфигурация, правила, AI-02 v0.2.0 без изменений. Конфликт real/synthetic или конфликт синтетических observations возвращает unknown (факт не подменён). Реальные запрещённые действия отсутствуют.
- Источник — ранее допущенная доказательная проекция Pure Sense [real request](../mb06-pure-sense-2026-12-20/request.json), с ней проверены все первоначальные участники, расчёт ограничен тремя согласованными кандидатами. Декларации S001–03 из живой Sheet, повторяющиеся настройки A проверены и дедуплицированы, неизвестные ограничения (сроки) остаются неизвестными. Что-if observations явно перенесены из S004–06 analog rows, включая ресурсную доступность в S005. Не создавались новые реальные claims или outcome.

## Два запуска с одним real base и одним frozen source

| Пара | intent_only | what_if rank | Score | Compatibility | F A/B | I A/B | S A/B | C A/B | Scenario coverage |
|---|---|---:|---:|---:|---|---|---|---|---:|
| Pure Sense × Смена | needs_input | 1 | 82.7553 | 93.2980 | 100/100 | 83.6066/96.5116 | 50/50 | 87.5/87.5 | .774 |
| Pure Sense × Viamore | needs_input | 2 | 77.7046 | 87.6038 | 84/84 | 95.9016/97.0588 | 50/50 | 87.5/87.5 | .774 |
| Pure Sense × Незримая опора | needs_input | excluded | — | — | — | — | — | — | — |

Intent-only: гипотетический hard direct_competitors, нет настоящего подтверждения/опровержения конкуренции, поэтому все три пары stopped before Fit, not numeric zero. What-if: условия REL-006/021 и REL-010/024 met, доступность пространства assumption confirmed, прямое конкурентное отношение у COL-0006 assumption true, у остальных false; контекст задан. Синтетические параметры те же, что в D72; вычисленные значения совпали с synthetic analogue D72, но теперь атрибуты и реальная доказательная часть взяты из допущенных COL claims. Это НЕ дополнительное доказательство качества ранжирования. `scenario_coverage` включает гипотетические входы; не использовать как factual coverage. Для всех реальных проектов готовность к сотрудничеству неизвестна.

## Проверки

70/70 matching test methods (60 регрессионных + 10 новых, один из них 15 negative subcases), 77/77 AI-02 tests, итого 147. Проверены old hybrid rejection BEHAVIOR_OR_INTENT_ORIGIN, отказ при недопустимом gate, production/real overlay, неверных SHA, ID, источниках, кодах, дублирующих и конфликтующих данных, отсутствие подтверждения ресурса; schema/result scope/refs, детерминизм и неизменность входов. Оба прогона повторены byte-identical. Локальные основные runtime/config/schema/base request до изменений сверены с GitHub blob SHA; из них изменены только 2 указанных runtime файла. Контракт/веса/исходный real base совпадают. Без LLM.

[Sheet Matching Evaluation](https://docs.google.com/spreadsheets/d/1P3NmxOJvVDICTOMneTxogFLL-m8Sfvpjh3NW33PiwNk/edit#gid=1454868509): EVAL-011–016 (B17:AE22) отдельные запуски, старые строки и owner fields неизменны. K7:K9 Scenarios evaluated обозначает выполнение dev, не реальные подтверждённые метчи. В новых строках readiness unknown, scenario coverage пояснено, исключение только what-if. Readback всех новых ячеек и статусов, validation/format metadata PASS; нативная визуальная проверка не проводилась. Основной Research не изменён.

Reproduce from baseline:
```sh
python hybrid_dev.py reports/mb06-pure-sense-2026-12-20/request.json reports/d74-hybrid-dev-v0.1/intent_only-overlay.json new-intent-only.json
python hybrid_dev.py reports/mb06-pure-sense-2026-12-20/request.json reports/d74-hybrid-dev-v0.1/what_if-overlay.json new-what-if.json
python -m unittest -q
```
[Intent-only input](intent_only-overlay.json) · [result](intent_only-result.json) · [What-if input](what_if-overlay.json) · [result](what_if-result.json).

## Gate

Технический блокер снят только для отдельного экспериментального пути. AI-02 real request по-прежнему не принимает synthetic intent; это правильная защита. Q21 в части полного Hybrid/Synthetic Dataset/production OPEN; Q03/Q17 OPEN. На owner review: принять или корректировать AI-03 по согласованным dev-результатам; реальные предпочтения, доступность, качество ранжирования не подтверждены. Issue #3 не закрывать автоматически. AI-04 только после приёмки.

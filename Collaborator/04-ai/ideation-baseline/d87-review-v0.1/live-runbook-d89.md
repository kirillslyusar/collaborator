# D89 — локальный повторный эксперимент новой версии (ID-06.2)

**AGREED 02.01.2027; LIVE STOPPED, no retry.** [Фактический результат D89](live-result-d89-2027-01-02.md): одна попытка, OUTPUT_SCHEMA, 0 идей. Команды ниже — историческая инструкция выполненного эксперимента; НЕ запускать повторно. [D88 STOPPED](live-result-2027-01-02.md) не переигрывается. Новая версия, новый scope вызовов, новый lease; не запускать старый live_review.py и не удалять D88/D89 ledger. [Issue #4](https://github.com/kirillslyusar/collaborator/issues/4) / [#8](https://github.com/kirillslyusar/collaborator/issues/8).

## Зафиксированный протокол
- Те же три pinned hybrid-dev пакета, в порядке Pure Sense × Смена, Dixon Cosmetics, Unicorns Out. Только source-backed атрибуты + явно synthetic цели/форматы. Не AI-02 exchange, не реальные мэтчи, не независимый Evals.
- Qwen4 qwen4-35b-a3b (alias-unpinned), без смены модели и без override reasoning. Одна сильная идея на пару или 0 с объяснением. Отдельная Validation той же моделью по каждой полученной идее. ≤3 Ideation + ≤3 Validation = ≤6 попыток, без повторов.
- Prompts v0.2, компактные ответы, не опускать существенные неизвестные. 6000 output tokens (включая reasoning у провайдера); 40000 wire bytes, 6000 concept bytes, 24000 output body bytes; прежние проверки структуры, ссылок и provenance через D88 helpers. Ранжирование не меняется.
- Диагностика: provider_status и incomplete_reason только из allowlist (иначе unknown), reasoning_tokens если валидное число из usage, error_category и стабильный error code, usage, latency, hashes. Не сохранять сырые ответы, ошибки провайдера, reasoning content или секреты; структурированные проверенные business outputs сохраняются. HTTP/transport failure может не предоставить status/usage.
- Stop на critical, invalid schema/evidence, не-ok статус модели, не-completed provider response, ошибку, неизвестный usage, превышение токенов/резерва/бюджета. При 0 идеях с объяснением — следующий партнёр. PASS Validation только dev, не подтверждённое согласие.
- Оценка по D80/D88: тариф 0.10/0.30 ₽/1000 (unchanged, проверить RUB в аккаунте), estimate wire bytes +1024, worst 5.9024 ₽/вызов, 35.4144 ₽ для D89 + 1.6962 ₽ D88 = 37.1106 ₽, целевой общий бюджет 50 ₽. Не hard billing cap; фактический биллинг пока неизвестен. [Frozen preflight](preflight-d89.json).

## Локально (PowerShell)
Запускать из корня существующего клона в подготовленном .venv. Не передавать ключи в чат. Проверить тариф и принять риск до live.

```powershell
git pull --ff-only
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d87-review-v0.1/live_review_v02.py --preflight
Test-Path Env:YANDEX_API_KEY
Test-Path Env:YANDEX_FOLDER_ID
```

Только при PREFLIGHT_OK, обе True и подтверждённом RUB тарифе:

```powershell
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d87-review-v0.1/live_review_v02.py --live --confirm-rub-tariff --accept-estimate-risk --output "$HOME/collaborator-d89-review.json"
```

Однократно. Lease в `$HOME/.collaborator/d89-ideation-review-v01`. Не менять путь lease и не сбрасывать его. При STOPPED отправить существующий JSON, не повторять. При завершении также передать JSON целиком на анализ; actual billing отдельно при наличии в аккаунте. Никаких иных моделей/вызовов.

## Проверки
- Offline D89 22 + D88 28 = 50/50; AI-04 v0.1.0 52/52; AI-02 v0.2.0 77/77. Все transport mocks; 0 внешних LLM вызовов.
- Проверены: 6 attempts, 0 идей, отдельная Validation, блок повторного запуска, prior cost, frozen hashes, schema/material unknown, critical, malformed/oversize/refusal/incomplete, безопасная диагностика и unknown usage, превышение лимита, flags.
- Live предпринят, STOPPED после первой попытки; продуктовая оценка не выполнена. Следующее: readback результата, сопоставить идеи и вердикты; записать только проверенные предложения/обоснования в существующую Matching Evaluation, сохранить ранги. MS-04 Human Gate, AI-04/05 и #8 остаются OPEN. Полноценный Evals отдельно.

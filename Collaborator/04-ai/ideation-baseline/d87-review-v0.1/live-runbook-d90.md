# D90 — компактный семантический DTO, one-pair dev protocol

**AGREED 02.01.2027; LIVE STOPPED, no retry.** [Фактический результат D90](live-result-d90-2027-01-02.md): один Ideation, RESOURCE_SCOPE, 0 принятых идей. Команды ниже исторические — НЕ запускать повторно. [D89 STOPPED](live-result-d89-2027-01-02.md), [D88 STOPPED](live-result-2027-01-02.md), не перезапускать. [Issue #4](https://github.com/kirillslyusar/collaborator/issues/4) / [#8](https://github.com/kirillslyusar/collaborator/issues/8).

## Scope и контроль
- Только Pure Sense × Смена, COL-0472, pinned packet из D88; те же 20 допущенных исследовательских атрибутов и 12 synthetic declarations. Остальные пары запрещены в D90; следующий эксперимент после owner review.
- Тот же Qwen4 qwen4-35b-a3b alias-unpinned; максимум 1 Ideation (0/1 idea) и 1 отдельная Validation, ≤2 calls, no retry. 6000 output tokens / 40000 wire bytes, 6000 concept bytes, 24000 output body bytes. No reasoning override; provider strict Structured Outputs не включён: generic [Responses API](https://aistudio.yandex.ru/en/docs/ai-studio/api/Responses/createResponse) поддерживает формат, но для выбранного alias не подтверждено. JSON schema проверяется локально.
- [Compact semantic DTO](compact-dto-v0.1.json), [mapping](compact_dto.py), [prompts Ideation](ideation-dev-v0.3.md), [Validation](validation-dev-v0.3.md). LLM отвечает только за содержательную гипотезу / вердикт, вклады и выгоды A/B, предпосылки, шаги, риски, ссылки на допущенные атрибуты и synthetic goal/format, материальные ресурсы. Python заполняет фиксированные participant/concept ID, code, статус по явно указанному model status, evidence_id из pinned attributes, availability из входа, не выдумывает semantic fields. Не AI-02 exchange; сохранены прежние структурные/ссылочные/availability guards, no fabricated consent. Synthetic не real intent. Отдельный Validation не независимый Evals.
- Safe diagnostics: schema path из известных schema property names/array indices, allowlisted keyword, отсутствующие разрешённые поля. Нет raw output, произвольных ключей, инстанс-значений, reasoning content или секретов. Структурированные, прошедшие проверки business outputs сохраняются. Untrusted input/response не исполняются.
- Stop при любой ошибке, critical, не-ok model, incomplete, unknown usage, выходе за бюджет. 0 supported ideas с reason = корректный результат без Validation, но не продуктовый успех. Reject/Revise не accepted idea, dev pass не реальная готовность. При critical output с валидным контрактом сохраняется для review, но run STOPPED.
- [Frozen preflight](preflight-d90.json): 3.9913 ₽ prior D88/D89 estimate; new local worst 11.8048 ₽; combined 15.7961 ₽ target 50 ₽. Тариф прежний 0.10/0.30 ₽/1000, account RUB подтвердить; не provider hard cap; actual billing null. No retries, new ledger `$HOME/.collaborator/d90-ideation-review-v01`.

## Локальный запуск
Из корня Windows clone в созданном .venv:

```powershell
git pull --ff-only
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d87-review-v0.1/live_review_v03.py --preflight
Test-Path Env:YANDEX_API_KEY
Test-Path Env:YANDEX_FOLDER_ID
```

Только при PREFLIGHT_OK, двух True и подтверждённом RUB тарифе/риске:

```powershell
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d87-review-v0.1/live_review_v03.py --live --confirm-rub-tariff --accept-estimate-risk --output "$HOME/collaborator-d90-review.json"
```

Однократно; не удалять/переносить lease. При STOPPED или COMPLETED предоставить существующий JSON целиком для readback; actual billing separately if available. Не передавать API key. D88/D89 reports immutable.

## Offline результаты и Human Gate
- D90 26 + D89 22 + D88 28 = 76/76; AI-04 baseline 52/52; AI-02 77/77; всего 205/205 offline. Zero external calls. Проверения: exact scope/schema/prompt, one-pair and ≤2 calls, fields/enum/type redaction, missing semantic meaning, explicit no-idea, evidence and resource links, synthetic scope, bilateral basis, critical/material unknown, usage, incomplete, cap, immutable lease, flags.
- Live предпринят, STOPPED на RESOURCE_SCOPE после первой попытки. Фактическая семантическая корректность и продуктовый эффект неизвестны. После readback: только прошедшую структурную проверку идею и отдельный вердикт показать владельцу; сохранить ранги, не менять реальные профили/AI-02, никаких real matches. MS-04 Human Gate, MS-05 не начат, AI-04/05 scope unchanged, Issue #4/#8 OPEN. Не продолжать на остальные пары без решения владельца.

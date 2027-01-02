# D88 — локальный Qwen4 product review (ID-06.1/06.2)

02.01.2027 · AGREED D88 · implementation/preflight COMPLETED, live STOPPED / REVIEW. Issue #4 и #8 OPEN. Существующий AI-02, baseline, реальные профили, прежний ledger D83 неизменны. Изолированный dev adapter, не AI-02 exchange. Никаких реальных предложений или side effects кроме согласованного LLM-вызова и локального отчёта.

**STOPPED: первый live-вызов завершился PROVIDER_OR_OUTPUT_ERROR (1/9, 1,6962 ₽ по usage). [Отчёт](live-result-2027-01-02.md). Команды ниже исторические: не повторять D88, не удалять ledger. Новый прогон только после отдельного решения и offline исправлений.**

## Запуск (PowerShell, корень клона)
```powershell
cd "C:\Users\slyusar.k.y\Documents\GitHub\collaborator"
git pull --ff-only
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d87-review-v0.1/live_review.py --preflight
```
Ожидается PREFLIGHT_OK; 0 внешних вызовов, валидные hashes пакетов, схем, prompts. Python 3.13 + зависимости AI-02 уже установлены; при необходимости `pip install -r Collaborator/04-ai/contracts/v0.2.0/requirements.txt` из venv. Не продолжать при блокировке. Проверить `Test-Path Env:YANDEX_API_KEY` и `Test-Path Env:YANDEX_FOLDER_ID` (не показывать значения). Если нет — установить безопасно в локальной сессии. Не вводить ключи в чат/репозиторий.

Убедиться, что аккаунт тарифицируется RUB по текущим опубликованным uncached rates Qwen4 0,10/0,30 ₽ за 1000 входящих/исходящих токенов (https://aistudio.yandex.ru/ru/docs/ai-studio/pricing, проверено 02.01.2027) и принять оценочный, не provider hard cap, контроль. Затем **однократно**:
```powershell
.\.venv\Scripts\python.exe Collaborator/04-ai/ideation-baseline/d87-review-v0.1/live_review.py --live --confirm-rub-tariff --accept-estimate-risk --output "$HOME/collaborator-d88-review.json"
```
Начало: Смена → Dixon → Unicorns (до 2 идей на пару, 0 допустимо). Каждая идея проверяется отдельным запросом. При critical/contract/provider/usage/budget error прекращается весь прогон; не повторять. Не удалять `$HOME/.collaborator/d88-ideation-review-v01`, не использовать другое устройство/аккаунт для обхода. Новый эксперимент не возобновляет D83. Если процесс оборвался, проверить отчёт и ledger, не запускать заново. Отчёт может частично заполниться. Передать AI-партнёру файл `$HOME/collaborator-d88-review.json` и расходы из аккаунта, когда доступны; проверить содержание, не отправлять API key/folder ID. Не публиковать предложения автоматически.

## Техническая реализация
- [live_review.py](live_review.py): pinned hashes пакетов, prompt hashes, reuse структурных AI-02 body schemas (без envelope/lineage), отдельная dev label, source-backed scopes, два доказательных вклада, stable synthetic declaration refs. Windows CRLF допускается только при совпадении оригинального Git blob после LF normalization. Неизвестные материалы не pass; критические выводы reject; ссылки на неизвестные атрибуты, чужие participants, выдуманная availability, лишние поля, дубли и >2 concepts отклоняются. Код не гарантирует истинность natural-language statements; Qwen Validation и human review необходимы.
- [ideation prompt](ideation-dev-v0.1.md), [validation prompt](validation-dev-v0.1.md); не использовать selected format как единственную идею. Раздельные calls, no tool use; только публичные сохранённые данные пары, без excluded audit и unverified description. Документированные attributes не получают AI-02 verified.
- Переиспользуется прежний fixed HTTPS worker `yandex_smoke.transport` (1 POST, deadline 60 s, no retries, no redirects), response parser, `store=false`. Локальная reservation папка атомарно перед первым вызовом, append-only reserved/result на каждую попытку до/после network, durable output; no resume. Ошибки без raw provider content, credentials, traceback. Unknown usage останавливает, известная стоимость сохраняется даже при invalid output; usage_estimate_complete=false при неизвестном. Alias-unpinned, usage/cost/prompt hash/input hash/latency сохранены. Actual billing null.
- [Preflight](preflight-d88.json): сумма pair estimates 39,4653 ₽ (при до 9 вызовах, worst validation concept size); консервативный локальный cap 40k wire bytes + 1024 estimate, max_output=4000, total local worst estimate **47,7216 ₽** vs 50 ₽ target. Никакого подтвержденного provider billed input cap. При неожиданно высоком usage остановка после вызова не предотвращает уже совершённое списание; действительное списание не проверено. Не гарантия лимита 50 ₽. Не запускать при другом тарифе.
- Статус pass/revise/reject относится к гипотезе, не к готовности или реальному мэтчу. Даже pass не подтверждает реальное согласие. Ранги D87 не изменяются. После отчёта owner review заносит идеи/основания/выгоды/вердикты в существующие строки по project_id.

## Offline checks
- 28/28 новых unit tests: replay 9 попыток; 0 идей → 3 генерации; critical stop, unknown usage, usage over estimate, failed output cost retained; provider error, duplicate lease, flags required; origin separation, valid refs, wrong/duplicate IDs, scope, material unknown, availability, size, >2 ideas, hash tamper/Windows CRLF, prompt lock.
- 77/77 AI-02 + 52/52 existing AI-04 tests (mock/simulated transport). Python 3 / jsonschema 4.26.0. 0 live requests / 0 ₽. No provider/API credentials/account checks performed here; actual new semantic quality NOT EVALUATED. Native independent Evals not established.
- New protocol [live-protocol.json](live-protocol.json), D88 Decision Log. MS-04 remains REVIEW; AI-03 MS-05 not started. Do not close Issue before owner acceptance.

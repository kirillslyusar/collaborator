# ID-04.1 — D80: first local paid smoke (REVIEW / NOT RUN)

21.12.2026 · Issue #4. Based on D79/D80; 100 RUB working target, acceptable total ceiling 300 RUB, 22 attempts maximum with no retry. First attempt only, Qwen4 35B A3B, ID2-07 fixed Validation. All frozen cases and AI-02 v0.2.0 unchanged. No production data. Output and account usage reviewed before further calls.

## Local instructions (Windows PowerShell)

From a local clone of the Collaborator repo:

```powershell
git pull --ff-only
cd Collaborator/04-ai/ideation-baseline/v0.1.0
python -m pip install -r ../../contracts/v0.2.0/requirements.txt
python -m unittest -q test_runner test_yandex_adapter test_yandex_smoke
```

Ensure the local process already has `YANDEX_API_KEY` and `YANDEX_FOLDER_ID` environment variables (do not put credentials in the command history/chat/Git). Check that the account actually bills in RUB using the D79 consumption tariff (Qwen uncached input/output 0.10/0.30 RUB per 1000 tokens, incl. VAT), sufficient balance and permissions. Only if verified:

```powershell
python yandex_smoke.py --confirm-rub-tariff --output "$HOME/collaborator-id04-smoke.json"
```

If the script reports error, timeout or needs_input, do not rerun. The reservation file `~/.collaborator/id04-d80-first-attempt.json` persists before the HTTP attempt; output file also exclusively created before network. Do not delete the reservation or use another account/device to repeat. Reconcile usage with the owner first. Return only the JSON report (inspect it for sensitive data before sharing) and actual charge from account if available, never credentials or folder ID. CLI does not print secrets. Compare result to ID2-07's frozen expected verdict and rubric only after generation.

## Technical behavior and limitations

- HTTPS direct, fixed endpoint, one POST, no redirects/retries, 60 s subprocess deadline, bounded response; no automatic continuation. Provider may still charge after client timeout. Account connectivity has not been verified.
- Guard uses UTF-8 byte count + 1024 as conservative **heuristic** input estimate and 4000 output tokens, under target 100 RUB; Qwen full context illustrative reserve 106.0576 RUB below 300. Estimate for fixed payload with placeholder folder: 9841 input tokens heuristic; 2.1841 RUB including maximum output. Not an exact tokenizer count or provider guarantee. Published rates and context are assumptions subject to account verification; reported uncached-rate usage cost is conservative estimate, not billing reconciliation, no extra tools. Actual unknown usage is null, never zero. 300 RUB total is not a provider enforced hard cap. DeepSeek leg not enabled; its documented temporary context cap and alias/version must be rechecked.
- Model alias used, immutable provider version not verified; marked alias-unpinned. Scoped synthetic pair + concept only, no expected answer passed to provider. Reuses unchanged AI-02 contract and reference checks. Does not evaluate semantic quality automatically.
- Offline tests: 36/36 AI-04 tests (19 runner + 10 D79 + 7 smoke), 77/77 AI-02 contract tests, simulated HTTP only; 0 actual requests, 0 RUB. No actual provider availability, authentication, timeout billing, token usage or quality confirmed. New files `yandex_smoke.py` and `test_yandex_smoke.py`. Historical D79 `run_model_comparison.py` still produces its blocked baseline report; it is not the live entry point.

Next gate: review smoke result/actual account spend, then complete shared comparison runner and remaining ≤21 attempts with cumulative ledger and stop controls. No scope expansion or Issue closure.

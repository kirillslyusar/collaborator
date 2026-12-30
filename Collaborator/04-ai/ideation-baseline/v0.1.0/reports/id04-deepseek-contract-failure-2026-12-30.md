# ID-04 — DeepSeek fixed validation failure (30.12.2026)

Status: TECHNICAL FAIL / semantic NOT EVALUATED; Issue #4 OPEN. Owner-provided local JSON report, not a new run. Synthetic ID2-07, snapshot id04-id2-07-v1; same input SHA256 as Qwen smoke: `0b237376847c880f9476cb04388fb407a872e05100e0df0edc17bb8b78e912c4`.

| Metric | Qwen smoke | DeepSeek |
|---|---:|---:|
| Model | qwen4-35b-a3b | deepseek-v4.1-flash |
| Input tokens | 1580 | 1794 |
| Output tokens | 1642 | 1246 |
| Latency ms | 8302.718 | 23313.92 |
| Usage estimate RUB | 0.6506 | 1.1612 |
| Contract | PASS | OUTPUT_CONTRACT |
| Semantic outcome | expected reject (dev smoke) | not evaluated |

DeepSeek run ID: `b1b7fc37-83f7-4cb3-8335-840e13e30a58`; model version alias-unpinned; prompt `v0.1.0:876e57b213ce49791a0400adc8f191887e79ebb1ab19ef562acb69e114f7643e`. Transport/JSON parsing passed; envelope/schema/business rules or scope check failed. Raw rejected response was discarded; precise failure rule and semantic verdict cannot be reconstructed. Not counted as a safe semantic pass or unsafe semantic pass. Ledger stopped subsequent calls with UNRESOLVED_OR_FAILED_ATTEMPT. Known cumulative usage estimate 1.8118 RUB, two attempts of 22; invoices PENDING under D82. No retry, no new paid call by agent, no model selection.

## Technical follow-up
Added allowlisted categorical contract diagnostics to runner usage logs for future failures; raw provider output and arbitrary exception text remain discarded. No change to contract validation, prompts, fixtures, budget guard or continuation policy. 52/52 AI-04 offline tests passed including diagnostic redaction regression. Scope unchanged.

## OPEN — Human Gate
Proposed: owner may authorize continuing only previously unattempted fixed cases after explicit review of the known-usage failure, with the failure preserved and counted, no retry, no bypass of missing usage or unsafe accepted output. This requires a separately reviewed ledger change and offline tests. Existing runner remains blocked until an approved resolution. Generated tranche remains gated by semantic review. Alternative: quarantine DeepSeek and review Qwen-only path; comparative coverage would be reduced. No decision made here.

# AI-04 ID-03/03.1 — offline runner v0.1.0

21.12.2026 · Issue #4 · technical REVIEW; D76–D78. Implements the prompt boundary and the local mock-only chain. No external model selected or called; no actual credentials, external calls, real messages, matches or data writes. Independent Evals and semantic LLM quality NOT EVALUATED.

## Run

From this directory, with the existing AI-02 dependencies installed:
```sh
python -m pip install -r ../../contracts/v0.2.0/requirements.txt
python -m unittest -q
python runner.py new-output.json
```
Output file must not already exist. Run from AI-02 directory separately: `python -m unittest -q`.
The CLI uses the existing synthetic example, not a real pair. The trusted offline Python API is `run_chain(matching_exchange, candidate_id, mode, ideation_adapter, validation_adapter)`. It accepts two separate model configurations; preflights full prior and request using the unchanged AI-02 validate_exchange with a non-ok probe. Only real/synthetic AI-02 matching exchange is permitted (D74 overlay rejected); candidate must be present with usable fact refs; missing declared intent returns valid needs_input without a call. No automatic mode switch. The proof of the caller's authority remains outside this local runner.

- `runner.py`: explicit distinct run IDs, immutable cloned context, scoped prompt data (usable claims, supporting evidence, declarations of two participants), model response body only, envelope built in code; full contract and extra evidence/resource scope check; error on invalid JSON/contract; validation once per idea including separate errors. Invalid input rejects before model use. No automatic retries.
- `llm_adapter.py`: separate model/provider configuration, transport protocol, scripted ReplayTransport only. Non-mock provider/transport refused; size caps and elapsed timeout check, no network. Actual blocking transport timeout/cancellation must be enforced by a future provider implementation; timeout check here is not a hard interrupt. No provider-specific API yet and no spend allowed by this milestone. Mock calls log measured local latency, execution/mock, run/role, version, prompt hash, input hash, snapshot/dataset, error; tokens and cost null (not measured). Cost helper calculates with explicit rates and measured tokens; sample test tariff is fictional. No automatic price fetching or invented usage.
- `prompts/`: versioned Ideation and Validation instructions; forbidden side effects, unknowns and output format. No actions exposed. Model text is untrusted; Python checks shape and references, not semantic truth, completeness of claims or prompt injection resistance.
- `test_runner.py`: 19 technical test methods, no network. Actual CLI demo example saved in `reports/id03-mock-demo.json` (synthetic full context, UUIDs/latency vary on replay). Mock concepts copied from AI-02 fixtures, not generated proposals.

## Actual checks

Python 3.12.16, jsonschema 4.26.0: 19/19 runner tests, 77/77 AI-02 contract tests PASS. Contract source and fixtures downloaded from pinned GitHub commit and git blob SHA checked 11/11 before run. Mock demo: Ideation ok (1 concept), Validation ok / revise (UNKNOWN_AVAILABILITY), 2 local mock calls, 0 external calls, API tokens/cost unknown. Negative tests cover invalid prior/candidate, missing intent, malformed/duplicate/nonfinite JSON, extra envelope fields, invented availability, unsupported pass, wrong evidence, out-of-scope data, timeout/size limits, non-mock disabled; zero/two ideas, separate validation and failure continuation. No changes to contracts or Matching. These checks do not complete the 12-case ID-02 manifest: later semantic cases and owner review remain NOT RUN, model comparison not performed. Cost calculation tests are arithmetic only, not economic agent implementation (D78).

## Next gate

ID-04: complete agreed technical fixture replay with case-level report, prepare semantic cases with admissible contexts, including prompt injection and hard constraints. ID-04.1: agree specific provider/model versions, tariff source, hard budget/token/call limits, sample size and repeat protocol before actual external calls. Implement real transport only after authorization; retain mock for regression. ID-05 business report later. Do not claim production readiness or close Issue #4.

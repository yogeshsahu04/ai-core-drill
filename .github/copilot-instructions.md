# Repository AI Coding Instructions

Apply these rules to every generated change, refactor, and code review in this repo.

## 1. Data Schemas (Pydantic v2 Only)
- Define all request, response, queue payload, and config models with **Pydantic v2** (`BaseModel`, `ConfigDict`, `Field`).
- Reject undocumented fields (`ConfigDict(extra="forbid")`) on untrusted external inputs.
- Never use deprecated Pydantic v1 APIs (`.dict()`, `.parse_obj()`, `@validator`, `class Config:`).

## 2. LLM Client Interfaces (OpenAI-Compatible)
- Route all LLM calls through the standard **OpenAI-compatible client** (`openai.OpenAI` / `AsyncOpenAI`) using `base_url` and `api_key` from environment variables.
- Always set an explicit request `timeout` and structured output (`response_format`).
- Never hardcode API keys or lock code to a single vendor URL.

## 3. Testing & Coverage (Every Module)
- Every new or changed Python module requires matching `pytest` tests in `tests/` covering:
  - happy path
  - invalid input / `ValidationError`
  - mocked external calls via `monkeypatch` (no live LLM calls in unit tests)
- Target >= 80% coverage per module via `pytest`.
- Java modules require JUnit 5 tests verified with `mvn clean test package`.

## 4. Explain Complex Logic Step by Step
- For retries, backoff, chunking, token math, SQL window functions, or security checks:
  - add concise comments explaining *why* (not just *what*)
  - provide a short numbered step-by-step walkthrough covering inputs, failure handling, and trade-offs.

## 5. Git & Safety Guardrails
- Never commit secrets, `.env` files, `.venv/`, or `target/` build outputs.
- Keep diffs small and flag any schema or IAM changes explicitly.
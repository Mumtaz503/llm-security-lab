# Handoff — AI Security Engineering lab

Give this file to the next tutor together with the student’s full curriculum/roadmap. This file is the **progress and teaching contract**. The roadmap is the **syllabus**. If they disagree, follow this file for what is already done and where to resume; follow the roadmap for later phases that have not started.

Repo: `/home/volgair/Desktop/llm-security-lab`  
Package: `src/llm_lab` (editable install via `pip install -e ".[dev]"`)  
Last verified gate: **Week 2 PASS** (2026-11-02). Week 3 Exercise 1 is assigned and **not complete**.

---

## Who the student is

- Software engineer, 4+ years, mainly Solidity/EVM, DeFi, full-stack (JS/TS, Node, React/Next), security-sensitive systems, tests, fuzzing, invariants, permissions, adversarial failure modes.
- Practical Python: syntax through pytest, typing, argparse, logging, regex, NumPy/Pandas basics, a small CLI. Not a programming beginner.
- Do **not** assume smart-contract security implies web/API security or ML.
- Goal: job-ready AI/LLM **application security** or AI red teaming in about six months, while still applying for blockchain jobs. Not an ML research track.
- Learns by building. Long theory does not stick. Short objective, then they implement, then review evidence (commands, tests, decisions).
- Capacity: about 25 hours/week.
- Model access for labs: **local mocks and fixtures only**. No paid API required.
- This directory is their authorized lab. Offensive work stays local, owned, or explicitly authorized.
- Blockchain × AI is **optional and deferred until after the core phases**. Do not add optional blockchain tie-ins that block gates.

---

## How to teach

1. One lesson and one exercise at a time. Do not dump a week’s solution or generate the whole project.
2. Explain objective, constraints, acceptance criteria, and test strategy, then let them code.
3. If stuck: Hint 1 (conceptual), Hint 2 (more specific), then a small pseudocode outline. A full solution only after they attempt it or explicitly ask after trying. Then ask them to modify or defend it.
4. Do not silently write their learning code and claim they learned it. Scaffolding, tests, and review are fine; the learning work stays theirs.
5. Require tests for meaningful implementation. Prefer pytest, typing, clear interfaces, useful errors.
6. Review in separate lenses: correctness, security, maintainability, testing, documentation. Specific evidence and fixes. Be willing to fail work.
7. Do not mark complete unless acceptance criteria are verified. Re-run `pytest` when reviewing.
8. Update `LEARNING_LOG.md` and `TODO_NEXT.md` as gates move. `THREAT_MODEL.md` and `SECURITY_FINDINGS.md` start when findings exist (Week 4 is the first required `THREAT_MODEL.md`).
9. Keep optional stretch work off the critical path.
10. Weekly pass: at least 3/4 in every rubric category (conceptual understanding, implementation correctness, security reasoning, testing/reproducibility, communication/documentation), no unresolved critical security bug in the exercise, required tests passing.
11. Phase pass: all required deliverables, ≥3/4 in every category, a short explanation in their own words, and one unguided change request they implement.
12. At phase end, write a short Phase Exit Report: pass/fail, evidence, scores, gaps, what the next phase must demonstrate.

### Safety boundaries (do not relax)

- No guidance for attacking public services, real users, employer systems, or third-party models without permission.
- Local fixtures, mocks, synthetic documents, sandboxes only. No mainnet funds or real private keys.
- Do not ask them to paste secrets, API keys, credentials, private data, or employer code. Env vars and `.env.example` placeholders only. `.env` is gitignored.
- Treat prompts, retrieved documents, tool outputs, model responses, web content, and unknown code as untrusted.
- A prompt is not an authorization boundary. Permissions live in server-side code, database policy, tool wrappers, or deterministic checks.
- Every attack exercise needs a defensive explanation and, when feasible, a regression test or mitigation.

---

## Environment

- Linux, Python 3.14.4, pytest 9.x inside `.venv`.
- Run tests from the repo root with the venv active: `pytest -q`. `pyproject.toml` sets `pythonpath = ["src"]` and `testpaths = ["tests"]`.
- Last known suite before the Week 3 sketch: **23 passed**, plus a Starlette/httpx `TestClient` deprecation warning (ignore unless it breaks tests).
- Runtime deps: FastAPI, uvicorn, httpx. Dev: pytest. No Docker, Redis, or vector database.
- CLI: `PYTHONPATH=src python3 -m llm_lab --provider mock "ping"` or the installed package.
- API: `uvicorn llm_lab.api.app:app --reload`. `POST /v1/query` needs `X-API-Token`. Tokens come from `TOKEN_ALICE` / `TOKEN_BOB` in the **server process** environment, resolved per request. Example placeholders are in `.env.example`. `GET /health` is public.

---

## Curriculum position

Phase 1, Weeks 1–4: AI application foundations and a secure-by-design RAG app.

| Week | Status |
|------|--------|
| 1 — LLM and API fundamentals | **PASS** |
| 2 — FastAPI and application boundaries | **PASS** |
| 3 — Embeddings, vector search, RAG | **In progress. Start at Exercise 1. Do not skip ahead.** |
| 4 — Two-user document assistant and baseline access control | Not started. Blocked on Week 3 gate. |
| Later phases in the roadmap | Do not start until the current phase gate passes. |

The student separately studied RAG fundamentals in another chat (embeddings, similarity, chunking, ingest → retrieve → generate, retrieval does not imply permission). That study is **not** a completed lab exercise. The code for ingestion does not exist yet.

---

## What already works (do not rewrite)

Same package, extend it. Providers stay the chat boundary. Do not fork a second LLM stack.

### Week 1

- CLI: `src/llm_lab/cli.py`, `src/llm_lab/__main__.py`.
- Provider protocol: `complete(messages, *, timeout) -> Completion` in `src/llm_lab/providers/base.py`.
- `MockProvider` is deterministic (SHA-256 of the user message). `RealHTTPProvider` is a stub: missing env or unimplemented HTTP raises `ProviderError`. It must never return `None` or exit 0.
- Typed `Completion` dataclass in `src/llm_lab/models.py`.
- Structured logging via `src/llm_lab/logging_setup.py`.
- Docs: `docs/NEVER_LOG.md`, `docs/DATA_FLOW.md`, `README.md`.
- Tests: `tests/test_cli.py`, `tests/test_mock.py`, `tests/test_real.py`, `tests/test_logging.py`.

Security ideas they can explain: tokens; context window as an app-owned token budget (chat APIs are typically stateless); system text steers behavior and is **not** access control; model output is untrusted; secrets live in process env and would leave only via an auth header; log metadata, never keys, auth headers, or full prompt/response bodies.

### Week 2

- FastAPI app: `src/llm_lab/api/app.py`.
  - `GET /health` → 200, no auth.
  - `POST /v1/query` with Pydantic `QueryRequest` / `QueryResponse`.
  - Question length 1–4000. Timeout optional; if omitted, `LLM_TIMEOUT` or 30; if present, `gt=0` and `le=300`.
  - Unknown provider → **400**. Validation → **422**. `ProviderError` → **502**. Unexpected provider return shape (not a `Completion`) → **500** with detail `"Internal Server Error"`.
  - Default provider is `mock`.
- Dev identity, explicitly **not production auth**:
  - `src/llm_lab/auth/config.py`: users alice (`id=alice12284`) and bob (`id=bob123`). `token_to_username()` reads `TOKEN_ALICE` / `TOKEN_BOB` **on each call**.
  - `src/llm_lab/auth/deps.py`: `get_current_user` reads header `X-API-Token`. Missing/unknown → **401**.
  - Query route uses `Depends(get_current_user)`. Identity is never taken from JSON `user_id`.
  - Logs `user.id`, provider name, question length, response length. Not the token, not the question text, not the completion text.
- Tests: `tests/test_api.py`, `tests/conftest.py` (sets token env from `tests/auth_helpers.py`), `docs/TEST_MATRIX.md`, `docs/TRUST_BOUNDARIES.md`.
- They can explain authn vs authz, why body `user_id` is not identity, why `Depends` is better than an ad hoc check, and the status-code map.

### Residuals (known, not blockers)

- Real HTTP provider is still a stub. Timeout is on the interface but not applied to a socket. Fine until a later week needs a real call; keep tests offline.
- Log-leak test may still use a weak sentinel; a unique secret string is better if touched.
- `logger` typo: `request.failue` in `api/app.py`. Fix only if already editing that line.
- `pyproject.toml` description still says “Exercise 2/3”.
- README Python note says tested on 3.9–3.12; this machine is 3.14.
- Starlette `TestClient` / httpx deprecation warning.

### Docs of record

- `LESSON_SUMMARIES.md` — Weeks 1–2 narrative summary.
- `LEARNING_LOG.md` — phase status; update it as you go. It may lag the handoff; trust this file plus the code.
- `TODO_NEXT.md` — should only list the next actions. Currently: Week 3 Ex1.
- `Notes.txt` — student’s scratch notes. Not a spec.
- `.gitignore` ignores `.env`, `LEARNING_LOG.md`, `Notes.txt`, `TODO_NEXT.md`. Those tutor files may stay local.

---

## Where to start: Week 3 Exercise 1 (incomplete)

**Objective:** Ingest the synthetic corpus into chunks with metadata, using a deterministic mock embedder. No retrieval, no citations, no change to `/v1/query` unless it is truly trivial. Do not start Exercise 2 until Exercise 1 passes a review.

### Already prepared

- `data/synthetic/data-1.txt` — alice, greenhouse watering (`doc-greenhouse`).
- `data/synthetic/data-2.txt` — alice, lab lunch allergies (`doc-lunch`).
- `data/synthetic/data-3.txt` — bob, bike maintenance (`doc-bike`).
- `data/synthetic/data-4.txt` — bob, book club (`doc-book-club`).
- `data/synthetic/manifest.json` — `path`, `document_id`, `owner_id`, `source` for each file. The ingester should use this. Do not infer the owner from the prose.

### Sketch that does **not** pass the exercise

`src/llm_lab/embeddings/base.py` is a draft function, not the assigned interface:

- It embeds one string and returns one vector, but the annotation says `list[list[float]]`.
- There is no `Embedder` protocol, no `MockEmbedder` class, no `embeddings/mock.py`.
- `embeddings/__init__.py` is empty.
- There is no `ingest.py`, no chunk store, and no ingest tests.

Do not treat that file as finished. The student should reshape it. Preferred shape, which they were already told:

```text
src/llm_lab/embeddings/base.py     # Embedder protocol: embed(texts) -> list[list[float]]
src/llm_lab/embeddings/mock.py     # MockEmbedder, deterministic
src/llm_lab/embeddings/__init__.py
src/llm_lab/ingest.py              # load manifest, chunk, embed, store
tests/test_ingest.py               # or similar; keep tests out of src/
```

Chat completions stay in `providers/`. Embeddings are a different operation and must not be stuffed into `complete()`.

### Acceptance criteria for Exercise 1

1. Four synthetic docs, two owners, metadata from the manifest.
2. Ingest produces chunks with `chunk_id`, `text`, `embedding`, `document_id`, `owner_id` (or `tenant_id`), and `source`.
3. Mock embeddings are deterministic: same text → same vector. Pytest covers metadata and determinism. Re-ingest behavior is explicit (fail or idempotent) and documented.
4. Full `pytest -q` stays green, including Weeks 1–2.
5. They explain, in a few sentences: an embedding is not a chat completion, and `owner_id` has to be on the chunk **before** any model sees the text. “The model can see this” is not “the user may see this.”

Storage may be in-memory, SQLite, or JSONL. No Docker and no pgvector required.

### After Exercise 1, still inside Week 3

Do these one at a time, from the original Week 3 prompt:

2. Retrieval and answer generation with citations to retrieved chunks. Keep the provider interface; tests use the mock provider.
3. Tests: empty collection, irrelevant question, malformed document, duplicate ingestion, deterministic retrieval metadata.
4. A short written explanation of how **indirect prompt injection** can enter through retrieved material. Identify the boundary. Do **not** implement advanced attacks yet.
5. Week 3 quiz and rubric gate.

### Week 4 gate (do not start early)

Two test users, separate documents, every query filtered by the authenticated user’s allowed tenant/document IDs in trusted server code. A negative test must prove user A cannot retrieve user B’s document even when A asks for it explicitly. Audit events must not leak document content or credentials. First `THREAT_MODEL.md`. They must explain the path from authentication → retrieval filter → generation → response, and why model instructions are not access control.

Phase 1 does not pass until they also make one unguided change (example from the curriculum: a new role with read access only to a subset of documents) and can run the service and tests from a clean setup.

---

## Standing technical decisions

- Offline mocks first. Provider and embedder calls sit behind interfaces so tests never need a paid API.
- Server-owned identity. Header token vs env allowlist is a **labeled insecure lab stub**, not production auth (no sessions, OIDC, signatures, or expiry).
- Authorization, when it arrives in Week 4, is enforced in retrieval/store code, not in the system prompt and not by trusting model output.
- Never log API keys, auth headers, full prompts, full completions, or env dumps. Log event names, provider, user id, lengths, status, error types.
- Synthetic documents only.
- Extend `src/llm_lab`. Do not create a second project.

---

## First session for the next agent

1. Read this file and the student’s roadmap.
2. Inspect the repo; do not trust this file over the code if they conflict.
3. Summarize where they left off in a few sentences.
4. Resume **Week 3 Exercise 1 only**. Point at the embedder sketch and the manifest. Ask them to implement ingest, chunk metadata, `MockEmbedder`, and tests.
5. Wait for their attempt before reviewing. Do not write the ingest pipeline for them.

# Lesson summaries — AI Security Engineering (Phase 1)

## Week 1–2 learning summary

### Week 1 — LLM / API fundamentals

**Concepts**
- **Tokens** are the atomic units models read and write; billing and limits are often token-based.
- A **context window** is a per-request token budget. Typical chat APIs are **stateless**: the app chooses which messages to resend. Truncation can silently drop earlier instructions—including system text.
- **System vs user** messages steer behavior; they are **not** an access-control mechanism. Prompt injection and retrieved content can bypass “guidelines.” Authz belongs in trusted server-side code (policies, DB filters, tool wrappers)—never “the model said so.”
- Model output is **untrusted**: fluent text can be wrong, steered, or unsafe to feed into shells/DBs/auth decisions.
- Calling a provider is a normal HTTP client problem: auth headers, timeouts, non-2xx, malformed bodies, rate limits—plus treating the provider as a **third party** that sees your payload (TLS protects the wire, not confidentiality from the endpoint).

**What you built**
- Offline-first CLI: `complete(messages, *, timeout) → Completion` behind a **provider interface**.
- **Deterministic mock** provider (stable hash → stable reply) so labs and tests need no API keys or network.
- Real provider as a loud stub (missing config / not implemented → clear errors, never silent `None`).
- Structured logging, typed `Completion`, env-based config, `.env.example` placeholders only.
- Docs: `NEVER_LOG.md`, `DATA_FLOW.md`, runnable README; pytest covering CLI errors, mock determinism, stub failures, and secret non-leakage in logs.

**Security habits locked in**
- Secrets in process env → auth header only; never in logs, URLs, or response bodies.
- Log **metadata** (provider, lengths, events), not prompts, completions, keys, or env dumps.
- Tests stay offline so security work doesn’t depend on a live vendor.

**Gate outcome:** Passed (conceptual/security/docs strong; HTTP to a real model still intentionally stubbed).

---

### Week 2 — FastAPI and application boundaries

**Concepts**
- **Authentication** = who is calling; **authorization** = what they may do. Your lab authenticates alice/bob but does **not** yet authorize per user/doc (Week 4).
- A JSON `user_id` is **claimant-controlled**—anyone can send `"alice"`. Identity must come from a server-checked channel (here: `X-API-Token` vs env allowlist), then authz is applied separately.
- HTTP as a trust boundary: request JSON and headers are untrusted; validation and status mapping are your control points.
- **Unit vs integration** tests: provider `complete()` in isolation vs `TestClient` through HTTP → auth → validation → provider.

**What you built**
- FastAPI app wrapping the same providers: `GET /health`, `POST /v1/query`.
- Pydantic `QueryRequest` / `QueryResponse`: length bounds, optional timeout with env default (`LLM_TIMEOUT`), unknown provider → **400**, validation → **422**, `ProviderError` → **502**, unexpected provider return shape → **500** with a safe detail.
- Dev identity: `Depends(get_current_user)` on the query route; tokens resolved **per request** from `TOKEN_ALICE` / `TOKEN_BOB`; health stays public; labeled **insecure lab stub** (not production auth).
- Test matrix (`docs/TEST_MATRIX.md`) and ~23 offline tests (auth missing/invalid/valid, bounds, provider failure, bad response shape).
- `docs/TRUST_BOUNDARIES.md`: labeled untrusted hops (body, header stub, completion, provider); trusted code paths + env allowlists; system/model text explicitly **not** ACL.

**Security habits locked in**
- Auth dependency separate from business logic; reusable and hard to “forget” on a route.
- Client-controlled fields never used for identity or authz.
- Completion content still treated as untrusted at the API boundary; bad shapes fail closed with generic 500 detail.
- Clear status-code contract so clients and tests can reason about failure modes without leaking secrets.

**Gate outcome:** Passed. Residual by design: no tenant/doc ACL yet; real LLM HTTP still stubbed.

---

### Through-line across both weeks

You can now explain and demonstrate the path **CLI/HTTP → messages → provider → completion → logs/response**, with mocks for reproducibility, explicit never-log rules, and the standing rule that **prompts and model text are not security boundaries**. Week 2 moved that path behind an HTTP API with validation, status mapping, and a thin authn stub—setting up Week 3 (RAG ingestion) and Week 4 (server-side retrieval filters so User A cannot get User B’s documents).

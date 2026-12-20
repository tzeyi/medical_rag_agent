# Progress Log

## Status
| Phase | Status | Notes |
|---|---|---|
| 0 Setup | ✅ | Infra, config, LLM factory, tracing |
| 1 UI + RAG agent | 🟡 | KB, router, RAG, booking agent |
| 2 Ingestion pipeline | ⬜ | |
| 3 Evaluation | ⬜ | |
| 4 Caching | ⬜ | |
| 5 Load balancing + sessions | ⬜ | |
| 6 Hardening (stretch) | ⬜ | |

## Phase notes

### Phase 0: Setup
- Config in one typed `Settings` class; `get_chat_model()` returns `BaseChatModel`, so swapping Groq ↔ Ollama ↔ Claude is a `.env` change (no vendor lock-in).
- Interview: *hosted vs. self-hosted LLM in healthcare?* Hosted is faster and stronger but data leaves your boundary (needs a BAA); self-hosted is private but slower and weaker.

### Phase 1: UI + RAG agent
**Flow:** `safety_check` → `router` → `rag_answer` | `care_navigator` | `escalate` | `out_of_scope`
- **`safety_check`:** regex, runs before any LLM. Deterministic, can't be prompt-injected; favours recall.
- **`router`:** fast LLM + structured output (`RouteDecision`), last 6 messages only.
- **`rag_answer`:** hybrid search (BM25 for exact terms + kNN for meaning, fused by **RRF** on rank) over alias `kb_current`; answers only from numbered sources; sources + disclaimer added in code.
- **`care_navigator`:** `create_agent` with thin tools over services (find doctor, list slots, book, cancel); `interrupt()` confirms every booking/cancel; idempotency key + `UNIQUE(slot_id)` block double-booking.
- **Interview:** *how do you stop an agent doing harm?* Deterministic checks first, narrow tools, human confirmation, rules enforced in services/DB.

## Experiment results
| Experiment | hit@5 | correctness | groundedness | p95 latency | cost/q | Notes |
|---|---|---|---|---|---|---|

## Open questions

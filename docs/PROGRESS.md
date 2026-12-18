# Progress Log

## Status
| Phase | Status | Notes |
|---|---|---|
| 0 Setup | ✅ | Infra, config, LLM factory, tracing |
| 1 UI + RAG agent | ⬜ | |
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
- Hybrid search: **BM25** (improved TF-IDF on an inverted index built at index time, no embeddings) catches exact terms like "A1C"; **kNN** on embeddings catches meaning ("sugar" ≈ "glucose").
- **RRF** merges the two lists by rank, `1/(60 + rank)` summed, because BM25 and cosine scores aren't on the same scale.

## Experiment results
| Experiment | hit@5 | correctness | groundedness | p95 latency | cost/q | Notes |
|---|---|---|---|---|---|---|

## Open questions

# Agentic RAG — working context

Full spec: [PROJECT_agentic_rag.md](PROJECT_agentic_rag.md). Read it once; this file is the fast summary + current state.

## What this is

A career-gap-closing build, not a demo. RAG over a fictional **HPU-500 Hydraulic Power Unit** service manual ([data/corpus/](data/corpus/), 8 docs). The point of the project is the **evaluation**, not the chatbot.

**The thesis that must survive:** build the dumb version first, measure it, add the agent only where the numbers justify it. A negative result (agent loses on simple lookups, wins on multi-doc, costs more) *is* the write-up. Do not optimize anything before measuring it.

## Models (updated 2026-08-31)

| Role | Model | Via |
|---|---|---|
| Embeddings | ONNX MiniLM-L6-v2 | local, in-process ([ingest.py](src/agentic_rag/ingest.py) `LocalEmbeddings`) |
| Generation + agent | `gpt-4o-mini` | OpenAI API |
| Ragas judge | `claude-haiku-4-5-20251001` | Anthropic API — different model family from generator |

Two keys: `OPENAI_API_KEY` (generation), `ANTHROPIC_API_KEY` (judge). Ragas scoring uses `max_workers=4`.

**Rate-limit history:** Groq (200K TPD), OpenRouter (50 req/day), Gemini free tier (20 req/day for gemini-3.6-flash) all proved too restrictive for eval (720+ scoring calls across 4 pipelines). Paid APIs are necessary for reliable evaluation.

**Premium run — ASK BEFORE PHASE 7.** When the write-up is being finalized, ask Ishaan whether to do one paid run (Claude Sonnet generation + `gpt-4o-mini` judge) for unimpeachable headline numbers (~$2–15).

## Phase status

- **0 Corpus + gold set** — ✅ 8 docs, 45 questions in [data/gold_set.json](data/gold_set.json) (factual/multi_doc/troubleshooting/procedural/ambiguous/unanswerable)
- **1 Baselines** — ✅ vector + BM25 ([retrieve.py](src/agentic_rag/retrieve.py))
- **2 Eval harness** — ✅ scored all 4 pipelines (n=45 each). Results in `data/results/`.
- **3 Retrieval improvements** — ✅ hybrid (RRF) measured: ctx_recall ≈ vector (0.593 vs 0.601), no clear win. BM25 worst across all metrics.
- **4 Agent** — ✅ scored. Best context_precision (0.661) and answer_correctness (0.652), but faithfulness drops (0.809 vs vector's 0.916). Wins on factual/troubleshooting/procedural; ties on multi_doc/ambiguous/unanswerable. 2x latency vs vector (2.24s vs 1.13s).
- **5 FastAPI service** — ✅ sync FastAPI app ([service.py](src/agentic_rag/service.py)): `POST /ask` → answer + sources + confidence + latency, structured JSON logging, health check.
- **6 Docker + CI** — ✅ [Dockerfile](Dockerfile) with build-time ingest, [GitHub Actions](.github/workflows/ci.yml) running pytest + eval suite on push. Cloud deploy pending (needs a target).
- **7 Write-up** — ✅ [README.md](README.md) with results, per-type breakdown, trade-off analysis, architecture, chart. Premium run not yet done (ask Ishaan).

### Headline numbers (2026-08-31, gpt-4o-mini gen, claude-haiku judge)

| Pipeline | ctx_prec | ctx_recall | faith | ans_corr | latency |
|---|---|---|---|---|---|
| vector | 0.513 | 0.601 | **0.916** | 0.603 | **1.13s** |
| bm25 | 0.354 | 0.481 | 0.799 | 0.472 | 0.89s |
| hybrid | 0.400 | 0.593 | 0.912 | 0.574 | 1.95s |
| agent | **0.661** | **0.615** | 0.809 | **0.652** | 2.24s |

Next concrete step: Phase 7 — write-up (README + analysis).

## Commands

```bash
python -m agentic_rag.ingest                        # build the Chroma store
python -m agentic_rag.evaluate --pipeline all       # vector, bm25, hybrid, agent
python -m agentic_rag.evaluate --compare data/results/<a>.json data/results/<b>.json
python -m agentic_rag.agent "What action does fault code E-103 require?"
uvicorn agentic_rag.service:app --reload            # FastAPI service
pytest                                              # smoke tests, no API key needed
docker build -t agentic-rag . && docker run -p 8000:8000 --env-file .env agentic-rag
```

## Scope discipline (from the spec — enforce it)

One corpus. One cloud. One orchestration framework. One write-up. Do **not** build a frontend, a second corpus, a provider-swap abstraction, a caching layer, or async. If a phase gate is failing, fix that before starting the next phase. Report uncertainty (intervals, not point estimates). Always compare against something dumber.

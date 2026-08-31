# Agentic RAG — Evaluated Retrieval over Technical Documentation

RAG over an 8-document HPU-500 hydraulic power unit service manual, scored with [Ragas](https://docs.ragas.io/) on a 45-question gold set. The interesting part isn't the chatbot. It's the evaluation.

I built the dumb retrieval first, measured it, then added the agent. The agent wins on some question types and loses on others. That's the finding.

![Pipeline Comparison](docs/pipeline_comparison.png)

## Results

45 questions (15 factual, 8 multi-doc, 8 troubleshooting, 5 procedural, 4 unanswerable, 5 ambiguous). Generator: `gpt-4o-mini`. Judge: `claude-haiku-4-5-20251001` — a different model family from the generator, so the judge isn't grading its own work.

| Pipeline | Context Precision | Context Recall | Faithfulness | Answer Correctness | Latency |
|---|---|---|---|---|---|
| Vector (baseline) | 0.513 ± 0.472 | 0.601 ± 0.406 | **0.916 ± 0.159** | 0.603 ± 0.220 | **1.13s** |
| BM25 | 0.354 ± 0.452 | 0.481 ± 0.428 | 0.799 ± 0.270 | 0.472 ± 0.239 | 0.89s |
| Hybrid (RRF) | 0.400 ± 0.464 | 0.593 ± 0.415 | 0.912 ± 0.169 | 0.574 ± 0.211 | 1.95s |
| Agent (ReAct) | **0.661 ± 0.456** | **0.615 ± 0.399** | 0.809 ± 0.230 | **0.652 ± 0.242** | 2.24s |

Mean ± std, n=45. Full 95% confidence intervals are in the saved result files under `data/results/`.

### Where the agent wins and loses

| Question Type | Agent | Vector | Delta |
|---|---|---|---|
| Factual (n=15) | 0.805 | 0.810 | −0.005 |
| Multi-doc (n=8) | 0.555 | 0.475 | +0.080 |
| Troubleshooting (n=8) | 0.595 | 0.622 | −0.027 |
| Procedural (n=5) | 0.601 | 0.487 | +0.114 |
| Unanswerable (n=4) | 0.602 | 0.435 | +0.167 |
| Ambiguous (n=5) | 0.531 | 0.407 | +0.124 |

Answer correctness by question type. The agent's biggest gains are on unanswerable (+0.167) and procedural (+0.114) questions: it knows when to say "I don't have this" and handles multi-step procedures better than a single retrieval pass. For simple factual lookups, the dumb pipeline already works. Troubleshooting is a wash.

### The trade-off

The agent retrieves better context (precision 0.661 vs 0.513) but hallucinates more (faithfulness 0.809 vs 0.916). The extra reasoning steps in the ReAct loop give it room to make things up. It's also 2x slower.

In practice, you'd use the agent for complex questions and fall back to plain vector search for factual lookups. The per-type numbers back that up.

### What didn't work

BM25 was the weakest pipeline across every metric. On a small, homogeneous corpus like this, keyword matching just adds noise that semantic search avoids.

Hybrid (reciprocal rank fusion of vector + BM25) matched vector's faithfulness but never consistently beat it. Averaging the two rankings washes out vector's advantage without adding anything from BM25's side.

I also burned time on free-tier LLM APIs for eval scoring. Groq's 200K token-per-day limit, OpenRouter's 50 requests/day, and Gemini's 20 requests/day all fall short when the eval suite needs 720+ scoring calls across 4 pipelines. Switched to paid OpenAI + Anthropic APIs and the problem went away.

### What the system still gets wrong

Multi-doc questions are the hardest category for every pipeline (agent: 0.555, vector: 0.475). When the answer lives across two or three documents, nothing reliably retrieves all the pieces.

The agent's 0.809 faithfulness means roughly 1 in 5 claims aren't fully grounded in retrieved context. That needs guardrails before production.

The gold set is small (n=45, as few as 4 questions per type), so per-type scores have wide confidence intervals. The overall trends hold; individual type rankings could shift with more questions.

## Architecture

```
Question → Agent (LangGraph ReAct) → Tools → Answer
                                        ├── search_documentation (semantic, ChromaDB)
                                        ├── keyword_search (BM25)
                                        └── lookup_fault_code (structured dict)
```

Embeddings are local ONNX MiniLM-L6-v2 (no API key). ChromaDB stores 119 chunks (500 tokens, 50 overlap). The agent runs `gpt-4o-mini` with 3 tools and a recursion limit of 12. Evaluation uses Ragas 0.3.x with Claude Haiku 4.5 as judge, a different model family from the generator.

## Quick start

```bash
pip install -e ".[dev]"
python -m agentic_rag.ingest                  # build vector store (no API key)
python -m agentic_rag.agent "What action does fault code E-103 require?"

# API
uvicorn agentic_rag.service:app --reload
# POST http://localhost:8000/ask {"question": "..."}

# Evaluation (needs OPENAI_API_KEY + ANTHROPIC_API_KEY in .env)
python -m agentic_rag.evaluate --pipeline all
python -m agentic_rag.evaluate --compare data/results/a.json data/results/b.json

pytest                                        # no API key needed
```

## Docker

```bash
docker build -t agentic-rag .
docker run -p 8000:8000 --env-file .env agentic-rag
```

## API

`POST /ask`
```json
{"question": "What is the maximum system pressure?"}
```
```json
{
  "answer": "The maximum continuous pressure is 280 bar...",
  "sources": [{"content": "...retrieved chunk..."}],
  "confidence": "high",
  "latency_seconds": 2.1
}
```

`GET /health` returns `{"status": "ok"}`

## Project structure

```
src/agentic_rag/
├── agent.py        LangGraph ReAct agent, 3 tools
├── config.py       Pydantic settings (.env)
├── evaluate.py     Ragas eval harness, per-type breakdown, CI
├── generate.py     Prompt template + LLM call
├── ingest.py       Document loading, chunking, local ONNX embeddings
├── retrieve.py     Vector search, BM25, hybrid RRF
└── service.py      FastAPI service

data/
├── corpus/         8 HPU-500 service manual documents
├── gold_set.json   45 questions with reference answers
└── results/        Saved eval runs (gitignored)
```

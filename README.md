# Agentic RAG — Evaluated Retrieval over Technical Documentation

RAG system over an 8-document HPU-500 hydraulic power unit service manual, with four retrieval strategies scored on a 45-question gold set using [Ragas](https://docs.ragas.io/) metrics. The point of the project is the evaluation, not the chatbot.

**Thesis:** build the dumb version first, measure it, add the agent only where the numbers justify it. A negative result is a finding, not a failure.

![Pipeline Comparison](docs/pipeline_comparison.png)

## Results

Four pipelines evaluated on 45 questions (15 factual, 8 multi-doc, 8 troubleshooting, 5 procedural, 4 unanswerable, 5 ambiguous). Generator: `gpt-4o-mini`. Judge: `claude-haiku-4-5-20251001` (different model family from generator). Embeddings: local ONNX MiniLM-L6-v2.

| Pipeline | Context Precision | Context Recall | Faithfulness | Answer Correctness | Latency |
|---|---|---|---|---|---|
| Vector (baseline) | 0.513 ± 0.472 | 0.601 ± 0.406 | **0.916 ± 0.159** | 0.603 ± 0.220 | **1.13s** |
| BM25 | 0.354 ± 0.452 | 0.481 ± 0.428 | 0.799 ± 0.270 | 0.472 ± 0.239 | 0.89s |
| Hybrid (RRF) | 0.400 ± 0.464 | 0.593 ± 0.415 | 0.912 ± 0.169 | 0.574 ± 0.211 | 1.95s |
| **Agent (ReAct)** | **0.661 ± 0.456** | **0.615 ± 0.399** | 0.809 ± 0.230 | **0.652 ± 0.242** | 2.24s |

All values are mean ± std over n=45 questions. 95% confidence intervals are in the saved result files.

### Where the agent wins and loses

| Question Type | Agent | Vector | Delta |
|---|---|---|---|
| Factual (n=15) | 0.805 | 0.810 | −0.005 |
| Multi-doc (n=8) | 0.555 | 0.475 | +0.080 |
| Troubleshooting (n=8) | 0.595 | 0.622 | −0.027 |
| Procedural (n=5) | 0.601 | 0.487 | +0.114 |
| Unanswerable (n=4) | 0.602 | 0.435 | +0.167 |
| Ambiguous (n=5) | 0.531 | 0.407 | +0.124 |

Answer correctness by question type. The agent's biggest gains are on **unanswerable** (+0.167) and **procedural** (+0.114) questions — it recognizes when information is missing and handles multi-step procedures better. On **factual** lookups it's a wash: the dumb pipeline already works. On **troubleshooting** the vector baseline slightly edges it.

### The trade-off

The agent trades **faithfulness for retrieval quality**. Its context_precision (0.661) is 29% higher than vector's (0.513), meaning it retrieves more relevant chunks. But faithfulness drops from 0.916 to 0.809 — the extra reasoning steps in the ReAct loop introduce hallucination risk. It's also 2× slower (2.24s vs 1.13s mean latency).

An enterprise deployment might use the agent for complex questions (multi-doc, procedural, unanswerable) and fall back to vector search for simple factual lookups — the data supports that split.

### What didn't work

- **BM25** was the weakest pipeline across all metrics. On this small, homogeneous corpus, keyword matching adds noise that semantic search avoids.
- **Hybrid (RRF)** matched vector's faithfulness but didn't consistently beat it on retrieval or correctness. The reciprocal rank fusion averaging washes out vector's advantage without adding BM25's.
- **Free-tier LLM APIs** for eval scoring (Groq 200K TPD, OpenRouter 50 req/day, Gemini 20 req/day) all proved unworkable — the eval suite makes 720+ scoring calls across 4 pipelines. Paid APIs were necessary.

### What the system still gets wrong

- **Multi-doc questions** remain the hardest category for all pipelines (agent: 0.555, vector: 0.475). When the answer spans multiple documents, no pipeline reliably retrieves all needed chunks.
- **Faithfulness under agent reasoning** — the agent's 0.809 faithfulness means roughly 1 in 5 claims aren't fully grounded in retrieved context. This would need guardrails in production.
- The **small gold set** (n=45, as few as 4 per type) means per-type scores carry wide confidence intervals. The overall trends are directionally reliable; per-type rankings are suggestive, not definitive.

## Architecture

```
Question → Agent (LangGraph ReAct) → Tools → Answer
                                        ├── search_documentation (semantic, ChromaDB)
                                        ├── keyword_search (BM25)
                                        └── lookup_fault_code (structured dict)
```

- **Embeddings:** ONNX MiniLM-L6-v2 (local, no API key)
- **Vector store:** ChromaDB (119 chunks, 500 tokens, 50 overlap)
- **Agent:** LangGraph ReAct with `gpt-4o-mini`, 3 tools, recursion limit 12
- **Evaluation:** Ragas 0.3.x — context precision, context recall, faithfulness, answer correctness
- **Judge:** Claude Haiku 4.5 (Anthropic) — deliberately a different model family from the generator

## Quick start

```bash
# Install
pip install -e ".[dev]"

# Build vector store (no API key needed)
python -m agentic_rag.ingest

# Ask a question
python -m agentic_rag.agent "What action does fault code E-103 require?"

# Run the API
uvicorn agentic_rag.service:app --reload
# POST http://localhost:8000/ask {"question": "..."}

# Run evaluation (needs OPENAI_API_KEY + ANTHROPIC_API_KEY)
python -m agentic_rag.evaluate --pipeline all

# Compare runs
python -m agentic_rag.evaluate --compare data/results/a.json data/results/b.json

# Tests (no API key needed)
pytest
```

## Docker

```bash
docker build -t agentic-rag .
docker run -p 8000:8000 --env-file .env agentic-rag
```

## API

**`POST /ask`**
```json
{"question": "What is the maximum system pressure?"}
```
Response:
```json
{
  "answer": "The maximum continuous pressure is 280 bar...",
  "sources": [{"content": "...retrieved chunk..."}],
  "confidence": "high",
  "latency_seconds": 2.1
}
```

**`GET /health`** → `{"status": "ok"}`

## Project structure

```
src/agentic_rag/
├── agent.py        # LangGraph ReAct agent with 3 tools
├── config.py       # Pydantic settings (.env)
├── evaluate.py     # Ragas eval harness with CI, per-type breakdown
├── generate.py     # Prompt template + LLM call
├── ingest.py       # Document loading, chunking, local ONNX embeddings
├── retrieve.py     # Vector search, BM25, hybrid RRF
└── service.py      # FastAPI service

data/
├── corpus/         # 8 HPU-500 service manual documents
├── gold_set.json   # 45 questions with reference answers
└── results/        # Saved eval runs (gitignored)
```

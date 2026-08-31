"""FastAPI service wrapping the RAG agent."""
from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone

from fastapi import FastAPI
from pydantic import BaseModel

from .agent import agent_answer, create_rag_agent

logger = logging.getLogger("agentic_rag.service")

app = FastAPI(title="HPU-500 RAG Service", version="0.1.0")

_agent = None


def _get_agent():
    global _agent
    if _agent is None:
        _agent = create_rag_agent()
    return _agent


class AskRequest(BaseModel):
    question: str


class Source(BaseModel):
    content: str


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
    confidence: str
    latency_seconds: float


REFUSAL_PHRASES = [
    "i cannot answer",
    "not found in the documentation",
    "no information available",
    "i don't have",
    "cannot find",
    "not mentioned",
    "no relevant information",
]


def _estimate_confidence(answer: str, contexts: list[str]) -> str:
    lower = answer.lower()
    if any(p in lower for p in REFUSAL_PHRASES):
        return "low"
    if not contexts:
        return "low"
    if len(contexts) >= 2:
        return "high"
    return "medium"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    start = time.time()
    answer, contexts = agent_answer(req.question, agent=_get_agent(), return_contexts=True)
    elapsed = round(time.time() - start, 2)

    confidence = _estimate_confidence(answer, contexts)
    sources = [Source(content=c) for c in contexts]

    logger.info(json.dumps({
        "event": "ask",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "question": req.question,
        "answer": answer,
        "num_sources": len(contexts),
        "confidence": confidence,
        "latency_seconds": elapsed,
        "contexts": contexts,
    }, default=str))

    return AskResponse(
        answer=answer,
        sources=sources,
        confidence=confidence,
        latency_seconds=elapsed,
    )


def configure_logging():
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


configure_logging()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("agentic_rag.service:app", host="0.0.0.0", port=8000, reload=True)

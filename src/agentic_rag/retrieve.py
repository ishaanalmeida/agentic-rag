"""Retrieval: vector similarity search and BM25 keyword search."""
from __future__ import annotations

from langchain_core.documents import Document
from rank_bm25 import BM25Okapi

from .config import settings
from .ingest import load_vector_store, load_documents, chunk_documents


def vector_search(query: str, k: int | None = None, vectorstore=None) -> list[Document]:
    k = k or settings.retrieval_k
    if vectorstore is None:
        vectorstore = load_vector_store()
    return vectorstore.similarity_search(query, k=k)


class BM25Retriever:
    def __init__(self, documents: list[Document] | None = None):
        if documents is None:
            raw = load_documents()
            documents = chunk_documents(raw)
        self.documents = documents
        tokenized = [doc.page_content.lower().split() for doc in documents]
        self.bm25 = BM25Okapi(tokenized)

    def search(self, query: str, k: int | None = None) -> list[Document]:
        k = k or settings.retrieval_k
        tokens = query.lower().split()
        scores = self.bm25.get_scores(tokens)
        top_indices = scores.argsort()[-k:][::-1]
        return [self.documents[i] for i in top_indices]


def hybrid_search(
    query: str,
    k: int | None = None,
    vectorstore=None,
    bm25_retriever: BM25Retriever | None = None,
    vector_weight: float = 0.5,
) -> list[Document]:
    """Reciprocal rank fusion of vector and BM25 results."""
    k = k or settings.retrieval_k
    fetch_k = k * 3

    vec_results = vector_search(query, k=fetch_k, vectorstore=vectorstore)
    if bm25_retriever is None:
        bm25_retriever = BM25Retriever()
    bm25_results = bm25_retriever.search(query, k=fetch_k)

    # ponytail: RRF with k=60 is standard; per-key dedup on first 200 chars
    rrf_k = 60
    scores: dict[str, float] = {}
    doc_map: dict[str, Document] = {}

    for rank, doc in enumerate(vec_results):
        key = doc.page_content[:200]
        scores[key] = scores.get(key, 0) + vector_weight / (rrf_k + rank + 1)
        doc_map[key] = doc

    for rank, doc in enumerate(bm25_results):
        key = doc.page_content[:200]
        scores[key] = scores.get(key, 0) + (1 - vector_weight) / (rrf_k + rank + 1)
        if key not in doc_map:
            doc_map[key] = doc

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [doc_map[key] for key, _ in ranked[:k]]

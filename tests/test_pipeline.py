"""Smoke tests that validate project structure and gold set without needing API keys."""
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_corpus_documents_exist():
    corpus_dir = REPO_ROOT / "data" / "corpus"
    md_files = list(corpus_dir.glob("*.md"))
    assert len(md_files) >= 8, f"Expected ≥8 corpus docs, found {len(md_files)}"
    for f in md_files:
        content = f.read_text(encoding="utf-8")
        assert len(content) > 200, f"{f.name} is too short to be a real document"


def test_gold_set_schema():
    path = REPO_ROOT / "data" / "gold_set.json"
    data = json.loads(path.read_text(encoding="utf-8"))

    assert "metadata" in data
    assert "questions" in data
    assert len(data["questions"]) >= 40

    required_fields = {"id", "question", "reference_answer", "source_document",
                       "source_passage", "question_type"}
    valid_types = {"factual", "multi_doc", "troubleshooting", "procedural",
                   "unanswerable", "ambiguous"}

    ids_seen = set()
    for q in data["questions"]:
        missing = required_fields - set(q.keys())
        assert not missing, f"Question {q.get('id', '?')} missing fields: {missing}"
        assert q["question_type"] in valid_types, f"Invalid type: {q['question_type']}"
        assert q["id"] not in ids_seen, f"Duplicate id: {q['id']}"
        ids_seen.add(q["id"])


def test_gold_set_type_distribution():
    path = REPO_ROOT / "data" / "gold_set.json"
    data = json.loads(path.read_text(encoding="utf-8"))

    types = {}
    for q in data["questions"]:
        types[q["question_type"]] = types.get(q["question_type"], 0) + 1

    assert types.get("factual", 0) >= 10, "Need ≥10 factual questions"
    assert types.get("unanswerable", 0) >= 3, "Need ≥3 unanswerable questions"
    assert types.get("multi_doc", 0) >= 5, "Need ≥5 multi-document questions"


def test_gold_set_source_docs_exist():
    """Every answerable question should reference a document that's in the corpus."""
    path = REPO_ROOT / "data" / "gold_set.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    corpus_files = {f.name for f in (REPO_ROOT / "data" / "corpus").glob("*.md")}

    for q in data["questions"]:
        if q["question_type"] == "unanswerable":
            continue
        for doc_name in q["source_document"].split(" + "):
            doc_name = doc_name.strip()
            assert doc_name in corpus_files, (
                f"Question {q['id']} references '{doc_name}' but it's not in data/corpus/"
            )


def test_bm25_retriever_runs():
    """BM25 retriever works without API keys — it's pure keyword matching."""
    from agentic_rag.ingest import load_documents, chunk_documents
    from agentic_rag.retrieve import BM25Retriever

    docs = load_documents(str(REPO_ROOT / "data" / "corpus"))
    chunks = chunk_documents(docs)
    retriever = BM25Retriever(chunks)

    results = retriever.search("accumulator pre-charge pressure", k=3)
    assert len(results) == 3
    assert any("accumulator" in r.page_content.lower() for r in results)

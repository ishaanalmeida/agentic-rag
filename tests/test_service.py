"""FastAPI service tests — no API key needed."""


def test_health():
    from agentic_rag.service import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_ask_validation():
    from agentic_rag.service import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    r = client.post("/ask", json={})
    assert r.status_code == 422


def test_confidence_heuristic():
    from agentic_rag.service import _estimate_confidence
    assert _estimate_confidence("I cannot answer this", []) == "low"
    assert _estimate_confidence("The pressure is 280 bar", ["ctx1", "ctx2"]) == "high"
    assert _estimate_confidence("The pressure is 280 bar", ["ctx1"]) == "medium"
    assert _estimate_confidence("The answer", []) == "low"

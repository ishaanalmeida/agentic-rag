FROM python:3.10-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir . 2>/dev/null; exit 0
# ponytail: two-step install — copy source after deps for layer caching
COPY src/ src/
COPY data/corpus/ data/corpus/
COPY data/gold_set.json data/gold_set.json
RUN pip install --no-cache-dir .

# Build the Chroma vector store at image build time
RUN python -c "from agentic_rag.ingest import build_vector_store; build_vector_store()"

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "agentic_rag.service:app", "--host", "0.0.0.0", "--port", "8000"]

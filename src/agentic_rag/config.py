from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Generation via OpenAI. Judge via Anthropic Claude Haiku (different family).
    openai_api_key: str = ""
    google_api_key: str = ""
    anthropic_api_key: str = ""
    openrouter_api_key: str = ""

    google_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"

    # Embeddings are local ONNX MiniLM-L6-v2 (see ingest.LocalEmbeddings).
    generation_model: str = "gpt-4o-mini"              # OpenAI
    eval_model: str = "claude-haiku-4-5-20251001"      # Anthropic — different family from generator

    chroma_persist_dir: str = "data/chroma"
    corpus_dir: str = "data/corpus"
    gold_set_path: str = "data/gold_set.json"
    results_dir: str = "data/results"

    chunk_size: int = 500
    chunk_overlap: int = 50
    retrieval_k: int = 5

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()

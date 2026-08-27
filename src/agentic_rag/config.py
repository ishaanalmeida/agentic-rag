from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str = ""
    openai_api_key: str = ""

    embedding_model: str = "text-embedding-3-small"
    generation_model: str = "claude-sonnet-4-20250514"
    eval_model: str = "gpt-4o-mini"

    chroma_persist_dir: str = "data/chroma"
    corpus_dir: str = "data/corpus"
    gold_set_path: str = "data/gold_set.json"
    results_dir: str = "data/results"

    chunk_size: int = 500
    chunk_overlap: int = 50
    retrieval_k: int = 5

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

"""Load, chunk, embed, and store documents in ChromaDB."""
from __future__ import annotations

from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from .config import settings


class LocalEmbeddings(Embeddings):
    """Wraps ChromaDB's built-in ONNX MiniLM-L6-v2 model — no API key needed."""

    def __init__(self):
        from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
        self._ef = ONNXMiniLM_L6_V2()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [e.tolist() for e in self._ef(texts)]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


def load_documents(corpus_dir: str | None = None) -> list:
    loader = DirectoryLoader(
        corpus_dir or settings.corpus_dir,
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    return loader.load()


def chunk_documents(docs, chunk_size: int | None = None, chunk_overlap: int | None = None):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size or settings.chunk_size,
        chunk_overlap=chunk_overlap or settings.chunk_overlap,
    )
    return splitter.split_documents(docs)


def get_embeddings():
    return LocalEmbeddings()


def build_vector_store(chunks=None, persist_dir: str | None = None):
    if chunks is None:
        docs = load_documents()
        chunks = chunk_documents(docs)

    embeddings = get_embeddings()
    persist = persist_dir or settings.chroma_persist_dir
    Path(persist).mkdir(parents=True, exist_ok=True)

    return Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist,
    )


def load_vector_store(persist_dir: str | None = None):
    return Chroma(
        persist_directory=persist_dir or settings.chroma_persist_dir,
        embedding_function=get_embeddings(),
    )


if __name__ == "__main__":
    docs = load_documents()
    print(f"Loaded {len(docs)} documents")
    chunks = chunk_documents(docs)
    print(f"Created {len(chunks)} chunks (size={settings.chunk_size}, overlap={settings.chunk_overlap})")
    vs = build_vector_store(chunks)
    print(f"Stored {vs._collection.count()} vectors in {settings.chroma_persist_dir}")

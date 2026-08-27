"""Generate answers from retrieved context using Claude."""
from __future__ import annotations

from langchain_anthropic import ChatAnthropic
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate

from .config import settings

ANSWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a technical documentation assistant. Answer the question "
     "using ONLY the provided context. If the context does not contain "
     "enough information to answer, say \"I cannot answer this based on "
     "the available documentation.\" Be precise and cite specific values, "
     "procedures, or specifications when available."),
    ("human", "Context:\n{context}\n\nQuestion: {question}"),
])


def get_llm():
    return ChatAnthropic(
        model=settings.generation_model,
        anthropic_api_key=settings.anthropic_api_key,
        max_tokens=1024,
    )


def format_context(docs: list[Document]) -> str:
    parts = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "unknown")
        parts.append(f"[Source {i}: {source}]\n{doc.page_content}")
    return "\n\n".join(parts)


def generate_answer(question: str, docs: list[Document], llm=None) -> str:
    if llm is None:
        llm = get_llm()
    context = format_context(docs)
    chain = ANSWER_PROMPT | llm
    response = chain.invoke({"context": context, "question": question})
    return response.content

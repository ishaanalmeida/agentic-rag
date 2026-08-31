"""LangGraph agent with multi-step retrieval and structured fault-code lookup."""
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from .config import settings
from .generate import format_context
from .ingest import load_vector_store
from .retrieve import BM25Retriever, vector_search

FAULT_CODES = {
    "E-101": {"name": "Over-pressure", "severity": "critical",
              "description": "System pressure exceeded 520 bar limit",
              "action": "Check relief valve setting (520 bar), inspect proportional valve for sticking"},
    "E-102": {"name": "Low oil level", "severity": "critical",
              "description": "Reservoir oil level below minimum",
              "action": "Check sight glass, inspect for external leaks, check cylinder rod seals"},
    "E-103": {"name": "Over-temperature", "severity": "warning",
              "description": "Oil temperature exceeded 65°C",
              "action": "Check cooler fan operation, inspect oil cooler for blockage, verify ambient temperature within spec"},
    "E-104": {"name": "Pump failure", "severity": "critical",
              "description": "Motor running but no pressure build-up",
              "action": "Check coupling integrity, inspect pump shaft key, verify suction strainer is clear"},
    "E-201": {"name": "Filter bypass", "severity": "warning",
              "description": "Return filter differential pressure exceeded 3.5 bar",
              "action": "Replace filter element (P/N HF-2240)"},
    "E-202": {"name": "Accumulator fault", "severity": "critical",
              "description": "Accumulator pre-charge below 30 bar",
              "action": "Check for bladder rupture, recharge with nitrogen to 35 bar"},
    "E-301": {"name": "Motor overload", "severity": "critical",
              "description": "Motor current exceeded thermal overload setting",
              "action": "Check motor bearings, inspect for cavitation, verify oil viscosity"},
    "E-302": {"name": "Phase failure", "severity": "critical",
              "description": "Three-phase supply interrupted",
              "action": "Check incoming supply, inspect main contactor, verify phase rotation"},
    "W-101": {"name": "Oil aging warning", "severity": "info",
              "description": "Oil particle count indicates degradation",
              "action": "Schedule oil change, take oil sample for laboratory analysis"},
    "W-102": {"name": "Maintenance due", "severity": "info",
              "description": "Hours-based maintenance reminder",
              "action": "Check scheduled maintenance table for due items"},
}

_vectorstore = None
_bm25 = None


def _init_stores():
    global _vectorstore, _bm25
    if _vectorstore is None:
        _vectorstore = load_vector_store()
    if _bm25 is None:
        _bm25 = BM25Retriever()


@tool
def search_documentation(query: str) -> str:
    """Search the technical documentation using semantic similarity.
    Best for conceptual questions, procedures, and general information."""
    _init_stores()
    docs = vector_search(query, k=5, vectorstore=_vectorstore)
    return format_context(docs)


@tool
def keyword_search(query: str) -> str:
    """Search documentation using keyword matching.
    Best for exact terms, part numbers, specific values, and model numbers."""
    _init_stores()
    docs = _bm25.search(query, k=5)
    return format_context(docs)


@tool
def lookup_fault_code(code: str) -> str:
    """Look up a specific fault or warning code (e.g. 'E-101', 'W-101').
    Returns structured information: name, severity, description, and required action."""
    code = code.upper().strip()
    if code in FAULT_CODES:
        info = FAULT_CODES[code]
        return (f"Code: {code}\nName: {info['name']}\nSeverity: {info['severity']}\n"
                f"Description: {info['description']}\nRequired Action: {info['action']}")

    for key, info in FAULT_CODES.items():
        if code in key or code.lower() in info["name"].lower():
            return (f"Code: {key}\nName: {info['name']}\nSeverity: {info['severity']}\n"
                    f"Description: {info['description']}\nRequired Action: {info['action']}")

    return f"Fault code '{code}' not found. Available codes: {', '.join(sorted(FAULT_CODES))}"


SYSTEM_PROMPT = (
    "You are a technical documentation assistant for the HPU-500 Hydraulic Power Unit.\n\n"
    "You have three tools:\n"
    "- search_documentation: semantic search for concepts, procedures, and general info\n"
    "- keyword_search: keyword matching for exact values, part numbers, and specific terms\n"
    "- lookup_fault_code: structured lookup for fault/warning codes (E-xxx, W-xxx)\n\n"
    "Strategy:\n"
    "1. Identify what type of information the question needs\n"
    "2. Choose the right tool — use lookup_fault_code for fault codes, "
    "keyword_search for specific values, search_documentation for procedures\n"
    "3. If the first search is insufficient, rephrase and try again or use a different tool\n"
    "4. Answer ONLY based on what the tools return. If the information isn't found, say so.\n\n"
    "Be precise. Cite specific values, part numbers, and procedures."
)


def create_rag_agent():
    llm = ChatOpenAI(
        model=settings.generation_model,
        api_key=settings.openai_api_key,
        max_tokens=2048,
    )
    return create_react_agent(
        llm,
        tools=[search_documentation, keyword_search, lookup_fault_code],
    )


def agent_answer(question: str, agent=None, return_contexts: bool = False):
    if agent is None:
        agent = create_rag_agent()
    result = agent.invoke(
        {"messages": [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=question),
        ]},
        # ponytail: 12 recursion steps = 6 tool round-trips, raise if agent loops need more
        config={"recursion_limit": 12},
    )
    answer = result["messages"][-1].content
    if not return_contexts:
        return answer
    from langchain_core.messages import ToolMessage
    contexts = [m.content for m in result["messages"] if isinstance(m, ToolMessage)]
    return answer, contexts


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "What should I check when fault code E-103 appears?"
    print(f"Q: {q}\n")
    print(agent_answer(q))

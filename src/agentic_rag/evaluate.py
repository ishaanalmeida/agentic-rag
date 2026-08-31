"""Evaluation harness: run pipeline against gold set, score with Ragas, report with uncertainty."""
from __future__ import annotations

import json
import math
import statistics
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

from langchain_core.documents import Document

from .config import settings


@dataclass
class GoldQuestion:
    id: str
    question: str
    reference_answer: str
    source_document: str
    source_passage: str
    question_type: str


@dataclass
class PipelineResult:
    question_id: str
    question: str
    retrieved_contexts: list[str]
    retrieved_sources: list[str]
    generated_answer: str
    reference_answer: str
    question_type: str
    latency_seconds: float


@dataclass
class EvalRun:
    run_id: str
    pipeline_name: str
    timestamp: str
    results: list[PipelineResult]
    scores: dict
    config: dict


def load_gold_set(path: str | None = None) -> list[GoldQuestion]:
    path = path or settings.gold_set_path
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return [GoldQuestion(**q) for q in data["questions"]]


def run_pipeline(
    gold_set: list[GoldQuestion],
    retrieve_fn: Callable[[str], list[Document]],
    generate_fn: Callable[[str, list[Document]], str],
) -> list[PipelineResult]:
    results = []
    for i, q in enumerate(gold_set, 1):
        print(f"  [{i}/{len(gold_set)}] {q.id}: {q.question[:60]}...")
        start = time.time()
        docs = retrieve_fn(q.question)
        answer = generate_fn(q.question, docs)
        elapsed = time.time() - start

        results.append(PipelineResult(
            question_id=q.id,
            question=q.question,
            retrieved_contexts=[d.page_content for d in docs],
            retrieved_sources=[d.metadata.get("source", "") for d in docs],
            generated_answer=answer,
            reference_answer=q.reference_answer,
            question_type=q.question_type,
            latency_seconds=round(elapsed, 2),
        ))
    return results


def score_with_ragas(results: list[PipelineResult]) -> list[dict]:
    """Score each result using Ragas metrics. Returns per-question score dicts."""
    from langchain_openai import ChatOpenAI
    from ragas import evaluate
    from ragas.dataset_schema import EvaluationDataset, SingleTurnSample
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from ragas.llms import LangchainLLMWrapper
    from ragas.metrics import (
        AnswerCorrectness,
        ContextPrecision,
        ContextRecall,
        Faithfulness,
    )
    from ragas.run_config import RunConfig

    from .ingest import LocalEmbeddings

    samples = [
        SingleTurnSample(
            user_input=r.question,
            response=r.generated_answer,
            reference=r.reference_answer,
            retrieved_contexts=r.retrieved_contexts,
        )
        for r in results
    ]
    dataset = EvaluationDataset(samples=samples)

    from langchain_anthropic import ChatAnthropic

    eval_llm = LangchainLLMWrapper(ChatAnthropic(
        model=settings.eval_model,
        api_key=settings.anthropic_api_key,
    ))
    eval_emb = LangchainEmbeddingsWrapper(LocalEmbeddings())

    # ponytail: max_workers=4, Anthropic handles concurrency well
    run_config = RunConfig(max_workers=4, timeout=120, max_retries=5)
    score_result = evaluate(
        dataset=dataset,
        metrics=[
            ContextPrecision(llm=eval_llm),
            ContextRecall(llm=eval_llm),
            Faithfulness(llm=eval_llm),
            AnswerCorrectness(llm=eval_llm, embeddings=eval_emb),
        ],
        run_config=run_config,
    )
    return score_result.to_pandas().to_dict("records")


def compute_statistics(
    per_question_scores: list[dict], results: list[PipelineResult]
) -> dict:
    """Mean, std, 95% CI, and per-type breakdown for each metric."""
    metric_names = [
        "context_precision", "context_recall", "faithfulness", "answer_correctness",
    ]
    stats = {}

    for metric in metric_names:
        values = [
            s[metric] for s in per_question_scores
            if s.get(metric) is not None and not math.isnan(s[metric])
        ]
        if not values:
            continue

        n = len(values)
        mean = statistics.mean(values)
        std = statistics.stdev(values) if n > 1 else 0.0
        ci_half = 1.96 * std / math.sqrt(n) if n > 1 else 0.0

        by_type: dict[str, list[float]] = {}
        for score, result in zip(per_question_scores, results):
            val = score.get(metric)
            if val is not None and not math.isnan(val):
                by_type.setdefault(result.question_type, []).append(val)

        stats[metric] = {
            "mean": round(mean, 4),
            "std": round(std, 4),
            "ci_95_lower": round(mean - ci_half, 4),
            "ci_95_upper": round(mean + ci_half, 4),
            "n": n,
            "by_type": {
                t: {"mean": round(statistics.mean(v), 4), "n": len(v)}
                for t, v in by_type.items()
            },
        }

    latencies = [r.latency_seconds for r in results]
    idx_p95 = min(int(0.95 * len(latencies)), len(latencies) - 1)
    stats["latency_seconds"] = {
        "mean": round(statistics.mean(latencies), 2),
        "median": round(statistics.median(latencies), 2),
        "p95": round(sorted(latencies)[idx_p95], 2),
    }

    return stats


def save_run(run: EvalRun, results_dir: str | None = None) -> Path:
    out = Path(results_dir or settings.results_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{run.run_id}.json"

    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "run_id": run.run_id,
                "pipeline_name": run.pipeline_name,
                "timestamp": run.timestamp,
                "config": run.config,
                "scores": run.scores,
                "results": [asdict(r) for r in run.results],
            },
            f,
            indent=2,
            default=str,
        )
    return path


def print_summary(run: EvalRun):
    print(f"\n{'=' * 60}")
    print(f"  {run.pipeline_name}")
    print(f"{'=' * 60}")

    for metric, s in run.scores.items():
        if metric == "latency_seconds":
            print(f"\n  Latency: mean={s['mean']}s  median={s['median']}s  p95={s['p95']}s")
            continue
        print(
            f"\n  {metric}:\n"
            f"    mean={s['mean']:.4f} ± {s['std']:.4f}  "
            f"95% CI [{s['ci_95_lower']:.4f}, {s['ci_95_upper']:.4f}]  n={s['n']}"
        )
        for qtype, ts in s.get("by_type", {}).items():
            print(f"      {qtype}: {ts['mean']:.4f} (n={ts['n']})")


def run_evaluation(
    pipeline_name: str,
    retrieve_fn: Callable[[str], list[Document]],
    generate_fn: Callable[[str, list[Document]], str],
    gold_set: list[GoldQuestion] | None = None,
    config: dict | None = None,
) -> EvalRun:
    """Full evaluation: run pipeline → score → compute stats → save."""
    if gold_set is None:
        gold_set = load_gold_set()

    print(f"\nRunning '{pipeline_name}' on {len(gold_set)} questions...")
    results = run_pipeline(gold_set, retrieve_fn, generate_fn)

    print("Scoring with Ragas...")
    per_question = score_with_ragas(results)

    scores = compute_statistics(per_question, results)

    run = EvalRun(
        run_id=f"{pipeline_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        pipeline_name=pipeline_name,
        timestamp=datetime.now().isoformat(),
        results=results,
        scores=scores,
        config=config or {},
    )

    path = save_run(run)
    print(f"Saved to {path}")
    print_summary(run)
    return run


def compare_runs(*run_paths: str):
    """Load saved runs and print a side-by-side comparison table."""
    runs = []
    for p in run_paths:
        with open(p, encoding="utf-8") as f:
            runs.append(json.load(f))

    metrics = ["context_precision", "context_recall", "faithfulness", "answer_correctness"]
    header = "metric".ljust(25) + "".join(r["pipeline_name"].center(30) for r in runs)
    print(f"\n{header}")
    print("-" * len(header))

    for m in metrics:
        row = m.ljust(25)
        for r in runs:
            s = r["scores"].get(m, {})
            if s:
                row += f"{s['mean']:.4f} ± {s['std']:.4f}".center(30)
            else:
                row += "N/A".center(30)
        print(row)

    row = "latency (mean, s)".ljust(25)
    for r in runs:
        lat = r["scores"].get("latency_seconds", {})
        row += f"{lat.get('mean', 'N/A')}".center(30)
    print(row)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run evaluation pipelines")
    parser.add_argument(
        "--pipeline",
        choices=["vector", "bm25", "hybrid", "agent", "all"],
        default="all",
    )
    parser.add_argument("--compare", nargs="+", help="Paths to saved runs to compare")
    args = parser.parse_args()

    if args.compare:
        compare_runs(*args.compare)
        raise SystemExit(0)

    from .generate import generate_answer, get_llm
    from .retrieve import BM25Retriever, hybrid_search, vector_search

    gold = load_gold_set()
    llm = get_llm()
    gen = lambda q, docs: generate_answer(q, docs, llm)  # noqa: E731
    pipelines = args.pipeline

    if pipelines in ("vector", "all"):
        run_evaluation("vector_baseline", vector_search, gen, gold,
                       config={"retrieval": "vector", "k": settings.retrieval_k})

    if pipelines in ("bm25", "all"):
        bm25 = BM25Retriever()
        run_evaluation("bm25_baseline", bm25.search, gen, gold,
                       config={"retrieval": "bm25", "k": settings.retrieval_k})

    if pipelines in ("hybrid", "all"):
        run_evaluation("hybrid", hybrid_search, gen, gold,
                       config={"retrieval": "hybrid_rrf", "k": settings.retrieval_k})

    if pipelines in ("agent", "all"):
        from .agent import agent_answer

        def agent_retrieve(q):
            return []  # mutable list — agent_gen populates it

        def agent_gen(q, docs):
            answer, contexts = agent_answer(q, return_contexts=True)
            docs.extend([Document(page_content=c) for c in contexts])
            return answer

        run_evaluation("agent", agent_retrieve, agent_gen, gold,
                       config={"retrieval": "agent_managed", "framework": "langgraph"})

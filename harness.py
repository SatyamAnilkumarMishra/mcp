"""Synchronous adapter exposing llm_eval_harness operations to the MCP server."""

import asyncio
import glob
import itertools
import os
import sys
import time

_HARNESS_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "llm_eval_harness")
if _HARNESS_ROOT not in sys.path:
    sys.path.insert(0, _HARNESS_ROOT)

try:
    from llm_eval_harness.config.settings import settings
    from llm_eval_harness.core.runner import EvaluationRunner
    from llm_eval_harness.dataset.loader import DatasetLoader
    from llm_eval_harness.evaluators.exact_match import ExactMatchEvaluator
    from llm_eval_harness.evaluators.keyword_match import KeywordMatchEvaluator
    from llm_eval_harness.evaluators.llm_judge import LLMJudgeEvaluator
    from llm_eval_harness.evaluators.rubric import RubricEvaluator
    from llm_eval_harness.target.factory import get_model_target
    from llm_eval_harness.target.providers import GeminiTarget
except ImportError:
    from config.settings import settings
    from core.runner import EvaluationRunner
    from dataset.loader import DatasetLoader
    from evaluators.exact_match import ExactMatchEvaluator
    from evaluators.keyword_match import KeywordMatchEvaluator
    from evaluators.llm_judge import LLMJudgeEvaluator
    from evaluators.rubric import RubricEvaluator
    from target.factory import get_model_target
    from target.providers import GeminiTarget

MODEL_ALIASES = {
    "gemini-flash-latest": "gemini-3.6-flash",
    "gemini-flash": "gemini-3.6-flash",
    "gemini-2.5-flash": "gemini-3.6-flash",
}

_run_counter = itertools.count(1)
_runs: dict = {}


def _build_evaluators() -> dict:
    evals = {
        "exact_match": ExactMatchEvaluator(),
        "keyword_match": KeywordMatchEvaluator(
            keywords=["correct", "answer", "yes", "no"],
            match_all=False,
        ),
        "rubric": RubricEvaluator(
            criteria=[
                {
                    "name": "has_substance",
                    "weight": 1.0,
                    "check": lambda p, r: len(p.split()) >= 3,
                }
            ]
        ),
    }

    if settings.gemini_api_key:
        judge_target = GeminiTarget(
            model_name=settings.gemini_judge_model,
            api_key=settings.gemini_api_key,
        )
        evals["llm_judge"] = LLMJudgeEvaluator(judge_target=judge_target, threshold=0.7)

    return evals


def _resolve_dataset_path(dataset: str) -> str:
    if os.path.exists(dataset):
        return os.path.abspath(dataset)

    candidate = os.path.join(_HARNESS_ROOT, "dataset", dataset)
    if os.path.exists(candidate):
        return os.path.abspath(candidate)

    raise ValueError(f"Dataset not found: {dataset}")


def list_datasets() -> list[dict]:
    """List JSON datasets in the harness dataset directory with sample counts."""
    dataset_dir = os.path.join(_HARNESS_ROOT, "dataset")
    out = []

    for path in sorted(glob.glob(os.path.join(dataset_dir, "*.json"))):
        name = os.path.basename(path)
        try:
            samples = DatasetLoader.from_json(path)
            out.append({"dataset": name, "num_samples": len(samples)})
        except Exception as e:
            out.append({"dataset": name, "error": str(e)})

    return out


def run_eval(
    dataset: str,
    model: str,
    provider: str = "gemini",
    system_prompt: str | None = None,
    max_concurrent: int | None = None,
) -> dict:
    """Run an evaluation dataset against a model and store the results in memory."""
    model = MODEL_ALIASES.get(model, model)
    dataset_path = _resolve_dataset_path(dataset)
    samples = DatasetLoader.from_json(dataset_path)
    target = get_model_target(provider, model)
    evaluators = _build_evaluators()
    concurrency = max_concurrent if max_concurrent is not None else settings.max_concurrent
    runner = EvaluationRunner(target, max_concurrent=concurrency)

    try:
        results = asyncio.run(runner.run(samples, evaluators, system_prompt))
        run_id = f"run-{next(_run_counter)}"
        summary = runner.metrics.summary()

        _runs[run_id] = {
            "run_id": run_id,
            "dataset": os.path.basename(dataset_path),
            "provider": provider,
            "model": model,
            "timestamp": time.time(),
            "summary": summary,
            "results": results,
        }

        return {"run_id": run_id, "summary": summary}
    finally:
        try:
            runner.recorder.close()
        except Exception:
            pass


def get_results(run_id: str, detail: bool = False) -> dict:
    """Retrieve summary and optional per-sample results for a completed run."""
    if run_id not in _runs:
        raise ValueError(f"Unknown run_id: {run_id}")

    run = _runs[run_id]
    out = {
        "run_id": run_id,
        "dataset": run["dataset"],
        "provider": run["provider"],
        "model": run["model"],
        "summary": run["summary"],
    }
    if detail:
        out["results"] = run["results"]
    return out


def list_run_history() -> list[dict]:
    """List all evaluation runs completed in the current session."""
    return [
        {
            "run_id": r["run_id"],
            "dataset": r["dataset"],
            "provider": r["provider"],
            "model": r["model"],
            "pass_rate": r["summary"]["pass_rate"],
        }
        for r in _runs.values()
    ]

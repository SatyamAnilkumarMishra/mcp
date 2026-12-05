"""Aggregates per-sample evaluation results into run-level metrics."""

from statistics import mean
from typing import Any, Dict, List


class MetricsTracker:
    def __init__(self):
        self.results: List[Dict[str, Any]] = []

    def add(self, result: Dict[str, Any]) -> None:
        self.results.append(result)

    @property
    def pass_rate(self) -> float:
        if not self.results:
            return 0.0
        return sum(1 for r in self.results if r["passed"]) / len(self.results)

    @property
    def avg_score(self) -> float:
        if not self.results:
            return 0.0
        return mean(r["score"] for r in self.results)

    @property
    def avg_latency_ms(self) -> float:
        if not self.results:
            return 0.0
        return mean(r["latency_ms"] for r in self.results)

    @property
    def total_tokens(self) -> Dict[str, int]:
        prompt = 0
        completion = 0
        for r in self.results:
            usage = r.get("usage")
            if isinstance(usage, dict):
                prompt += usage.get("prompt_tokens") or 0
                completion += usage.get("completion_tokens") or 0
        return {"prompt": prompt, "completion": completion}

    def summary(self) -> Dict[str, Any]:
        total = len(self.results)
        passed = sum(1 for r in self.results if r["passed"])
        return {
            "total_samples": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": self.pass_rate,
            "avg_score": self.avg_score,
            "avg_latency_ms": round(self.avg_latency_ms, 2),
            "total_tokens": self.total_tokens,
        }

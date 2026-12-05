"""Base evaluator interface and standardized evaluation result model."""

from abc import ABC, abstractmethod
from typing import Any, Dict
from pydantic import BaseModel, Field


class EvalResult(BaseModel):
    score: float
    passed: bool
    metadata: Dict[str, Any] = Field(default_factory=dict)
    reasoning: str = ""


class BaseEvaluator(ABC):
    name: str = "base"

    @abstractmethod
    def evaluate(self, prediction: str, reference: str, **kwargs) -> EvalResult:
        pass

    async def aevaluate(self, prediction: str, reference: str, **kwargs) -> EvalResult:
        return self.evaluate(prediction, reference, **kwargs)

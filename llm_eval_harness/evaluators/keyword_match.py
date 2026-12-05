import re
from typing import List, Union
from evaluators.base import BaseEvaluator, EvalResult


class KeywordMatchEvaluator(BaseEvaluator):
    name = "keyword_match"

    def __init__(
        self,
        keywords: Union[List[str], str],
        match_all: bool = False,
        use_regex: bool = False,
    ):
        self.keywords = [keywords] if isinstance(keywords, str) else keywords
        self.match_all = match_all
        self.use_regex = use_regex

    def evaluate(self, prediction: str, reference: str, **kwargs) -> EvalResult:
        matches = 0
        details = []

        for kw in self.keywords:
            if self.use_regex:
                found = bool(re.search(kw, prediction, re.IGNORECASE))
            else:
                found = kw.lower() in prediction.lower()

            if found:
                matches += 1
            details.append(f"{kw}: {'found' if found else 'missing'}")

        passed = matches == len(self.keywords) if self.match_all else matches > 0
        score = matches / len(self.keywords) if self.keywords else 0.0

        return EvalResult(
            score=score,
            passed=passed,
            reasoning="; ".join(details),
        )

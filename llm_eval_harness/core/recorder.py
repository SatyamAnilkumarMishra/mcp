"""Incremental JSONL persistence for evaluation results."""

import json
import os
from datetime import datetime
from typing import Any, Dict, List

_HARNESS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DEFAULT_OUTPUT_DIR = os.path.join(_HARNESS_ROOT, "reports", "results")


class ResultRecorder:
    def __init__(self, output_dir: str = _DEFAULT_OUTPUT_DIR, run_id: str = None):
        if not os.path.isabs(output_dir):
            output_dir = os.path.join(_HARNESS_ROOT, output_dir)

        self.output_dir = os.path.abspath(output_dir)
        os.makedirs(self.output_dir, exist_ok=True)

        self.run_id = run_id or datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        self.path = os.path.join(self.output_dir, f"run_{self.run_id}.jsonl")
        self._file = open(self.path, "a", encoding="utf-8", buffering=1)
        self.buffer: List[Dict[str, Any]] = []

    def save(self, result: Dict[str, Any]) -> None:
        self.buffer.append(result)
        self._file.write(json.dumps(result, ensure_ascii=False) + "\n")
        self._file.flush()

    def flush(self) -> str:
        self._file.flush()
        return self.path

    def close(self) -> None:
        if not self._file.closed:
            self._file.flush()
            self._file.close()

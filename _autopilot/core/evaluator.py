"""Evaluator: фасад для evaluate_rules (оценка использования правил)."""

import sys
from pathlib import Path

_PARENT = Path(__file__).resolve().parent.parent
if str(_PARENT) not in sys.path:
    sys.path.insert(0, str(_PARENT))

from evaluate_rules import evaluate, main  # noqa: E402

__all__ = ["evaluate", "main"]

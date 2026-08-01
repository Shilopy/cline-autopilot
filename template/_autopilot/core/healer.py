"""Healer: фасад для auto_heal (автоисправление ошибок)."""

import sys
from pathlib import Path

_PARENT = Path(__file__).resolve().parent.parent
if str(_PARENT) not in sys.path:
    sys.path.insert(0, str(_PARENT))

from auto_heal import heal, main  # noqa: E402

__all__ = ["heal", "main"]

"""Skills: фасад для discover_rules (поиск новых правил на GitHub)."""

import sys
from pathlib import Path

_PARENT = Path(__file__).resolve().parent.parent
if str(_PARENT) not in sys.path:
    sys.path.insert(0, str(_PARENT))

from discover_rules import discover, main  # noqa: E402

__all__ = ["discover", "main"]

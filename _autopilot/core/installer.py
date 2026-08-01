"""Installer: фасад для onboard_rules (интеграция правил)."""

import sys
from pathlib import Path

_PARENT = Path(__file__).resolve().parent.parent
if str(_PARENT) not in sys.path:
    sys.path.insert(0, str(_PARENT))

from onboard_rules import onboard_rules, run_index_and_validate, main  # noqa: E402

__all__ = ["onboard_rules", "run_index_and_validate", "main"]

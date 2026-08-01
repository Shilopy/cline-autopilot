"""Reminder: напоминание о проверке правил раз в 5 дней.

Хранит метку последней проверки в файле .autopilot_last_check в корне проекта.
"""

import datetime as _dt
from pathlib import Path

_CHECK_INTERVAL_DAYS = 5
_MARKER_FILE = ".autopilot_last_check"


def _marker_path(project_dir: Path) -> Path:
    return project_dir / _MARKER_FILE


def should_remind(project_dir: Path, interval_days: int = _CHECK_INTERVAL_DAYS) -> bool:
    """Возвращает True, если с последней проверки прошло больше interval_days."""
    marker = _marker_path(project_dir)
    if not marker.exists():
        return True
    try:
        last = _dt.datetime.fromisoformat(marker.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return True
    return (_dt.datetime.now() - last).days > interval_days


def mark_checked(project_dir: Path) -> None:
    """Записывает текущую метку времени проверки."""
    _marker_path(project_dir).write_text(
        _dt.datetime.now().isoformat(), encoding="utf-8"
    )


def reminder_message(project_dir: Path) -> str | None:
    """Возвращает текст напоминания или None, если проверка не требуется."""
    if should_remind(project_dir):
        return (
            "Проверка правил не выполнялась 5+ дней. "
            "Запустить `python _autopilot/start.py`?"
        )
    return None


__all__ = ["should_remind", "mark_checked", "reminder_message"]

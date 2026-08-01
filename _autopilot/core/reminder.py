"""Reminder: генератор шпаргалки NAPOMINALKA.md и напоминание о проверке.

Генерирует короткую инструкцию «Как работать с проектом» и хранит метку
последней проверки правил в файле .autopilot_last_check.
"""

import datetime as _dt
from pathlib import Path
from typing import Any, cast


_CHECK_INTERVAL_DAYS = 5
_MARKER_FILE = ".autopilot_last_check"
_NAPOMINALKA_FILE = "NAPOMINALKA.md"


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


def generate_napominalka(project_dir: Path, stack: dict[str, object] | None = None) -> Path:
    """Генерирует NAPOMINALKA.md — шпаргалку «Как работать с проектом».

    Возвращает путь к созданному файлу.
    """
    project_name = project_dir.name
    stack = stack or {}
    raw_langs = stack.get("languages", [])
    raw_frameworks = stack.get("frameworks", [])
    lang_list: list[str] = cast(list[str], raw_langs) if isinstance(raw_langs, list) else []
    framework_list: list[str] = cast(list[str], raw_frameworks) if isinstance(raw_frameworks, list) else []
    languages = ", ".join(lang_list) if lang_list else "не определены"
    frameworks = ", ".join(framework_list) if framework_list else "нет"





    version = _read_version(project_dir)
    today = _dt.date.today().isoformat()

    lines = [
        f"# NAPOMINALKA — Как работать с проектом {project_name}",
        "",
        f"- **Стек:** {languages}" + (f" / {frameworks}" if frameworks != "нет" else ""),
        f"- **Версия автопилота:** {version}",
        f"- **Дата установки:** {today}",
        "",
        "## Как запустить проект",
        "```bash",
        "python _autopilot/start.py --auto",
        "```",
        "",
        "## Как сохранить версию",
        "```bash",
        "git add -A",
        'git commit -m "feat: update project"',
        "```",
        "",
        "## Как откатиться",
        "```bash",
        "git log --oneline",
        "git checkout <commit-hash>",
        "```",
        "",
        "## Как обновить индекс правил",
        "```bash",
        "python _autopilot/start.py --skip-init --skip-discover --skip-evaluate",
        "```",
        "",
        "## Какие правила применены",
        "Смотрите `RULES_INDEX.md` в корне проекта.",
        "",
        "## Полезные команды",
        "- `python _autopilot/start.py --auto` — полный цикл без вопросов",
        "- `python _autopilot/start.py --skip-discover` — без поиска скилов в сети",
        "- `python _autopilot/start.py --skip-evaluate` — без оценки использования",
        "",
    ]
    target = project_dir / _NAPOMINALKA_FILE
    target.write_text("\n".join(lines), encoding="utf-8")
    return target


def _read_version(project_dir: Path) -> str:
    version_file = project_dir / "VERSION"
    if version_file.exists():
        try:
            return version_file.read_text(encoding="utf-8").strip() or "не указана"
        except OSError:
            return "не указана"
    return "не указана"


__all__ = [
    "should_remind",
    "mark_checked",
    "reminder_message",
    "generate_napominalka",
]

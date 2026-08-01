#!/usr/bin/env python3
"""AutoPilot: полный цикл управления .clinerules.

Запуск: python _autopilot/start.py [--auto] [--skip-init] [--skip-discover]
        [--skip-evaluate] [--project-dir PATH]

Шаги:
[1/7] Инициализация проекта
[2/7] Сканирование проекта
[3/7] Discovery — поиск новых правил на GitHub
[4/7] Onboarding — интеграция правил
[5/7] Генерация RULES_INDEX.md
[6/7] Валидация + автоисправление
[7/7] Оценка использования правил
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

# Импортируем модули ядра
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import reminder  # noqa: E402
from core.scanner import detect_stack  # noqa: E402
from core.skills import discover  # noqa: E402
from core.installer import onboard_rules  # noqa: E402

from core.healer import heal  # noqa: E402
from core.evaluator import evaluate  # noqa: E402

PROJECT_DIR = Path(__file__).resolve().parent.parent


def get_project_info(project_dir: Path) -> dict:
    """Собирает информацию о проекте, определяя стек через scanner."""
    stack = detect_stack(project_dir)
    return {
        "name": project_dir.name,
        "path": str(project_dir),
        "stack": stack,
        "has_clinerules": (project_dir / ".clinerules").exists(),
        "has_git": stack.get("has_git", False),
    }


def run_init_project(project_dir: Path) -> dict:
    """[1/7] Инициализация проекта."""
    from init_project import init_project
    return init_project(project_dir, auto=True)


def run_discover(project_dir: Path) -> list:
    """[3/7] Discovery — поиск новых правил."""
    return discover(project_dir)


def run_onboard(project_dir: Path, rules_file: Path) -> dict:
    """[4/7] Onboarding — интеграция правил."""
    rules = json.loads(rules_file.read_text(encoding="utf-8"))
    return onboard_rules(rules, project_dir)


def run_validate(project_dir: Path) -> dict:
    """[6/7] Валидация. Возвращает dict с ошибками/предупреждениями."""
    from core.validator import validate
    errors, warnings, issues = validate(project_dir)
    return {"ok": errors == 0, "errors": errors, "warnings": warnings, "issues": issues}



def run_auto_heal(project_dir: Path) -> dict:
    """[6/7] Автоисправление."""
    return heal(project_dir)


def run_evaluate(project_dir: Path) -> dict:
    """[7/7] Оценка использования правил."""
    return evaluate(project_dir)


def run_generate_index(project_dir: Path) -> dict:
    """[5/7] Генерация RULES_INDEX.md."""
    script = project_dir / "tools" / "generate_rules_index.py"
    if not script.exists():
        return {"ok": False, "error": f"Скрипт не найден: {script}"}
    result = subprocess.run(
        [sys.executable, str(script), "--project-dir", str(project_dir)],
        capture_output=True, text=True,
    )
    return {"ok": result.returncode == 0, "stdout": result.stdout, "stderr": result.stderr}


def main() -> int:
    parser = argparse.ArgumentParser(description="AutoPilot: управление .clinerules")
    parser.add_argument("--auto", action="store_true", help="Авто-режим (без вопросов)")
    parser.add_argument("--skip-init", action="store_true", help="Пропустить инициализацию")
    parser.add_argument("--skip-discover", action="store_true", help="Пропустить discovery")
    parser.add_argument("--skip-evaluate", action="store_true", help="Пропустить оценку")
    parser.add_argument("--project-dir", default=str(PROJECT_DIR), help="Путь к проекту")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()

    print("=" * 60)
    print("AutoPilot: полный цикл управления .clinerules")
    print("=" * 60)

    # [1/7] Инициализация
    if not args.skip_init:
        print("\n[1/7] Инициализация проекта")
        info = run_init_project(project_dir)
        print(f"  -> {info.get('status', 'OK')}")

    # [2/7] Сканирование
    print("\n[2/7] Сканирование проекта")
    info = get_project_info(project_dir)
    stack = info["stack"]
    print(f"  Языки: {', '.join(stack.get('languages', []) or ['не определены'])}")
    print(f"  Фреймворки: {', '.join(stack.get('frameworks', []) or ['нет'])}")
    print(f"  .clinerules: {'есть' if info['has_clinerules'] else 'нет'}")

    # [3/7] Discovery
    if not args.skip_discover:
        print("\n[3/7] Discovery — поиск новых правил на GitHub")
        try:
            found = run_discover(project_dir)
            print(f"  Найдено правил: {len(found)}")
        except Exception as e:  # noqa: BLE001
            print(f"  Discovery пропущен (ошибка): {e}")

    # [5/7] Генерация индекса
    print("\n[5/7] Генерация RULES_INDEX.md")
    idx = run_generate_index(project_dir)
    print(f"  -> {'OK' if idx.get('ok') else 'Ошибка: ' + idx.get('error', '')}")

    # [6/7] Валидация + автоисправление
    print("\n[6/7] Валидация + автоисправление")
    v = run_validate(project_dir)
    if not v.get("ok", True):
        print("  Найдены проблемы, запускаю автоисправление...")
        h = run_auto_heal(project_dir)
        print(f"  Исправлено: {h.get('fixed', 0)}")
    else:
        print("  Валидация: OK")

    # [7/7] Оценка
    if not args.skip_evaluate:
        print("\n[7/7] Оценка использования правил")
        try:
            ev = run_evaluate(project_dir)
            print(f"  Используется правил: {ev.get('used', 0)}")
        except Exception as e:  # noqa: BLE001
            print(f"  Оценка пропущена (ошибка): {e}")

    # Напоминание
    reminder.mark_checked(project_dir)

    print("\n" + "=" * 60)
    print("AutoPilot завершён.")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())

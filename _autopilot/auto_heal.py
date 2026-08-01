#!/usr/bin/env python3
"""Auto-heal: автоматическое исправление ошибок валидации .clinerules.

Алгоритм:
1. Запускает validate_rules.py
2. Если ошибки — исправляет автоматически:
   - Отсутствует секция -> добавляет заглушку "TODO"
   - Ссылка на несуществующий файл -> удаляет строку
   - Дубликат с base.md -> удаляет дубликат из правила
3. Перезапускает валидацию (макс 3 итерации)
4. Возвращает отчёт

Использование: python _autopilot/auto_heal.py [--project-dir PATH]
"""
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


def run_validate(project_dir: Path) -> tuple[int, str]:
    """Запускает validate_rules.py и возвращает (exit_code, output)."""
    validate_script = project_dir / "tools" / "validate_rules.py"
    if not validate_script.exists():
        return -1, "validate_rules.py not found"

    try:
        r = subprocess.run(
            [sys.executable, str(validate_script)],
            capture_output=True, text=True, timeout=30
        )
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        return -1, "timeout"


def fix_missing_section(filepath: Path, section: str) -> bool:
    """Добавляет недостающую секцию в файл."""
    content = filepath.read_text(encoding="utf-8")

    # Проверяем, что секции действительно нет
    if f"## {section}" in content:
        return False

    # Добавляем в конец файла
    template = {
        "Что": "TODO: опиши, о чём это правило",
        "Когда применять": "- TODO: добавь ситуации",
        "Когда НЕ применять": "- TODO: добавь исключения",
        "Почему": "TODO: объясни, зачем это нужно",
        "Пример": "```python\n# TODO: добавь пример\npass\n```",
        "Антипаттерн": "```python\n# TODO: добавь антипример\npass\n```",
    }

    text = template.get(section, "TODO")
    content += f"\n## {section}\n{text}\n"
    filepath.write_text(content, encoding="utf-8")
    return True


def fix_broken_link(filepath: Path, rules_dir: Path) -> bool:
    """Удаляет строки со ссылками на несуществующие файлы."""
    content = filepath.read_text(encoding="utf-8")
    lines = content.splitlines()
    changed = False

    new_lines = []
    for line in lines:
        # Ищем строки вида: - `core/something.md` — описание
        m = re.match(r'(-\s*`)([^`]+)(`.+)', line)
        if m:
            ref_path = rules_dir / m.group(2)
            if not ref_path.exists():
                changed = True
                continue  # пропускаем битую ссылку
        new_lines.append(line)

    if changed:
        filepath.write_text("\n".join(new_lines), encoding="utf-8")

    return changed


def fix_duplicate_ban(filepath: Path, base_content: str) -> bool:
    """Удаляет дубликаты абсолютных запретов из base.md."""
    content = filepath.read_text(encoding="utf-8")
    lines = content.splitlines()
    changed = False

    # Собираем запреты из base.md
    base_bans = set()
    for line in base_content.splitlines():
        stripped = line.strip()
        if stripped.startswith("- Никогда") or stripped.startswith("- Никогда"):
            base_bans.add(stripped)

    new_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped in base_bans:
            changed = True
            continue  # пропускаем дубликат
        new_lines.append(line)

    if changed:
        filepath.write_text("\n".join(new_lines), encoding="utf-8")

    return changed


def heal(project_dir: Path, max_iterations: int = 3) -> dict[str, Any]:
    """Запускает цикл автоисправления."""
    rules_dir = project_dir / ".clinerules"
    base_path = rules_dir / "base.md"
    base_content = base_path.read_text(encoding="utf-8") if base_path.exists() else ""

    report = {
        "iterations": [],
        "success": False,
        "final_output": "",
    }

    for iteration in range(1, max_iterations + 1):
        print(f"\n--- Итерация {iteration}/{max_iterations} ---")
        exit_code, output = run_validate(project_dir)

        iter_report = {
            "iteration": iteration,
            "exit_code": exit_code,
            "fixes": [],
        }

        if exit_code == 0:
            print("  Валидация пройдена!")
            report["success"] = True
            report["final_output"] = output
            report["iterations"].append(iter_report)
            break

        # Парсим ошибки из вывода
        fixes_made = 0

        # Ищем ошибки вида: "Отсутствует секция: ## Что"
        for m in re.finditer(r'Отсутствует секция:\s*##\s*(.+)', output):
            # Определяем, в каком файле ошибка
            # Ищем имя файла перед ошибкой
            lines = output.splitlines()
            filepath = None
            for i, line in enumerate(lines):
                if line.strip().endswith(".md") and "ОШИБКА" not in line:
                    # Это может быть имя файла
                    candidate = rules_dir / line.strip()
                    if candidate.exists():
                        filepath = candidate
                        break

            if filepath:
                section = m.group(1).strip()
                if fix_missing_section(filepath, section):
                    fixes_made += 1
                    iter_report["fixes"].append(f"Добавлена секция ## {section} в {filepath.name}")

        # Ищем ошибки вида: "Ссылка ведёт на несуществующий файл"
        for m in re.finditer(r'Ссылка ведёт на несуществующий файл:\s*(.+)', output):
            lines = output.splitlines()
            filepath = None
            for i, line in enumerate(lines):
                if line.strip().endswith(".md") and "ОШИБКА" not in line:
                    candidate = rules_dir / line.strip()
                    if candidate.exists():
                        filepath = candidate
                        break
            if filepath:
                if fix_broken_link(filepath, rules_dir):
                    fixes_made += 1
                    iter_report["fixes"].append(f"Удалена битая ссылка из {filepath.name}")

        # Ищем ошибки вида: "Дубликат абсолютного запрета"
        for m in re.finditer(r'Дубликат абсолютного запрета', output):
            lines = output.splitlines()
            filepath = None
            for i, line in enumerate(lines):
                if line.strip().endswith(".md") and "ПРЕДУПРЕЖДЕНИЕ" not in line:
                    candidate = rules_dir / line.strip()
                    if candidate.exists():
                        filepath = candidate
                        break
            if filepath:
                if fix_duplicate_ban(filepath, base_content):
                    fixes_made += 1
                    iter_report["fixes"].append(f"Удалён дубликат запрета из {filepath.name}")

        iter_report["fixes_made"] = fixes_made
        report["iterations"].append(iter_report)

        if fixes_made == 0:
            print("  Не удалось автоматически исправить ошибки.")
            report["final_output"] = output
            break

        print(f"  Исправлено: {fixes_made}")

    return report


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Автоисправление ошибок валидации .clinerules")
    parser.add_argument("--project-dir", default=".", help="Путь к проекту")
    parser.add_argument("--max-iterations", type=int, default=3, help="Максимум итераций")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    report = heal(project_dir, args.max_iterations)

    print("\n" + "=" * 60)
    if report["success"]:
        print("АВТОИСПРАВЛЕНИЕ ЗАВЕРШЕНО УСПЕШНО")
    else:
        print("НЕ УДАЛОСЬ ИСПРАВИТЬ ВСЕ ОШИБКИ")
        print("Остались ошибки:")
        print(report["final_output"])

    print(f"\nИтераций: {len(report['iterations'])}")
    for it in report["iterations"]:
        print(f"  Итерация {it['iteration']}: {it.get('fixes_made', 0)} исправлений")
        for fix in it.get("fixes", []):
            print(f"    - {fix}")

    return 0 if report["success"] else 1


if __name__ == "__main__":
    sys.exit(main())

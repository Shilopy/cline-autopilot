#!/usr/bin/env python3
"""Validator: валидация .clinerules правил.

Проверяет:
- Все ли правила имеют обязательные секции
- Нет ли дубликатов в "Абсолютных запретах" base.md и конкретных правилах
- Нет ли ссылок на несуществующие файлы в "Связанных правилах"
"""
from pathlib import Path
from typing import Any

# Обязательные секции для Full-формата
FULL_REQUIRED = ["## Что", "## Когда применять", "## Почему", "## Пример"]

# Обязательные секции для Compact-формата (простые запреты)
COMPACT_REQUIRED = ["## Что", "## Почему", "## Пример"]

# Файлы и папки, которые не являются правилами
SKIP_FILES = {"base.md", "meta.md"}
SKIP_DIRS = {"templates", "modes"}


def extract_sections(content: str) -> list[str]:
    """Извлекает все H2-секции из Markdown."""
    sections: list[str] = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("## ") and not stripped.startswith("### "):
            sections.append(stripped)
    return sections


def check_rule_completeness(content: str) -> list[str]:
    """Проверяет, что содержимое содержит обязательные секции."""
    sections = extract_sections(content)
    sections_text = "\n".join(sections)

    errors: list[str] = []

    has_exceptions = "## Когда НЕ применять" in sections_text
    required = FULL_REQUIRED if has_exceptions else COMPACT_REQUIRED

    for section in required:
        if section not in sections_text:
            errors.append(f"  Отсутствует секция: {section}")

    if "## Пример" in sections_text and "## Антипаттерн" not in sections_text:
        errors.append("  Есть 'Пример', но нет 'Антипаттерн'")

    return errors


def check_duplicate_absolute_bans(base_content: str, rule_content: str) -> list[str]:
    """Проверяет дубликаты между base.md и правилом."""
    errors: list[str] = []
    base_bans: set[str] = set()
    for line in base_content.splitlines():
        stripped = line.strip()
        if stripped.startswith("- Никогда") or stripped.startswith("- Никогда"):
            base_bans.add(stripped)

    for ban in base_bans:
        if ban in rule_content:
            errors.append(f"  Дубликат абсолютного запрета из base.md: {ban[:60]}...")

    return errors


def check_circular_refs(content: str, rules_dir: Path) -> list[str]:
    """Проверяет ссылки в 'Связанные правила' на существование файлов."""
    errors: list[str] = []
    if "## Связанные правила" not in content:
        return errors

    in_section = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped == "## Связанные правила":
            in_section = True
            continue
        if in_section:
            if stripped.startswith("## "):
                break
            if stripped.startswith("- `"):
                try:
                    path_str = stripped.split("`")[1]
                except IndexError:
                    continue
                ref_path = rules_dir / path_str
                if not ref_path.exists():
                    errors.append(f"  Ссылка ведёт на несуществующий файл: {path_str}")

    return errors


def validate(project_dir: Path) -> tuple[int, int, list[dict[str, Any]]]:
    """Основная функция валидации.

    Возвращает (число_ошибок, число_предупреждений, список_отчётов_по_файлам).
    """
    rules_dir = project_dir / ".clinerules"
    all_md_files = sorted(rules_dir.rglob("*.md"))
    total_errors = 0
    total_warnings = 0
    reports: list[dict[str, Any]] = []

    base_path = rules_dir / "base.md"
    base_content = base_path.read_text(encoding="utf-8") if base_path.exists() else ""

    for md_file in all_md_files:
        relative = md_file.relative_to(rules_dir)

        if md_file.name in SKIP_FILES:
            continue
        if any(part in SKIP_DIRS for part in relative.parts):
            continue

        content = md_file.read_text(encoding="utf-8")
        errors: list[str] = []
        warnings: list[str] = []

        errors.extend(check_rule_completeness(content))
        if md_file.name != "base.md":
            warnings.extend(check_duplicate_absolute_bans(base_content, content))
        errors.extend(check_circular_refs(content, rules_dir))

        if errors or warnings:
            reports.append({
                "file": str(relative),
                "errors": errors,
                "warnings": warnings,
            })
            total_errors += len(errors)
            total_warnings += len(warnings)

    return total_errors, total_warnings, reports


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Валидация .clinerules правил")
    parser.add_argument("--project-dir", default=".", help="Путь к проекту")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    print("=" * 60)
    print("Проверка правил .clinerules/")
    print("=" * 60)

    total_errors, total_warnings, reports = validate(project_dir)

    for report in reports:
        print(f"\n{report['file']}")
        for e in report["errors"]:
            print(f"  [ОШИБКА] {e}")
        for w in report["warnings"]:
            print(f"  [ПРЕДУПРЕЖДЕНИЕ] {w}")

    print("\n" + "=" * 60)
    if total_errors == 0 and total_warnings == 0:
        print("ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ")
    else:
        print(f"Ошибок: {total_errors}, Предупреждений: {total_warnings}")

    return 1 if total_errors > 0 else 0


if __name__ == "__main__":
    import sys
    sys.exit(main())

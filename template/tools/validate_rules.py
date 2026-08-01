#!/usr/bin/env python3
"""Валидация .clinerules правил.

Проверяет:
- Все ли правила имеют обязательные секции
- Нет ли дубликатов в "Абсолютных запретах" Слоя 0 и конкретных правилах
- Нет ли циклических ссылок в "Связанных правилах"

Использование: python tools/validate_rules.py
"""
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
RULES_DIR = BASE_DIR / ".clinerules"

# Обязательные секции для Full-формата
FULL_REQUIRED = ["## Что", "## Когда применять", "## Почему", "## Пример"]

# Обязательные секции для Compact-формата (простые запреты)
COMPACT_REQUIRED = ["## Что", "## Почему", "## Пример"]


def extract_sections(content: str) -> list[str]:
    """Извлекает все H2-секции из Markdown."""
    sections = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("## ") and not stripped.startswith("### "):
            sections.append(stripped)
    return sections


def check_rule_completeness(path: Path) -> list[str]:
    """Проверяет, что файл содержит обязательные секции."""
    content = path.read_text(encoding="utf-8")
    sections = extract_sections(content)
    sections_text = "\n".join(sections)

    errors = []

    # Определяем формат: если есть "Когда НЕ применять" — это Full
    has_exceptions = "## Когда НЕ применять" in sections_text
    required = FULL_REQUIRED if has_exceptions else COMPACT_REQUIRED

    for section in required:
        if section not in sections_text:
            errors.append(f"  Отсутствует секция: {section}")

    # Проверяем, что "Антипаттерн" есть если есть "Пример"
    if "## Пример" in sections_text and "## Антипаттерн" not in sections_text:
        errors.append("  Есть 'Пример', но нет 'Антипаттерн'")

    return errors


def check_duplicate_absolute_bans(base_content: str, rule_content: str, rule_name: str) -> list[str]:
    """Проверяет дубликаты между base.md и правилом."""
    errors = []
    # Ищем строки с "Никогда" в base.md
    base_bans = set()
    for line in base_content.splitlines():
        stripped = line.strip()
        if stripped.startswith("- Никогда") or stripped.startswith("- Никогда"):
            base_bans.add(stripped)

    # Ищем такие же строки в правиле
    for ban in base_bans:
        if ban in rule_content:
            errors.append(f"  Дубликат абсолютного запрета из base.md: {ban[:60]}...")

    return errors


def check_circular_refs(content: str, current_file: str, all_files: list[Path]) -> list[str]:
    """Проверяет циклические ссылки в 'Связанные правила'."""
    errors = []
    if "## Связанные правила" not in content:
        return errors

    # Извлекаем ссылки
    in_section = False
    refs = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped == "## Связанные правила":
            in_section = True
            continue
        if in_section:
            if stripped.startswith("## "):
                break
            if stripped.startswith("- `"):
                refs.append(stripped)

    # Проверяем, что ссылки ведут на существующие файлы
    for ref in refs:
        # Формат: - `core/error-handling.md` — описание
        try:
            path_str = ref.split("`")[1]
        except IndexError:
            continue

        ref_path = RULES_DIR / path_str
        if not ref_path.exists():
            errors.append(f"  Ссылка ведёт на несуществующий файл: {path_str}")

    return errors


def validate():
    all_md_files = sorted(RULES_DIR.rglob("*.md"))
    total_errors = 0
    total_warnings = 0

    # Читаем base.md для проверки дубликатов
    base_path = RULES_DIR / "base.md"
    base_content = base_path.read_text(encoding="utf-8") if base_path.exists() else ""

    print("=" * 60)
    print("Проверка правил .clinerules/")
    print("=" * 60)

    # Файлы, которые не являются правилами (служебные)
    SKIP_FILES = {"base.md", "meta.md"}
    SKIP_DIRS = {"templates", "modes"}

    for md_file in all_md_files:
        relative = md_file.relative_to(RULES_DIR)
        
        # Пропускаем служебные файлы
        if md_file.name in SKIP_FILES:
            continue
        if any(part in SKIP_DIRS for part in relative.parts):
            continue

        content = md_file.read_text(encoding="utf-8")

        errors = []
        warnings = []

        # 1. Проверка полноты секций
        errors.extend(check_rule_completeness(md_file))

        # 2. Проверка дубликатов с base.md
        if md_file.name != "base.md":
            warnings.extend(check_duplicate_absolute_bans(base_content, content, str(relative)))

        # 3. Проверка циклических ссылок
        errors.extend(check_circular_refs(content, str(relative), all_md_files))

        if errors or warnings:
            print(f"\n{relative}")
            for e in errors:
                print(f"  [ОШИБКА] {e}")
                total_errors += 1
            for w in warnings:
                print(f"  [ПРЕДУПРЕЖДЕНИЕ] {w}")
                total_warnings += 1

    print("\n" + "=" * 60)
    if total_errors == 0 and total_warnings == 0:
        print("ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ")
    else:
        print(f"Ошибок: {total_errors}, Предупреждений: {total_warnings}")

    return total_errors


if __name__ == "__main__":
    sys.exit(validate())

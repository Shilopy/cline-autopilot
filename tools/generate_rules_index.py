#!/usr/bin/env python3
"""Генерация RULES_INDEX.md из структуры .clinerules/"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def extract_title(content: str) -> str:
    """Извлекает H1-заголовок из Markdown-файла."""
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("## "):
            return stripped[2:].strip()
    return "(без заголовка)"


def generate_index(project_dir: Path | None = None) -> dict[str, object]:

    """Генерирует RULES_INDEX.md в корне проекта.

    Параметр project_dir позволяет вызывать функцию из других модулей.
    При запуске как скрипт используется каталог проекта (BASE_DIR).
    """
    base_dir = Path(project_dir).resolve() if project_dir else BASE_DIR
    rules_dir = base_dir / ".clinerules"
    index_file = base_dir / "RULES_INDEX.md"

    sections: dict[str, list[tuple[Path, str]]] = {}

    # Сканируем все .md файлы, кроме templates/
    for md_file in sorted(rules_dir.rglob("*.md")):
        if "templates" in str(md_file):
            continue

        relative = md_file.relative_to(rules_dir)
        parent_name = relative.parent.name
        section = parent_name.capitalize() if parent_name and parent_name != "." else "General"

        content = md_file.read_text(encoding="utf-8")
        title = extract_title(content)

        sections.setdefault(section, []).append((relative, title))

    # Формируем Markdown
    lines = [
        "# Индекс правил проекта",
        "",
        "## Как использовать",
        "Перед началом задачи:",
        "1. Прочитай этот файл",
        "2. Выбери 2-4 релевантных правила",
        "3. Прочитай их через `read_file`",
        "4. Применяй при написании кода",
        "",
        "> Файл автогенерируется скриптом `tools/generate_rules_index.py`.",
        "> Не редактируй вручную — изменения потеряются.",
        "",
    ]

    for section in sorted(sections.keys()):
        lines.append(f"## {section}")
        for path, title in sections[section]:
            lines.append(f"- `{path}` — {title}")
        lines.append("")

    index_file.write_text("\n".join(lines), encoding="utf-8")

    total_rules = sum(len(r) for r in sections.values())
    print(f"Сгенерирован {index_file}")
    print(f"   {len(sections)} разделов, {total_rules} правил")
    return {"ok": True, "sections": len(sections), "rules": total_rules}


if __name__ == "__main__":
    generate_index()



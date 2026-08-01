#!/usr/bin/env python3
"""Генерация RULES_INDEX.md из структуры .clinerules/"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RULES_DIR = BASE_DIR / ".clinerules"
INDEX_FILE = BASE_DIR / "RULES_INDEX.md"

def extract_title(content: str) -> str:
    """Извлекает H1-заголовок из Markdown-файла."""
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("## "):
            return stripped[2:].strip()
    return "(без заголовка)"

def generate_index():
    sections = {}
    
    # Сканируем все .md файлы, кроме templates/
    for md_file in sorted(RULES_DIR.rglob("*.md")):
        if "templates" in str(md_file):
            continue
        
        relative = md_file.relative_to(RULES_DIR)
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
    
    INDEX_FILE.write_text("\n".join(lines), encoding="utf-8")
    
    total_rules = sum(len(r) for r in sections.values())
    print(f"Сгенерирован {INDEX_FILE}")
    print(f"   {len(sections)} разделов, {total_rules} правил")

if __name__ == "__main__":
    generate_index()

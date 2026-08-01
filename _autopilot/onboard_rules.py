#!/usr/bin/env python3
"""Onboarding: интеграция новых правил в .clinerules.

Алгоритм:
1. Принимает список правил (из discover_rules.py или вручную)
2. Копирует их в .clinerules/discovered/
3. Переформатирует под Compact/Full формат (если нужно)
4. Запускает индексацию и валидацию
5. Возвращает отчёт

Использование: python _autopilot/onboard_rules.py --rules RULES.json [--project-dir PATH]
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any



def ensure_discovered_dir(project_dir: Path) -> Path:
    """Создаёт .clinerules/discovered/ если не существует."""
    discovered = project_dir / ".clinerules" / "discovered"
    discovered.mkdir(parents=True, exist_ok=True)
    return discovered


def _strip_frontmatter(content: str) -> str:
    """Убирает YAML-frontmatter (--- ... ---) из начала SKILL.md."""
    lines = content.splitlines()
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return "\n".join(lines[i + 1:]).strip()
    return content


def _extract_skill_name(content: str) -> str:
    """Извлекает имя скила из frontmatter (name:) или первого заголовка."""
    lines = content.splitlines()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            m = re.match(r"name\s*:\s*[\"']?([^\"']+)[\"']?", line.strip())
            if m:
                return m.group(1).strip()
    # Fallback: первый H1/H2 заголовок
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped.lstrip("# ").strip()
    return "skill"


def adapt_skill(content: str) -> str:
    """Адаптирует Claude Code SKILL.md в компактное правило формата .clinerules.

    Убирает frontmatter, оставляет суть (описание, шаги, примеры).
    Не добавляет TODO/заглушки — только реальный контент.
    """
    body = _strip_frontmatter(content)
    name = _extract_skill_name(content)

    # Собираем компактное правило
    sections = []
    sections.append(f"# {name}\n")
    sections.append("## Что\n")
    sections.append("Адаптированный Claude Code skill (источник идей для правил).\n")

    # Извлекаем описание из frontmatter, если есть
    lines = content.splitlines()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            m = re.match(r"description\s*:\s*(.+)", line.strip())
            if m:
                sections.append(f"**Назначение:** {m.group(1).strip()}\n")

    # Добавляем тело скила (без frontmatter)
    if body:
        sections.append("## Инструкции\n")
        sections.append(body)

    return "\n".join(sections)


def normalize_format(content: str) -> str:
    """Приводит правило к Compact или Full формату.

    Если есть секция 'Когда НЕ применять' — Full (нужны все 6 секций).
    Если нет — Compact (нужны 3 секции: Что, Почему, Пример).
    """
    sections = {
        "## Что": False,
        "## Когда применять": False,
        "## Когда НЕ применять": False,
        "## Почему": False,
        "## Пример": False,
        "## Антипаттерн": False,
    }

    for line in content.splitlines():
        stripped = line.strip()
        if stripped in sections:
            sections[stripped] = True

    is_full = sections["## Когда НЕ применять"]

    missing = [s for s, found in sections.items() if not found]

    if is_full:
        # Full-формат: нужны все 6 секций
        required = ["## Что", "## Когда применять", "## Когда НЕ применять", "## Почему", "## Пример", "## Антипаттерн"]
    else:
        # Compact-формат: нужны Что, Почему, Пример
        required = ["## Что", "## Почему", "## Пример"]

    missing_required = [s for s in required if s not in sections or not sections[s]]

    if not missing_required:
        return content  # Всё ок, ничего не меняем

    # Добавляем недостающие секции
    lines = content.splitlines()
    # Ищем конец файла или последнюю H2-секцию
    last_h2 = -1
    for i, line in enumerate(lines):
        if line.strip().startswith("## ") and not line.strip().startswith("### "):
            last_h2 = i

    # Вставляем недостающие секции в конец
    for section in missing_required:
        if section == "## Что":
            lines.append(f"\n{section}\nTODO: опиши, о чём это правило")
        elif section == "## Когда применять":
            lines.append(f"\n{section}\n- TODO: добавь ситуации")
        elif section == "## Когда НЕ применять":
            lines.append(f"\n{section}\n- TODO: добавь исключения")
        elif section == "## Почему":
            lines.append(f"\n{section}\nTODO: объясни, зачем это нужно")
        elif section == "## Пример":
            lines.append(f"\n{section}\n```python\n# TODO: добавь пример\npass\n```")
        elif section == "## Антипаттерн":
            lines.append(f"\n{section}\n```python\n# TODO: добавь антипример\npass\n```")

    return "\n".join(lines)



def _unique_filename(name: str, repo: str, used: set[str]) -> str:
    """Генерирует уникальное имя файла, избегая коллизий между репозиториями.

    Если имя уже занято другим репозиторием — добавляет суффикс из имени репо.
    """
    safe_name = re.sub(r"[^\w\-]+", "_", name).strip("_") or "rule"
    safe_repo = re.sub(r"[^\w\-]+", "_", repo.split("/")[-1]).strip("_") or "repo"

    candidate = f"{safe_name}.md"
    if candidate not in used:
        used.add(candidate)
        return candidate

    # Коллизия: добавляем суффикс репозитория
    candidate = f"{safe_name}__{safe_repo}.md"
    counter = 2
    while candidate in used:
        candidate = f"{safe_name}__{safe_repo}_{counter}.md"
        counter += 1
    used.add(candidate)
    return candidate


def onboard_rules(rules: list[dict[str, Any]], project_dir: Path) -> dict[str, Any]:
    """Интегрирует правила в проект.

    - Правила (kind='rule') нормализуются под Compact/Full формат.
    - Скилы (kind='skill') адаптируются из Claude Code SKILL.md в компактное правило.
    - Имена файлов уникальны (коллизии между репозиториями разрешаются суффиксом).
    """
    discovered_dir = ensure_discovered_dir(project_dir)
    report = {"added": [], "skipped": [], "errors": []}
    used_filenames: set[str] = set()

    for rule in rules:
        name = rule.get("name", "unknown")
        content = rule.get("content", "")
        source = rule.get("repo", "unknown")
        kind = rule.get("kind", "rule")

        if not content:
            report["skipped"].append({"name": name, "reason": "empty content"})
            continue

        # Скилы адаптируем, правила нормализуем
        if kind == "skill":
            normalized = adapt_skill(content)
        else:
            normalized = normalize_format(content)

        # Уникальное имя файла
        filename = _unique_filename(name, source, used_filenames)
        filepath = discovered_dir / filename

        # Добавляем заголовок с источником
        header = f"> Источник: {source}\n\n"
        filepath.write_text(header + normalized, encoding="utf-8")

        report["added"].append({
            "name": name,
            "path": str(filepath.relative_to(project_dir)),
            "source": source,
            "kind": kind,
        })

    return report



def run_index_and_validate(project_dir: Path) -> dict[str, Any]:
    """Запускает generate_rules_index.py и validate_rules.py."""
    result = {"index": None, "validate": None}

    # Индексация
    index_script = project_dir / "tools" / "generate_rules_index.py"
    if index_script.exists():
        try:
            r = subprocess.run(
                [sys.executable, str(index_script)],
                capture_output=True, text=True, timeout=30
            )
            result["index"] = {
                "success": r.returncode == 0,
                "stdout": r.stdout.strip(),
                "stderr": r.stderr.strip(),
            }
        except subprocess.TimeoutExpired:
            result["index"] = {"success": False, "error": "timeout"}
    else:
        result["index"] = {"success": False, "error": "generate_rules_index.py not found"}

    # Валидация
    validate_script = project_dir / "tools" / "validate_rules.py"
    if validate_script.exists():
        try:
            r = subprocess.run(
                [sys.executable, str(validate_script)],
                capture_output=True, text=True, timeout=30
            )
            result["validate"] = {
                "success": r.returncode == 0,
                "stdout": r.stdout.strip(),
                "stderr": r.stderr.strip(),
            }
        except subprocess.TimeoutExpired:
            result["validate"] = {"success": False, "error": "timeout"}
    else:
        result["validate"] = {"success": False, "error": "validate_rules.py not found"}

    return result


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Интеграция новых правил в .clinerules")
    parser.add_argument("--rules", required=True, help="JSON-файл со списком правил")
    parser.add_argument("--project-dir", default=".", help="Путь к проекту")
    parser.add_argument("--skip-validate", action="store_true", help="Пропустить валидацию")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()

    # Загружаем правила
    rules_path = Path(args.rules)
    if not rules_path.exists():
        print(f"ОШИБКА: файл {rules_path} не найден", file=sys.stderr)
        return 1

    rules = json.loads(rules_path.read_text(encoding="utf-8"))

    # Интегрируем
    report = onboard_rules(rules, project_dir)

    print(f"Добавлено: {len(report['added'])}")
    print(f"Пропущено: {len(report['skipped'])}")
    print(f"Ошибок: {len(report['errors'])}")

    if report["added"]:
        print("\n--- Добавленные правила ---")
        for r in report["added"]:
            print(f"  + {r['name']} -> {r['path']}")

    if report["skipped"]:
        print("\n--- Пропущенные ---")
        for r in report["skipped"]:
            print(f"  - {r['name']}: {r['reason']}")

    # Индексация и валидация
    if not args.skip_validate:
        print("\n--- Индексация и валидация ---")
        vr = run_index_and_validate(project_dir)
        if vr["index"]:
            status = "OK" if vr["index"]["success"] else "FAIL"
            print(f"  Индексация: {status}")
            if vr["index"]["stdout"]:
                print(f"    {vr['index']['stdout']}")
        if vr["validate"]:
            status = "OK" if vr["validate"]["success"] else "FAIL"
            print(f"  Валидация: {status}")
            if vr["validate"]["stdout"]:
                print(f"    {vr['validate']['stdout']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

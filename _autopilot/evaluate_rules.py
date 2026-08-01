#!/usr/bin/env python3
"""Evaluation: анализ использования правил .clinerules.

Алгоритм:
1. Сканирует логи проекта на предмет упоминания правил
2. Сверяет с RULES_INDEX.md — какие правила ни разу не использовались
3. Проверяет дату создания правил в discovered/ — не устарели ли
4. Генерирует отчёт

Использование: python _autopilot/evaluate_rules.py [--project-dir PATH]
"""
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any


def scan_logs(project_dir: Path, days_back: int = 30) -> dict[str, int]:
    """Сканирует логи на предмет упоминания правил.

    Ищет паттерны вида: "core/error-handling.md", "email-sending.md" и т.д.
    Возвращает {имя_файла: количество_упоминаний}.
    """
    log_dirs = [
        project_dir / "logs",
        project_dir / ".clinerules",
    ]

    mentions: dict[str, int] = {}
    # Паттерн для поиска ссылок на правила
    pattern = re.compile(r'[\w-]+/[\w-]+\.md|[\w-]+\.md')

    cutoff = datetime.now() - timedelta(days=days_back)

    for log_dir in log_dirs:
        if not log_dir.exists():
            continue

        for log_file in log_dir.rglob("*.log"):
            # Проверяем дату файла
            mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
            if mtime < cutoff:
                continue

            try:
                content = log_file.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue

            for m in pattern.finditer(content):
                ref = m.group(0)
                # Фильтруем: только .md файлы из .clinerules
                if ref.endswith(".md") and ("clinerules" in ref or any(
                    p in ref for p in ["core/", "modes/", "templates/", "discovered/"]
                )):
                    mentions[ref] = mentions.get(ref, 0) + 1

    return mentions


def get_rules_from_index(project_dir: Path) -> list[dict[str, str]]:
    """Извлекает список правил из RULES_INDEX.md."""
    index_path = project_dir / "RULES_INDEX.md"
    if not index_path.exists():
        return []

    content = index_path.read_text(encoding="utf-8")
    rules = []

    # Ищем строки вида: - `core/error-handling.md` — описание
    pattern = re.compile(r'-\s*`([^`]+)`\s*[—–-]\s*(.+)')
    for m in pattern.finditer(content):
        rules.append({
            "path": m.group(1),
            "description": m.group(2).strip(),
        })

    return rules


def check_discovered_age(project_dir: Path, stale_days: int = 90) -> list[dict[str, Any]]:
    """Проверяет возраст правил в discovered/."""
    discovered_dir = project_dir / ".clinerules" / "discovered"
    if not discovered_dir.exists():
        return []

    stale = []
    cutoff = datetime.now() - timedelta(days=stale_days)

    for f in discovered_dir.rglob("*.md"):
        mtime = datetime.fromtimestamp(f.stat().st_mtime)
        if mtime < cutoff:
            stale.append({
                "path": str(f.relative_to(project_dir)),
                "age_days": (datetime.now() - mtime).days,
                "last_modified": mtime.isoformat(),
            })

    return stale


def evaluate(project_dir: Path) -> dict[str, Any]:
    """Основная функция оценки."""
    report: dict[str, Any] = {
        "total_rules": 0,
        "used_rules": [],
        "unused_rules": [],
        "stale_rules": [],
        "summary": {},
    }

    # Получаем список правил из индекса
    rules = get_rules_from_index(project_dir)
    report["total_rules"] = len(rules)

    # Сканируем логи
    mentions = scan_logs(project_dir)

    # Классифицируем
    for rule in rules:
        path = rule["path"]
        # Извлекаем имя файла из пути
        filename = Path(path).name
        count = mentions.get(path, 0)

        # Также ищем по имени файла
        for log_ref, log_count in mentions.items():
            if filename in log_ref:
                count += log_count

        if count > 0:
            report["used_rules"].append({**rule, "mentions": count})
        else:
            report["unused_rules"].append(rule)

    # Проверяем возраст discovered/
    report["stale_rules"] = check_discovered_age(project_dir)

    # Сводка
    report["summary"] = {
        "total": report["total_rules"],
        "used": len(report["used_rules"]),
        "unused": len(report["unused_rules"]),
        "stale": len(report["stale_rules"]),
        "health": "good" if len(report["unused_rules"]) == 0 and len(report["stale_rules"]) == 0 else "needs_attention",
    }

    return report


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Оценка использования правил .clinerules")
    parser.add_argument("--project-dir", default=".", help="Путь к проекту")
    parser.add_argument("--output", default=None, help="Сохранить отчёт в JSON")
    parser.add_argument("--stale-days", type=int, default=90, help="Дней без изменений для stale")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    report = evaluate(project_dir)

    print("=" * 60)
    print("ОЦЕНКА ИСПОЛЬЗОВАНИЯ ПРАВИЛ .clinerules")
    print("=" * 60)

    s = report["summary"]
    print(f"\nВсего правил: {s['total']}")
    print(f"Используется: {s['used']}")
    print(f"Не используется: {s['unused']}")
    print(f"Устарело: {s['stale']}")
    print(f"Здоровье: {'ХОРОШО' if s['health'] == 'good' else 'ТРЕБУЕТ ВНИМАНИЯ'}")

    if report["unused_rules"]:
        print("\n--- Неиспользуемые правила ---")
        for r in report["unused_rules"]:
            print(f"  - `{r['path']}` — {r['description']}")

    if report["stale_rules"]:
        print("\n--- Устаревшие правила (discovered/) ---")
        for r in report["stale_rules"]:
            print(f"  - {r['path']} (не менялось {r['age_days']} дней)")

    if report["used_rules"]:
        print("\n--- Активные правила ---")
        for r in sorted(report["used_rules"], key=lambda x: x["mentions"], reverse=True):
            print(f"  + `{r['path']}` — {r['mentions']} упоминаний")

    if args.output:
        Path(args.output).write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"\nОтчёт сохранён в {args.output}")

    return 0 if s["health"] == "good" else 1


if __name__ == "__main__":
    sys.exit(main())

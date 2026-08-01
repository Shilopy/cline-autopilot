#!/usr/bin/env python3
"""Detect stack: автоопределение стека технологий проекта.

Сканирует файлы проекта и определяет:
- Язык программирования
- Фреймворк
- Базу данных
- Инструменты тестирования
- Сборочные инструменты
- Наличие Docker

Использование: python _autopilot/detect_stack.py [--project-dir PATH] [--output FILE]
"""
import json
import re
import sys
from pathlib import Path
from typing import Any


def detect_from_requirements_txt(project_dir: Path) -> dict[str, list[str]]:
    """Анализирует requirements.txt на предмет зависимостей."""
    result: dict[str, list[str]] = {"frameworks": [], "databases": [], "testing": [], "tools": []}
    req_path = project_dir / "requirements.txt"
    if not req_path.exists():
        return result

    content = req_path.read_text(encoding="utf-8", errors="ignore").lower()

    # Фреймворки
    framework_map = {
        "streamlit": "Streamlit", "flask": "Flask", "django": "Django",
        "fastapi": "FastAPI", "aiohttp": "aiohttp", "tornado": "Tornado",
        "pyramid": "Pyramid", "bottle": "Bottle", "cherrypy": "CherryPy",
        "react": "React", "vue": "Vue.js", "angular": "Angular",
        "next": "Next.js", "express": "Express.js", "sanic": "Sanic",
    }
    # БД
    db_map = {
        "psycopg2": "PostgreSQL", "psycopg": "PostgreSQL", "asyncpg": "PostgreSQL",
        "sqlite3": "SQLite", "sqlite": "SQLite", "pymysql": "MySQL",
        "mysqlclient": "MySQL", "pymongo": "MongoDB", "motor": "MongoDB",
        "redis": "Redis", "aioredis": "Redis", "sqlalchemy": "SQLAlchemy",
        "tortoise-orm": "Tortoise ORM", "peewee": "Peewee",
        "duckdb": "DuckDB", "clickhouse-driver": "ClickHouse",
    }
    # Тестирование
    test_map = {
        "pytest": "pytest", "unittest": "unittest", "nose": "nose",
        "tox": "tox", "coverage": "coverage", "mypy": "mypy",
        "ruff": "ruff", "black": "black", "flake8": "flake8",
    }
    # Инструменты
    tool_map = {
        "celery": "Celery", "docker": "Docker", "kubernetes": "Kubernetes",
        "boto3": "AWS SDK", "azure": "Azure SDK", "google": "Google Cloud SDK",
        "httpx": "httpx", "requests": "requests", "aiohttp": "aiohttp",
        "openpyxl": "openpyxl", "pandas": "pandas", "numpy": "numpy",
        "matplotlib": "matplotlib", "plotly": "plotly", "dash": "Dash",
    }

    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        # Извлекаем имя пакета (до версии)
        pkg = re.split(r"[=<>!~]", line)[0].strip().lower()

        for key, val in framework_map.items():
            if key in pkg and val not in result["frameworks"]:
                result["frameworks"].append(val)
        for key, val in db_map.items():
            if key in pkg and val not in result["databases"]:
                result["databases"].append(val)
        for key, val in test_map.items():
            if key in pkg and val not in result["testing"]:
                result["testing"].append(val)
        for key, val in tool_map.items():
            if key in pkg and val not in result["tools"]:
                result["tools"].append(val)

    return result


def detect_from_package_json(project_dir: Path) -> dict[str, list[str]]:
    """Анализирует package.json на предмет зависимостей."""
    result: dict[str, list[str]] = {"frameworks": [], "databases": [], "testing": [], "tools": []}
    pkg_path = project_dir / "package.json"
    if not pkg_path.exists():
        return result

    try:
        data = json.loads(pkg_path.read_text(encoding="utf-8", errors="ignore"))
    except (json.JSONDecodeError, OSError):
        return result

    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
    all_deps = " ".join(deps.keys()).lower()

    framework_map = {
        "react": "React", "vue": "Vue.js", "angular": "Angular",
        "next": "Next.js", "nuxt": "Nuxt.js", "svelte": "Svelte",
        "express": "Express.js", "fastify": "Fastify", "nestjs": "NestJS",
        "gatsby": "Gatsby", "remix": "Remix", "solid": "Solid.js",
        "preact": "Preact", "lit": "Lit", "stencil": "Stencil",
    }
    db_map = {
        "pg": "PostgreSQL", "mysql": "MySQL", "mongodb": "MongoDB",
        "redis": "Redis", "sqlite3": "SQLite", "prisma": "Prisma",
        "typeorm": "TypeORM", "drizzle": "Drizzle ORM",
    }
    test_map = {
        "jest": "Jest", "vitest": "Vitest", "mocha": "Mocha",
        "chai": "Chai", "cypress": "Cypress", "playwright": "Playwright",
        "eslint": "ESLint", "prettier": "Prettier",
    }

    for key, val in framework_map.items():
        if key in all_deps:
            result["frameworks"].append(val)
    for key, val in db_map.items():
        if key in all_deps:
            result["databases"].append(val)
    for key, val in test_map.items():
        if key in all_deps:
            result["testing"].append(val)

    return result


def detect_from_pyproject_toml(project_dir: Path) -> dict[str, list[str]]:
    """Анализирует pyproject.toml."""
    result: dict[str, list[str]] = {"frameworks": [], "databases": [], "testing": [], "tools": []}
    pp_path = project_dir / "pyproject.toml"
    if not pp_path.exists():
        return result

    content = pp_path.read_text(encoding="utf-8", errors="ignore").lower()

    # Проверяем наличие секций
    if "[tool.poetry]" in content:
        result["tools"].append("Poetry")
    if "[tool.pdm]" in content:
        result["tools"].append("PDM")
    if "[tool.ruff]" in content:
        result["testing"].append("ruff")
    if "[tool.pytest]" in content or "[tool:pytest]" in content:
        result["testing"].append("pytest")
    if "[tool.mypy]" in content:
        result["testing"].append("mypy")
    if "[tool.black]" in content:
        result["testing"].append("black")

    return result


def detect_from_source_files(project_dir: Path) -> dict[str, list[str]]:
    """Сканирует исходные файлы на импорты."""
    result: dict[str, list[str]] = {"frameworks": [], "databases": [], "testing": [], "tools": []}

    # Собираем все .py файлы
    py_files = list(project_dir.rglob("*.py"))
    # Исключаем виртуальное окружение и .git
    py_files = [f for f in py_files if "venv" not in f.parts and ".git" not in f.parts
                and "__pycache__" not in f.parts and ".clinerules" not in f.parts]

    all_imports = set()
    for f in py_files:
        try:
            content = f.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r"^(?:import|from)\s+([\w.]+)", content, re.MULTILINE):
                all_imports.add(m.group(1).split(".")[0].lower())
        except Exception:
            continue

    # Определяем язык
    ts_files = list(project_dir.rglob("*.ts")) + list(project_dir.rglob("*.tsx"))
    js_files = list(project_dir.rglob("*.js")) + list(project_dir.rglob("*.jsx"))
    rs_files = list(project_dir.rglob("*.rs"))
    go_files = list(project_dir.rglob("*.go"))
    cs_files = list(project_dir.rglob("*.cs"))

    if py_files:
        result.setdefault("languages", []).append("Python")
    if ts_files:
        result.setdefault("languages", []).append("TypeScript")
    if js_files:
        result.setdefault("languages", []).append("JavaScript")
    if rs_files:
        result.setdefault("languages", []).append("Rust")
    if go_files:
        result.setdefault("languages", []).append("Go")
    if cs_files:
        result.setdefault("languages", []).append("C#")

    # Фреймворки по импортам
    framework_imports = {
        "streamlit": "Streamlit", "flask": "Flask", "django": "Django",
        "fastapi": "FastAPI", "aiohttp": "aiohttp", "tornado": "Tornado",
    }
    for imp in all_imports:
        for key, val in framework_imports.items():
            if key == imp and val not in result["frameworks"]:
                result["frameworks"].append(val)

    # БД по импортам
    db_imports = {
        "psycopg2": "PostgreSQL", "psycopg": "PostgreSQL", "sqlite3": "SQLite",
        "pymysql": "MySQL", "pymongo": "MongoDB", "redis": "Redis",
    }
    for imp in all_imports:
        for key, val in db_imports.items():
            if key == imp and val not in result["databases"]:
                result["databases"].append(val)

    return result


def detect_docker(project_dir: Path) -> bool:
    """Проверяет наличие Docker-файлов."""
    return (project_dir / "Dockerfile").exists() or \
           (project_dir / "docker-compose.yml").exists() or \
           (project_dir / "docker-compose.yaml").exists()


def detect_git(project_dir: Path) -> bool:
    """Проверяет наличие Git-репозитория."""
    return (project_dir / ".git").exists()


def detect_stack(project_dir: Path) -> dict[str, Any]:
    """Основная функция: определяет стек проекта."""
    stack: dict[str, Any] = {
        "languages": [],
        "frameworks": [],
        "databases": [],
        "testing": [],
        "tools": [],
        "has_docker": False,
        "has_git": False,
        "build_tool": None,
    }

    # Собираем данные из всех источников
    sources = [
        detect_from_requirements_txt(project_dir),
        detect_from_package_json(project_dir),
        detect_from_pyproject_toml(project_dir),
        detect_from_source_files(project_dir),
    ]

    for src in sources:
        for key in ("languages", "frameworks", "databases", "testing", "tools"):
            if key in src:
                for val in src[key]:
                    if val not in stack[key]:
                        stack[key].append(val)

    # Docker
    stack["has_docker"] = detect_docker(project_dir)

    # Git
    stack["has_git"] = detect_git(project_dir)

    # Build tool
    if (project_dir / "requirements.txt").exists():
        stack["build_tool"] = "pip"
    elif (project_dir / "pyproject.toml").exists():
        stack["build_tool"] = "pip (pyproject.toml)"
    elif (project_dir / "package.json").exists():
        stack["build_tool"] = "npm"
    elif (project_dir / "Cargo.toml").exists():
        stack["build_tool"] = "cargo"
    elif (project_dir / "go.mod").exists():
        stack["build_tool"] = "go"

    # Если языки не определены, пробуем по расширениям
    if not stack["languages"]:
        all_files = list(project_dir.rglob("*"))
        all_files = [f for f in all_files if f.is_file() and "venv" not in f.parts
                     and ".git" not in f.parts and "__pycache__" not in f.parts]
        exts = set(f.suffix.lower() for f in all_files if f.suffix)
        lang_map = {
            ".py": "Python", ".ts": "TypeScript", ".tsx": "TypeScript",
            ".js": "JavaScript", ".jsx": "JavaScript", ".rs": "Rust",
            ".go": "Go", ".cs": "C#", ".java": "Java", ".rb": "Ruby",
            ".php": "PHP", ".swift": "Swift", ".kt": "Kotlin",
            ".scala": "Scala", ".r": "R", ".m": "MATLAB",
        }
        for ext, lang in lang_map.items():
            if ext in exts:
                stack["languages"].append(lang)

    return stack


def format_stack_for_base_md(stack: dict[str, Any]) -> str:
    """Форматирует стек в Markdown для base.md."""
    lines = ["## Стек"]

    if stack["languages"]:
        lines.append(f"- Язык: {', '.join(stack['languages'])}")
    if stack["frameworks"]:
        lines.append(f"- Фреймворк: {', '.join(stack['frameworks'])}")
    if stack["databases"]:
        lines.append(f"- БД: {', '.join(stack['databases'])}")
    if stack["testing"]:
        lines.append(f"- Тесты: {', '.join(stack['testing'])}")
    if stack["tools"]:
        lines.append(f"- Инструменты: {', '.join(stack['tools'])}")
    if stack["build_tool"]:
        lines.append(f"- Сборка: {stack['build_tool']}")
    if stack["has_docker"]:
        lines.append("- Docker: да")

    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Автоопределение стека проекта")
    parser.add_argument("--project-dir", default=".", help="Путь к проекту")
    parser.add_argument("--output", default=None, help="Сохранить результат в JSON")
    parser.add_argument("--format-md", action="store_true", help="Вывести в формате Markdown для base.md")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    stack = detect_stack(project_dir)

    if args.format_md:
        print(format_stack_for_base_md(stack))
    else:
        print(json.dumps(stack, ensure_ascii=False, indent=2))

    if args.output:
        Path(args.output).write_text(
            json.dumps(stack, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"\nСохранено в {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

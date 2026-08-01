#!/usr/bin/env python3
"""Discovery: поиск правил .clinerules на GitHub по стеку проекта.

Алгоритм:
1. Читает .clinerules/base.md — определяет стек (язык, фреймворк, БД)
2. Ищет на GitHub репозитории/файлы по запросам
3. Фильтрует по релевантности и безопасности
4. Возвращает список найденных правил

Использование: python _autopilot/discover_rules.py [--project-dir PATH]
"""
import json
import os
import re
import sys
import urllib.request
import urllib.parse
from pathlib import Path
from typing import Any

# Константы
GITHUB_API = "https://api.github.com"
CLINERULES_REPO = "cline/clinerules"  # Основной репозиторий правил
# Дополнительные источники правил/скилов
CLAUDE_SKILLS_REPO = "anthropics/skills"  # Официальные скилы Anthropic
CLAUDE_CODE_REPO = "anthropics/claude-code"  # Лучшие практики Anthropic
SEARCH_QUERIES = [
    "clinerules {lang}",
    "cline rules {lang}",
    "clinerules {framework}",
    "cline best practices {lang}",
    "clinerules {db}",
]
DANGEROUS_PATTERNS = [
    r"rm\s+-rf",
    r"DROP\s+TABLE",
    r"TRUNCATE\s+",
    r"eval\s*\(",
    r"exec\s*\(",
    r"os\.system\s*\(",
    r"subprocess\.call\s*\(",
    r"shutil\.rmtree\s*\(",
]
ALLOWED_DOMAINS = ["github.com", "raw.githubusercontent.com"]
# Имена файлов, которые считаются правилами/скилами
RULE_FILENAMES = {"SKILL.md", "AGENTS.md", "CLAUDE.md"}
# Папки, которые пропускаем при рекурсивном обходе
SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", "__pycache__", ".github", "docs"}


def _github_token() -> str:
    """Читает GITHUB_TOKEN из .env проекта или переменной окружения."""
    token = os.environ.get("GITHUB_TOKEN", "")
    if token:
        return token
    # Пробуем прочитать .env в текущем каталоге
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def _auth_headers() -> dict[str, str]:
    """Возвращает заголовки с токеном, если он задан."""
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "autopilot-discover/1.0",
    }
    token = _github_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers



def read_stack(project_dir: Path) -> dict[str, str]:
    """Читает стек проекта из .clinerules/base.md."""
    base_path = project_dir / ".clinerules" / "base.md"
    if not base_path.exists():
        return {"lang": "", "framework": "", "db": ""}

    content = base_path.read_text(encoding="utf-8")
    stack: dict[str, str] = {"lang": "", "framework": "", "db": ""}

    # Ищем секцию "## Стек"
    in_stack = False
    for line in content.splitlines():
        if line.strip().startswith("## Стек"):
            in_stack = True
            continue
        if in_stack:
            if line.strip().startswith("## "):
                break
            m = re.match(r"-\s*\*\*(\w+)\*\*:\s*(.+)", line.strip())
            if m:
                key = m.group(1).lower()
                val = m.group(2).strip()
                if "язык" in key:
                    stack["lang"] = val
                elif "фреймворк" in key:
                    stack["framework"] = val
                elif "бд" in key or "db" in key:
                    stack["db"] = val

    return stack


def search_github(query: str) -> list[dict[str, str]]:
    """Поиск на GitHub через REST API (без токена — с ограничением)."""
    url = f"{GITHUB_API}/search/code?q={urllib.parse.quote(query)}+extension:md&per_page=10"
    req = urllib.request.Request(url, headers=_auth_headers())

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except Exception as e:
        print(f"  [WARN] GitHub API error: {e}", file=sys.stderr)
        return []

    results = []
    for item in data.get("items", []):
        repo_url = item.get("html_url", "")
        # Проверяем, что это .clinerules файл
        path = item.get("path", "")
        if ".clinerules" not in path and "clinerules" not in path.lower():
            continue

        results.append({
            "source": repo_url,
            "name": Path(path).stem,
            "path": path,
            "repo": item["repository"]["full_name"],
            "description": item["repository"].get("description", "") or "",
            "download_url": item.get("html_url", "").replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/"),
            "kind": _classify_kind(path),
        })


    return results


def check_safety(content: str) -> tuple[bool, list[str]]:
    """Проверяет Markdown-контент на опасные паттерны."""
    found = []
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            found.append(pattern)
    return len(found) == 0, found


def fetch_file_content(url: str) -> str | None:
    """Скачивает содержимое файла по URL."""
    try:
        req = urllib.request.Request(url, headers=_auth_headers())
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.read().decode("utf-8")
    except Exception:
        return None


def _is_rule_file(path: str) -> bool:
    """Определяет, является ли файл правилом/скилом по имени."""
    name = Path(path).name
    if name in RULE_FILENAMES:
        return True
    # .clinerules файлы и .md в папках clinerules/rules/skills
    lower = path.lower()
    if ".clinerules" in lower or "clinerules" in lower:
        return name.endswith(".md")
    # Пропускаем справочные/примерные материалы, не являющиеся правилами
    if name == "README.md" and any(seg in lower for seg in ("/references/", "/examples/", "/scripts/")):
        return False
    if name.endswith(".md") and any(seg in lower for seg in ("/rules/", "/skills/", "/clinerules/")):
        return True
    return False


def _classify_kind(path: str) -> str:
    """Классифицирует файл: 'skill' (SKILL.md) или 'rule' (остальное)."""
    if Path(path).name == "SKILL.md":
        return "skill"
    return "rule"




def fetch_repo_contents(repo_full_name: str) -> list[dict[str, Any]]:
    """Рекурсивно скачивает правила/скилы из репозитория через Git Trees API."""
    results = []
    # Получаем дерево репозитория (рекурсивно)
    url = f"{GITHUB_API}/repos/{repo_full_name}/git/trees/HEAD?recursive=1"
    req = urllib.request.Request(url, headers=_auth_headers())

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode())
    except Exception as e:
        print(f"  [WARN] Не удалось загрузить {repo_full_name}: {e}", file=sys.stderr)
        return results

    tree = data.get("tree", [])
    for entry in tree:
        if entry.get("type") != "blob":
            continue
        path = entry.get("path", "")
        # Пропускаем папки из SKIP_DIRS
        if any(f"/{d}/" in f"/{path}" or path.startswith(d + "/") for d in SKIP_DIRS):
            continue
        if not _is_rule_file(path):
            continue

        download_url = f"https://raw.githubusercontent.com/{repo_full_name}/HEAD/{path}"
        content = fetch_file_content(download_url)
        if content is None:
            continue

        safe, dangers = check_safety(content)
        results.append({
            "source": f"https://github.com/{repo_full_name}/blob/HEAD/{path}",
            "name": Path(path).stem,
            "path": path,
            "repo": repo_full_name,
            "description": f"Правило из {repo_full_name}: {path}",
            "download_url": download_url,
            "safe": safe,
            "dangers": dangers,
            "content": content,
            "kind": _classify_kind(path),
        })


    if results:
        print(f"  Загружено {len(results)} правил из {repo_full_name}")
    return results


def search_repos_by_topic() -> list[str]:
    """Ищет репозитории с топиком clinerules через GitHub Search API."""
    repos = []
    # Поиск по топику
    url = f"{GITHUB_API}/search/repositories?q=topic:clinerules&per_page=20&sort=stars"
    req = urllib.request.Request(url, headers=_auth_headers())

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except Exception as e:
        print(f"  [WARN] GitHub Repo Search error: {e}", file=sys.stderr)
        return repos

    for item in data.get("items", []):
        full_name = item["full_name"]
        if full_name not in repos:
            repos.append(full_name)

    # Поиск по описанию (дополнительно)
    url2 = f"{GITHUB_API}/search/repositories?q=clinerules+in:description&per_page=10&sort=stars"
    req2 = urllib.request.Request(url2, headers=_auth_headers())

    try:
        with urllib.request.urlopen(req2, timeout=15) as resp2:
            data2 = json.loads(resp2.read().decode())
    except Exception as e:
        print(f"  [WARN] GitHub Repo Search (description) error: {e}", file=sys.stderr)
        return repos

    for item in data2.get("items", []):
        full_name = item["full_name"]
        if full_name not in repos:
            repos.append(full_name)

    return repos



def discover(project_dir: Path) -> list[dict[str, Any]]:
    """Основная функция поиска."""
    stack = read_stack(project_dir)
    print(f"Стек проекта: {stack}")

    all_results: list[dict[str, Any]] = []
    seen = set()

    # Шаг 1: Всегда скачиваем из cline/clinerules
    print(f"\nПоиск в {CLINERULES_REPO}...")
    repo_rules = fetch_repo_contents(CLINERULES_REPO)
    for r in repo_rules:
        key = r["download_url"]
        if key in seen:
            continue
        seen.add(key)
        all_results.append(r)

    # Шаг 1.5: Официальные скилы и практики Anthropic (Claude)
    for repo_name in (CLAUDE_SKILLS_REPO, CLAUDE_CODE_REPO):
        print(f"\nПоиск в {repo_name}...")
        repo_rules = fetch_repo_contents(repo_name)
        for r in repo_rules:
            key = r["download_url"]
            if key in seen:
                continue
            seen.add(key)
            all_results.append(r)

    # Шаг 2: Ищем другие репозитории с clinerules-правилами
    print("\nПоиск репозиториев с clinerules...")
    other_repos = search_repos_by_topic()
    # Исключаем уже загруженный
    other_repos = [r for r in other_repos if r != CLINERULES_REPO]
    if other_repos:
        print(f"  Найдено репозиториев: {len(other_repos)}")
        for repo_name in other_repos:
            print(f"  Скачивание из {repo_name}...")
            repo_rules = fetch_repo_contents(repo_name)
            for r in repo_rules:
                key = r["download_url"]
                if key in seen:
                    continue
                seen.add(key)
                all_results.append(r)
    else:
        print("  Других репозиториев с clinerules не найдено")

    # Шаг 3: Поиск на GitHub Code Search по запросам (если есть стек)
    queries = []
    for q in SEARCH_QUERIES:
        if stack["lang"]:
            queries.append(q.format(lang=stack["lang"], framework=stack.get("framework", ""), db=stack.get("db", "")))
        if stack["framework"]:
            queries.append(q.format(lang=stack["lang"], framework=stack["framework"], db=stack.get("db", "")))

    queries = list(set(queries))

    for query in queries:
        print(f"Поиск: {query}")
        results = search_github(query)
        for r in results:
            key = r["download_url"]
            if key in seen:
                continue
            seen.add(key)

            content = fetch_file_content(r["download_url"])
            if content is None:
                continue

            safe, dangers = check_safety(content)
            r["safe"] = safe
            r["dangers"] = dangers
            r["content"] = content

            all_results.append(r)

    return all_results


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Поиск правил .clinerules на GitHub")
    parser.add_argument("--project-dir", default=".", help="Путь к проекту")
    parser.add_argument("--output", default=None, help="Сохранить результат в JSON")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    results = discover(project_dir)

    # Фильтруем: только безопасные
    safe_results = [r for r in results if r["safe"]]
    dangerous_results = [r for r in results if not r["safe"]]

    print(f"\nНайдено всего: {len(results)}")
    print(f"Безопасных: {len(safe_results)}")
    print(f"С опасными паттернами: {len(dangerous_results)}")

    if safe_results:
        print("\n--- Безопасные правила ---")
        for i, r in enumerate(safe_results, 1):
            print(f"  {i}. {r['name']} (из {r['repo']})")
            print(f"     {r['description'][:100]}")

    if dangerous_results:
        print("\n--- Правила с опасными паттернами (HIGH RISK) ---")
        for r in dangerous_results:
            print(f"  [RISK] {r['name']} (из {r['repo']})")
            print(f"     Паттерны: {', '.join(r['dangers'])}")

    if args.output:
        # Убираем content из вывода (он тяжёлый)
        output_data = []
        for r in results:
            output_data.append({k: v for k, v in r.items() if k != "content"})
        Path(args.output).write_text(json.dumps(output_data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nРезультат сохранён в {args.output}")

    return 0 if safe_results else 1


if __name__ == "__main__":
    sys.exit(main())

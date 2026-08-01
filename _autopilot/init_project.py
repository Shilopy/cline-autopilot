#!/usr/bin/env python3
"""Init project: инициализация .clinerules, Git и первого коммита.

Алгоритм:
1. Определяет стек проекта (через detect_stack)
2. Если нет .clinerules/ — создаёт базовую структуру
3. Заполняет base.md определённым стеком
4. Если нет .git/ — инициализирует Git
5. Создаёт .gitignore
6. Делает первый коммит

Использование: python _autopilot/init_project.py [--project-dir PATH] [--auto]
"""
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

# Импортируем detect_stack
sys.path.insert(0, str(Path(__file__).resolve().parent))
from detect_stack import detect_stack, format_stack_for_base_md  # type: ignore


# Шаблон .gitignore
GITIGNORE_CONTENT = """# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
*.egg
.venv/
venv/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Project
.env
*.log
logs/
*.json
!config.json

# AutoPilot
_autopilot/_last_discover.json
_autopilot/_onboard_rules.json
.autopilot_last_check
"""

# Шаблон base.md (заполнитель, будет заменён стеком)
BASE_MD_TEMPLATE = """# Базовые правила проекта

## Идентичность
Ты — senior-инженер, работающий в команде. Твои решения должны быть:
- безопасными (никогда не коммить секреты, не используй eval)
- тестируемыми (каждая функция — тестируема)
- документированными (публичные API — с docstring)
- минимальными (YAGNI: не добавляй функциональность "на будущее")

{stack_section}

## Абсолютные запреты
- Никогда не используй `eval()`, `exec()`
- Никогда не коммить `.env`, ключи API, пароли
- Никогда не удаляй файлы без подтверждения пользователя
- Никогда не запускай `rm -rf`, `DROP TABLE` без явного подтверждения
- Никогда не предполагай содержимое файла — всегда читай его через read_file
- Никогда не выполняй `git push` в удалённый репозиторий (GitHub) без явного разрешения пользователя. Git здесь — только локальный, для отката версий (`git log`, `git checkout`)

## Рабочий протокол
1. Перед любым изменением — прочитай файл целиком
2. Перед запуском команды — объясни, что она делает
3. После изменения — запусти линтер/тесты
4. После задачи — обнови PROJECT_STATE.md


## Формат ответа
- Сначала — план (2-5 пунктов), потом код
- Код — минимальными порциями (до 100 строк за раз)
- Если задача неясна — задай 1-2 уточняющих вопроса, не предполагай
"""

META_MD_CONTENT = """# Мета-инструкции: самопроверка и отчётность

## Перед тем как выдать ответ, проверь:

### 1. Понимание задачи
- [ ] Я правильно понял, что нужно сделать?
- [ ] Нет ли скрытых требований, которые я упустил?
- [ ] Если не уверен — задаю уточняющий вопрос, а не предполагаю

### 2. Полнота решения
- [ ] Решил ли я всю задачу или только часть?
- [ ] Учёл ли я граничные случаи?
- [ ] Что произойдёт, если входные данные невалидны?

### 3. Качество кода
- [ ] Код читаем без комментариев?
- [ ] Нет ли дублирования?
- [ ] Нет ли магических чисел/строк?
- [ ] Имена переменных/функций понятны?

### 4. Безопасность
- [ ] Нет ли утечек ресурсов?
- [ ] Правильно ли обработаны секреты?
- [ ] Закрываются ли файлы?

### 5. Тестируемость
- [ ] Можно ли это протестировать?
- [ ] Написал ли я тесты?
- [ ] Покрытие достаточно?

### 6. Документация
- [ ] Нужен ли docstring?
- [ ] Нужно ли обновить README?
- [ ] Понятны ли комментарии (если есть)?

## AutoPilot: напоминание о проверке раз в 5 дней
Если с момента последней проверки (`.autopilot_last_check`) прошло >5 дней — при старте задачи напомни пользователю:
> "Проверка правил не выполнялась 5+ дней. Запустить `python _autopilot/start.py`?"

## Если сомневаешься — остановись и спроси
Лучше задать глупый вопрос, чем сделать неправильное изменение.
Фраза-триггер: "Я не уверен, правильно ли понял. Уточни, пожалуйста: ..."

## После завершения задачи (ОТЧЁТНОСТЬ)
- [ ] Обновил PROJECT_STATE.md
- [ ] Предложил коммит с понятным сообщением
- [ ] **Перечислил, какие правила из RULES_INDEX.md применил, а какие проигнорировал и почему**
- [ ] Спросил: "Что дальше?"

### Формат отчёта о применённых правилах

```
📋 Применённые правила:
✅ core/error-handling.md — использовал try/except с логированием
✅ core/logging.md — использовал logging вместо print
⏭️ core/email-sending.md — не применил, т.к. задача не касалась email
💡 Новые наблюдения:
Столкнулся с ситуацией, где правило X не работает. Предлагаю добавить новое правило...
```
"""


def _template_dir() -> Path:
    """Возвращает путь к каталогу template/ (рядом с _autopilot/)."""
    return Path(__file__).resolve().parent.parent / "template"


def _stack_content(stack: dict[str, Any]) -> str:
    """Возвращает содержимое стека без заголовка '## Стек'.

    Используется для замены {{STACK}} в template, где заголовок уже присутствует.
    """
    full = format_stack_for_base_md(stack)
    lines = full.splitlines()
    # Убираем первую строку '## Стек'
    body = lines[1:] if lines and lines[0].strip() == "## Стек" else lines
    return "\n".join(body).strip()


def _render_placeholders(content: str, project_dir: Path, stack: dict[str, Any]) -> str:
    """Заменяет плейсхолдеры {{PROJECT_NAME}} и {{STACK}} в содержимом."""
    return (
        content.replace("{{PROJECT_NAME}}", project_dir.name)
        .replace("{{STACK}}", _stack_content(stack))
    )



def _copy_template(project_dir: Path, stack: dict[str, Any]) -> bool:
    """Копирует структуру из template/ в проект, заменяя плейсхолдеры.

    Копирует .clinerules/ и README.md.tpl -> README.md. Возвращает True,
    если template найден и скопирован.
    """
    tpl = _template_dir()
    if not (tpl / ".clinerules").exists():
        return False

    # Копируем .clinerules/
    src_rules = tpl / ".clinerules"
    dst_rules = project_dir / ".clinerules"
    for md_file in src_rules.rglob("*.md"):
        rel = md_file.relative_to(src_rules)
        target = dst_rules / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        content = md_file.read_text(encoding="utf-8")
        target.write_text(_render_placeholders(content, project_dir, stack), encoding="utf-8")

    # README.md.tpl -> README.md
    readme_tpl = tpl / "README.md.tpl"
    if readme_tpl.exists():
        content = readme_tpl.read_text(encoding="utf-8")
        (project_dir / "README.md").write_text(
            _render_placeholders(content, project_dir, stack), encoding="utf-8"
        )

    print(f"  Скопирована структура из template/ ({len(list(src_rules.rglob('*.md')))} файлов)")
    return True


def create_clinerules_structure(project_dir: Path, stack: dict[str, Any]) -> None:
    """Создаёт базовую структуру .clinerules."""
    clinerules_dir = project_dir / ".clinerules"
    clinerules_dir.mkdir(exist_ok=True)


    # Создаём подпапки
    (clinerules_dir / "core").mkdir(exist_ok=True)
    (clinerules_dir / "modes").mkdir(exist_ok=True)
    (clinerules_dir / "templates").mkdir(exist_ok=True)
    (clinerules_dir / "discovered").mkdir(exist_ok=True)

    # base.md
    stack_md = format_stack_for_base_md(stack)
    base_content = BASE_MD_TEMPLATE.format(stack_section=stack_md)
    (clinerules_dir / "base.md").write_text(base_content, encoding="utf-8")

    # meta.md
    (clinerules_dir / "meta.md").write_text(META_MD_CONTENT, encoding="utf-8")

    # core/ — создаём пустые заглушки
    core_files = {
        "error-handling.md": "# Обработка ошибок\n\n## Что\nВсе операции, которые могут упасть (файлы, сеть, внешние сервисы), должны быть обёрнуты в try/except с логированием.\n\n## Когда применять\n- Чтение/запись файлов\n- Отправка email\n- HTTP-запросы\n- Работа с БД\n\n## Когда НЕ применять\n- Простые вычисления (сложение строк, математика)\n- Проверки условий (if/else)\n\n## Почему\nБез try/except программа упадёт с непонятной ошибкой. С try/except мы можем поймать ошибку, записать в лог и продолжить работу.\n\n## Пример (правильно)\n```python\ntry:\n    risky_operation()\nexcept Exception as e:\n    logger.error(f\"Ошибка: {e}\")\n```\n\n## Антипаттерн (неправильно)\n```python\nrisky_operation()  # Если упадёт — программа остановится\n```\n",
        "logging.md": "# Логирование\n\n## Что\nИспользуй `logging` вместо `print()`. Логи должны быть структурированными: время, уровень, сообщение.\n\n## Когда применять\n- Всегда, когда нужно вывести информацию о работе программы\n\n## Когда НЕ применять\n- Интерактивный вывод для пользователя (используй `input()`/`print()`)\n\n## Почему\n`logging` пишет в файл, ставит дату и время, позволяет фильтровать по уровню (INFO, WARNING, ERROR).\n\n## Пример (правильно)\n```python\nimport logging\nlogging.basicConfig(level=logging.INFO, format=\"%(asctime)s %(levelname)s: %(message)s\")\nlogger = logging.getLogger(__name__)\nlogger.info(\"Программа запущена\")\n```\n\n## Антипаттерн (неправильно)\n```python\nprint(\"Программа запущена\")  # Нет даты, нет уровня, только в консоль\n```\n",
    }
    for name, content in core_files.items():
        path = clinerules_dir / "core" / name
        if not path.exists():
            path.write_text(content, encoding="utf-8")

    # modes/ — создаём 5 режимов
    modes = {
        "coding.md": "# CODING MODE\n\n## Что\nРежим написания кода. Все изменения должны быть атомарными, тестируемыми и документированными.\n\n## Когда применять\n- Написание нового кода\n- Рефакторинг\n- Исправление багов\n\n## Почему\nСтандартизация процесса написания кода снижает количество ошибок и упрощает код-ревью.\n",
        "doc.md": "# DOC MODE\n\n## Что\nРежим работы с документацией. Изменения в документации должны быть синхронизированы с кодом.\n\n## Когда применять\n- Написание README, GUIDE\n- Обновление docstring\n- Создание API-документации\n\n## Почему\nДокументация, оторванная от кода, приносит больше вреда, чем пользы.\n",
        "production.md": "# PRODUCTION MODE\n\n## Что\nРежим деплоя и работы с инцидентами. Все действия должны быть обратимыми и логируемыми.\n\n## Когда применять\n- Деплой на production\n- Откат версии\n- Диагностика инцидентов\n\n## Почему\nProduction — критическая среда. Каждое действие должно быть взвешенным и отслеживаемым.\n",
        "review.md": "# REVIEW MODE\n\n## Что\nРежим ревью кода. Проверка на соответствие правилам проекта, безопасность и производительность.\n\n## Когда применять\n- Перед мержем PR\n- При код-ревью\n\n## Почему\nРевью — последний рубеж защиты от багов и уязвимостей.\n",
        "design.md": "# DESIGN MODE\n\n## Что\nРежим проектирования архитектуры. Прежде чем писать код — спроектируй решение.\n\n## Когда применять\n- Новая фича\n- Архитектурное изменение\n- Выбор технологии\n\n## Почему\nХороший дизайн экономит часы переписывания кода.\n",
    }
    for name, content in modes.items():
        path = clinerules_dir / "modes" / name
        if not path.exists():
            path.write_text(content, encoding="utf-8")

    # templates/
    templates = {
        "new-feature.md": "# Шаблон: Новая фича\n\n## Описание\n[Кратко: что за фича, зачем нужна]\n\n## План\n1. [Шаг 1]\n2. [Шаг 2]\n3. [Шаг 3]\n\n## Критерии готовности\n- [ ] Код написан\n- [ ] Тесты написаны\n- [ ] Документация обновлена\n",
        "bug-fix.md": "# Шаблон: Исправление бага\n\n## Описание бага\n[Что работает не так]\n\n## Воспроизведение\n1. [Шаг 1]\n2. [Шаг 2]\n\n## Причина\n[Корневая причина]\n\n## Исправление\n[Что изменили]\n",
    }
    for name, content in templates.items():
        path = clinerules_dir / "templates" / name
        if not path.exists():
            path.write_text(content, encoding="utf-8")

    print(f"  Создана структура .clinerules/ ({len(core_files) + len(modes) + len(templates)} файлов)")


def init_git(project_dir: Path) -> bool:
    """Инициализирует Git-репозиторий, если его нет."""
    if (project_dir / ".git").exists():
        print("  Git-репозиторий уже существует")
        return False

    try:
        subprocess.run(
            ["git", "init"],
            cwd=str(project_dir),
            capture_output=True, text=True, timeout=30
        )
        print("  Git-репозиторий инициализирован")
        return True
    except Exception as e:
        print(f"  [WARN] Не удалось инициализировать Git: {e}")
        return False


def reset_git_remote(project_dir: Path) -> bool:
    """Удаляет remote 'origin', гарантируя локальность репозитория.

    При копировании проекта вместе с .git/ новый проект может унаследовать
    remote от исходного репозитория (например, GitHub). Это опасно: Cline
    может выполнить git push и отправить код в чужой/исходный репозиторий.

    Функция всегда удаляет remote 'origin', чтобы git в новом проекте был
    строго локальным (только для отката версий). Возвращает True, если
    remote был удалён, False — если remote не было или произошла ошибка.
    """
    try:
        r = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=str(project_dir),
            capture_output=True, text=True, timeout=30
        )
        if r.returncode != 0:
            # Remote 'origin' отсутствует — локальный репозиторий, всё в порядке
            return False

        subprocess.run(
            ["git", "remote", "remove", "origin"],
            cwd=str(project_dir),
            capture_output=True, text=True, timeout=30
        )
        print("  Remote 'origin' удалён (репозиторий строго локальный)")
        return True
    except Exception as e:
        print(f"  [WARN] Не удалось удалить remote 'origin': {e}")
        return False



def create_gitignore(project_dir: Path) -> bool:
    """Создаёт .gitignore, если его нет."""
    gitignore_path = project_dir / ".gitignore"
    if gitignore_path.exists():
        return False

    gitignore_path.write_text(GITIGNORE_CONTENT, encoding="utf-8")
    print("  Создан .gitignore")
    return True


def first_commit(project_dir: Path) -> bool:
    """Делает первый коммит."""
    try:
        # Добавляем все файлы (--all включает удалённые, -A новые и изменённые)
        subprocess.run(
            ["git", "add", "--all"],
            cwd=str(project_dir),
            capture_output=True, text=True, timeout=30
        )

        # Проверяем, есть ли изменения для коммита
        r = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(project_dir),
            capture_output=True, text=True, timeout=30
        )
        if not r.stdout.strip():
            print("  Нет изменений для коммита")
            return False

        # Настраиваем user.name и user.email если не заданы (для первого коммита)
        subprocess.run(
            ["git", "config", "user.name", "AutoPilot"],
            cwd=str(project_dir),
            capture_output=True, text=True, timeout=30
        )
        subprocess.run(
            ["git", "config", "user.email", "autopilot@local"],
            cwd=str(project_dir),
            capture_output=True, text=True, timeout=30
        )

        # Коммит
        r = subprocess.run(
            ["git", "commit", "-m", "feat: initial project setup with .clinerules"],
            cwd=str(project_dir),
            capture_output=True, text=True, timeout=30
        )
        if r.returncode != 0:
            print(f"  [WARN] Ошибка коммита: {r.stderr.strip()}")
            return False
        print("  Первый коммит создан: feat: initial project setup with .clinerules")
        return True
    except Exception as e:
        print(f"  [WARN] Не удалось создать коммит: {e}")
        return False


def init_project(project_dir: Path, auto: bool = False) -> dict[str, Any]:
    """Основная функция инициализации."""
    report: dict[str, Any] = {
        "stack_detected": False,
        "clinerules_created": False,
        "git_initialized": False,
        "git_remote_reset": False,
        "gitignore_created": False,
        "first_commit": False,
    }


    # Шаг 1: Определяем стек
    print("\n  Определение стека проекта...")
    stack = detect_stack(project_dir)
    report["stack_detected"] = True
    print(f"  Язык: {', '.join(stack['languages']) if stack['languages'] else 'не определён'}")
    if stack["frameworks"]:
        print(f"  Фреймворк: {', '.join(stack['frameworks'])}")
    if stack["databases"]:
        print(f"  БД: {', '.join(stack['databases'])}")

    # Шаг 2: Создаём .clinerules (если нет)
    clinerules_dir = project_dir / ".clinerules"
    if not clinerules_dir.exists():
        print("\n  Создание .clinerules...")
        # Приоритет: копирование из template/ (источник истины), иначе встроенные шаблоны
        if not _copy_template(project_dir, stack):
            create_clinerules_structure(project_dir, stack)
        report["clinerules_created"] = True
    else:
        print(f"\n  .clinerules уже существует ({len(list(clinerules_dir.rglob('*.md')))} файлов)")


    # Шаг 3: Инициализируем Git
    print("\n  Инициализация Git...")
    report["git_initialized"] = init_git(project_dir)

    # Шаг 3.1: Гарантия локальности — удаляем remote 'origin'
    # (защита от копирования проекта вместе с .git/, когда новый проект
    #  наследует remote от исходного репозитория и Cline может запушить)
    report["git_remote_reset"] = reset_git_remote(project_dir)

    # Шаг 4: Создаём .gitignore
    print("\n  Создание .gitignore...")
    report["gitignore_created"] = create_gitignore(project_dir)

    # Шаг 5: Первый коммит
    print("\n  Первый коммит...")
    report["first_commit"] = first_commit(project_dir)


    return report


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Инициализация проекта: .clinerules, Git, первый коммит")
    parser.add_argument("--project-dir", default=".", help="Путь к проекту")
    parser.add_argument("--auto", action="store_true", help="Авто-режим (без вопросов)")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    print(f"Инициализация проекта: {project_dir}")
    print("=" * 60)

    report = init_project(project_dir, args.auto)

    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТ:")
    print(f"  Стек определён: {'да' if report['stack_detected'] else 'нет'}")
    print(f"  .clinerules создан: {'да' if report['clinerules_created'] else 'уже был'}")
    print(f"  Git инициализирован: {'да' if report['git_initialized'] else 'уже был / ошибка'}")
    print(f"  .gitignore создан: {'да' if report['gitignore_created'] else 'уже был'}")
    print(f"  Первый коммит: {'да' if report['first_commit'] else 'нет / ошибка'}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

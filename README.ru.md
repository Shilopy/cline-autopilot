# Cline AutoPilot

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)]()
[![Zero dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

> **Одна команда. Правила production-уровня для твоих проектов Cline.**

**Cline** — это открытый AI-помощник, который живёт прямо в **VS Code**. Он пишет, переделывает и объясняет код простым языком. Cline превращает новичка в уверенного разработчика, а профессионалу даёт инструмент для развития.

**Cline AutoPilot** убирает последний ручной шаг: сканирует проект, определяет стек и создаёт полный набор правил (`.clinerules`) — безопасных, проверенных и задокументированных. Одной командой. После этого Cline работает предсказуемо хорошо с первой секунды.

## Демо

```console
$ python _autopilot/start.py --auto

[1/8] Инициализация проекта
      Стек определён: Python + Streamlit, PostgreSQL
      .clinerules/ создан
[2/8] Сканирование проекта...
[3/8] Discovery — найдено 3 правила из GitHub
[4/8] Onboarding — установлено 2 безопасных правила
[5/8] RULES_INDEX.md сгенерирован
[6/8] Валидация: OK
[7/8] Оценка: 2 правила используются, 1 устарело
[8/8] NAPOMINALKA.md записан

Готово. Cline следует правилам.
```

> Вывод выше — иллюстрация.

## Возможности

- ⚡ **Одна команда** — `python _autopilot/start.py --auto` делает всё
- 🧠 **Автоопределение стека** — язык, фреймворк, база данных, инструменты тестирования
- 📚 **Генерация `.clinerules`** под конкретный проект
- 🌍 **Поиск лучших практик** на GitHub (с фильтром безопасности)
- 🛡️ **Блокировка опасных паттернов** — `eval`, `exec`, `rm -rf`, `DROP TABLE`, `os.system`...
- ✅ **Валидация и автоисправление** целостности правил
- 🗂️ **`RULES_INDEX.md`** — каждое правило находится за секунды
- 📋 **`NAPOMINALKA.md`** — шпаргалка «как работать с проектом»
- 🔁 **Напоминание** обновлять правила раз в 5 дней
- 🧩 **Ноль зависимостей** — только стандартная библиотека Python

## Как это работает

```mermaid
flowchart LR
    A["1. Сканирование<br/>(определение стека)"] --> B["2. Генерация .clinerules"]
    B --> C["3. Discovery — лучшие практики<br/>(GitHub)"]
    C --> D["4. Установка безопасных правил"]
    D --> E["5. RULES_INDEX"]
    E --> F["6. Валидация + автоисправление"]
    F --> G["7. Оценка использования"]
    G --> H["8. NAPOMINALKA"]
    H --> I["Готово — Cline следует правилам"]
```

## Быстрый старт

```bash
# 1. Скопируй шаблон в корень своего проекта
#    (или запусти установщик — см. ниже)

# 2. Запусти автопилот
python _autopilot/start.py --auto
```

Всё. `RULES_INDEX.md`, `NAPOMINALKA.md` и полный набор `.clinerules/` созданы автоматически.

## Установка

### Windows — установщик

```bat
install.bat
```

### macOS / Linux — установщик

```sh
./install.sh
```

### Вручную

```sh
# из корня проекта:
# Windows
xcopy /e /i template\* .
# macOS / Linux
cp -R template/. .
```

### Требования

- Python **3.10+**
- Git

## Что вы получите

```
your-project/
├── .clinerules/             # правила для Cline
│   ├── base.md               # идентичность, запреты, протокол
│   ├── meta.md               # самопроверка, отчётность
│   ├── core/                 # autopilot, error-handling, logging
│   ├── modes/                # coding, design, doc, production, review
│   ├── workflows/            # git-commit, create-pr
│   └── templates/            # bug-fix, new-feature
├── _autopilot/               # движок (start.py + core/)
├── tools/                    # утилиты (индекс, валидация)
├── RULES_INDEX.md            # список всех правил
└── NAPOMINALKA.md            # шпаргалка «как работать с проектом»
```

## Настройка

- **Правила** лежат в `.clinerules/`. Правь `base.md` (идентичность и запреты), добавляй свои правила в `core/` или `modes/`.
- **Индекс** автогенерируется — `RULES_INDEX.md` вручную не редактируй:
  ```bash
  python _autopilot/start.py --skip-init --skip-discover --skip-evaluate
  ```
- **Шпаргалка** перегенерируется при каждом полном запуске.
- **Интервал напоминания** — 5 дней по умолчанию, задаётся через `AUTOPILOT_CHECK_INTERVAL_DAYS` в `.env`.

## Для новичков в Cline

Если Cline для вас нов: установите расширение **Cline** в VS Code, откройте проект и пишите задачи обычным языком — код напишет Cline. **Cline AutoPilot** гарантирует, что Cline *ведёт себя* аккуратно: безопасные команды, проверенные изменения, задокументированная работа. Вместе они дают рабочий процесс, который ощущается как старший инженер рядом.

## Документация

- [GUIDE.md](GUIDE.md) — полное руководство
- [BEGINNER_GUIDE.md](BEGINNER_GUIDE.md) — для начинающих
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md) — English version

## Планы (Roadmap)

- [ ] Английский вывод CLI
- [ ] Галерея правил / маркетплейс шаблонов
- [ ] GitHub Actions для регулярного обновления правил

## Вклад в проект

Вклад приветствуется! См. [CONTRIBUTING.md](CONTRIBUTING.md).

## Безопасность

Об уязвимостях сообщайте ответственно — см. [SECURITY.md](SECURITY.md).

## Лицензия

[MIT](LICENSE)

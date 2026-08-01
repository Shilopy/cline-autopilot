# CHANGELOG

## 2.1.0 — 2026-08-02

### Изменения
- `template/` стал единственным источником истины для базовых правил.
- `init_project.py` копирует `.clinerules/` из `template/` и заменяет плейсхолдеры `{{PROJECT_NAME}}` и `{{STACK}}`.
- Добавлен `template/README.md.tpl` — шаблон README с плейсхолдерами.
- Полный цикл расширен до 8 шагов: добавлена генерация `NAPOMINALKA.md` (шпаргалка «Как работать с проектом»).
- `template/.clinerules/` дополнен: `core/autopilot.md`, `workflows/` (create-pr, git-commit), полные `modes/` и `templates/`.
- `GUIDE.md` обновлён под 8-шаговый цикл и template-инициализацию.

## 2.0.0 — 2026-08-02


### Изменения
- Рефакторинг: вся логика собрана в пакет `_autopilot/core/` (импорты вместо подпроцессов).
- Модули ядра: `scanner`, `skills`, `installer`, `validator`, `healer`, `evaluator`, `reminder`.
- `start.py` использует модули ядра напрямую; интерфейс командной строки сохранён.
- Добавлен `core/reminder.py` — напоминание о периодической проверке правил (раз в 5 дней).
- Добавлен каталог `template/` — портативный шаблон для переноса в новые проекты.
- Убраны следы старых проектов (AutoSender, 005_AI_colors) из `.clinerules` и `RULES_INDEX.md`.
- Созданы `README.md`, `.gitignore`, `.env.example`, `VERSION`.

### Новые возможности
- `--skip-discover`, `--skip-init`, `--skip-evaluate`, `--auto` — флаги совместимы с v1.
- `core/reminder.py` — проверка `.autopilot_last_check` и напоминание о запуске `start.py`.

## 1.0.0 — 2026-08-01

### Изменения
- Первая версия системы AutoPilot.
- Полный цикл из 7 шагов: инициализация, сканирование, discovery, onboarding, индекс, валидация, оценка.

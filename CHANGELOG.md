# CHANGELOG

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

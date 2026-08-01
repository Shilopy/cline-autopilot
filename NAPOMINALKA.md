# NAPOMINALKA — Как работать с проектом New_cline_autopilot_lv

- **Стек:** Python
- **Версия автопилота:** 2.1.0
- **Дата установки:** 2026-08-02

## Как запустить проект
```bash
python _autopilot/start.py --auto
```

## Как сохранить версию
```bash
git add -A
git commit -m "feat: update project"
```

## Как откатиться
```bash
git log --oneline
git checkout <commit-hash>
```

## Как обновить индекс правил
```bash
python _autopilot/start.py --skip-init --skip-discover --skip-evaluate
```

## Какие правила применены
Смотрите `RULES_INDEX.md` в корне проекта.

## Полезные команды
- `python _autopilot/start.py --auto` — полный цикл без вопросов
- `python _autopilot/start.py --skip-discover` — без поиска скилов в сети
- `python _autopilot/start.py --skip-evaluate` — без оценки использования

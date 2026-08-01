"""Пакет ядра AutoPilot.

Модули:
- scanner    — автоопределение стека проекта (detect_stack)
- skills     — поиск новых правил на GitHub (discover_rules)
- installer  — интеграция правил (onboard_rules)
- validator  — проверка целостности .clinerules
- healer     — автоисправление ошибок (auto_heal)
- evaluator  — оценка использования правил (evaluate_rules)
- reminder   — напоминание о периодической проверке
"""

__version__ = "2.0.0"

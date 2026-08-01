# Логирование

## Что
Используй `logging` с `RotatingFileHandler`. Формат: `%(asctime)s - %(levelname)s - %(message)s`. Уровень: INFO.

## Когда применять
- При запуске/остановке сервиса
- При выполнении ключевых операций (успех/ошибка)
- При ошибках любого уровня

## Когда НЕ применять
- Для отладки циклических операций (используй `logger.debug()`)
- Для сообщений пользователю в UI (используй `st.success()`, `st.error()`, `st.warning()`)

## Почему
- RotatingFileHandler не даёт логам разрастись бесконечно (5 MB, 3 бэкапа)
- Единый формат упрощает поиск по всем логам

## Пример (правильно)
```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler('logs/app.log', encoding='utf-8', maxBytes=5*1024*1024, backupCount=3),
        logging.StreamHandler()
    ]
)
```

## Антипаттерн (неправильно)
```python
# Плохо: нет ротации, файл будет расти бесконечно
logging.basicConfig(filename='logs/app.log')
```

## Связанные правила
- `core/error-handling.md` — что логировать при ошибках

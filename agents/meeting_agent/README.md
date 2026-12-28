# SINTARK Meeting Agent · Increment 01

Изолированный модуль DYNAMIS для получения TXT-расшифровок производственных совещаний из Яндекс Телемоста.

Это ещё не полный цифровой сотрудник: нет LLM, нет Google Sheets, нет записи в PSAA.

## Что делает инкремент

1. Подключается к корпоративной почте по IMAP SSL только на чтение.
2. Находит письма с конспектами Телемоста.
3. Извлекает TXT-вложения и номер встречи.
4. Сохраняет TXT локально в `.runtime/meeting_agent/transcripts/`.
5. Повторно то же вложение не обрабатывает.

Письма не удаляются и не изменяются. Пароль в Git не сохраняется.

## Локальные тесты

Из корня репозитория:

```powershell
cd C:\csv_fix_meeting
python -m unittest tests.test_meeting_agent_ingestion -v
```

Тесты не обращаются к реальному почтовому серверу.

## Первый живой тест

Пароль приложения вводится скрыто. Не передавайте его в чат и не пишите в команду.

Надёжный вариант для Windows — окно со звёздочками, в него можно вставить пароль:

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent live-check --gui-password
```

Консольный ввод тоже доступен:

```powershell
py -m agents.meeting_agent live-check
```

Ожидаемый результат: локальный TXT встречи №4701733774 от 24.12.2026.

Повторный запуск той же команды должен пропустить уже обработанное вложение.

`live-check` по-прежнему проверяет только первую встречу №4701733774 от 24.12.2026.

## Обработка нового совещания

Пароль вводится скрыто. Команда получает расшифровку, читает реестр, выполняет анализ и сохраняет предложение. Запись в Google Sheets не выполняется.

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent process --meeting-id НОМЕР_ВСТРЕЧИ --meeting-date YYYY-MM-DD --gui-password
```

## Ручной запуск с фильтрами

```powershell
python -m agents.meeting_agent ingest --meeting-id 4701733774 --meeting-date 2026-12-24
```

Артефакты:

- `.runtime/meeting_agent/transcripts/`
- `.runtime/meeting_agent/processed_registry.json`

Каталог `.runtime/` уже исключён из Git.

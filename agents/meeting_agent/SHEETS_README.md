# SINTARK Meeting Agent · Increment 02

Read-only чтение реестра поручений СИНТАРК из Google Sheets.

Источник правды остаётся в таблице. Модуль только читает листы «01 Задачи» и «04 Связи».

В репозитории DYNAMIS раньше не было адаптера Google Sheets. Для текущего доступа достаточно публичного CSV GET: отдельная авторизация Google сейчас не требуется.

## Локальные тесты

```powershell
cd C:\csv_fix_meeting
python -m unittest tests.test_meeting_agent_sheets_read -v
```

## Живое чтение

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent.sheets_cli
```

Снимок сохраняется в `.runtime/meeting_agent/sheets/assignment_registry.json`.

Если Google закроет публичное чтение, следующий шаг — сервисный аккаунт с правом Viewer и JSON-ключ вне Git.

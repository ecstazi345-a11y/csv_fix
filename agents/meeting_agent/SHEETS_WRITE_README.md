# SINTARK Meeting Agent · Increment 04

Управляемое изменение срока существующего поручения в закрытой тестовой Google Sheets.

По умолчанию выполняется только dry-run. Запись возможна лишь после явного подтверждения руководителем конкретного предложения. Рабочий реестр изменять нельзя. LLM запись не вызывает.

Ключ сервисного аккаунта читается во время исполнения через google-auth и в Git не попадает.

## Локальные тесты

```powershell
cd C:\csv_fix_meeting
python -m unittest tests.test_meeting_agent_sheets_write -v
```

## Живое чтение и dry-run

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent.sheets_write_cli
```

## Подтверждённая запись

Эту команду запускает руководитель вручную.

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent.sheets_write_cli --confirm-write --task-id SAB-001.01 --field due_date --expected-current 30.01.2027 --proposed-value 31.01.2027
```

## Проверка результата

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent.sheets_write_cli --verify
```

Журнал пишется в `.runtime/meeting_agent/sheets_write/journal.json`.

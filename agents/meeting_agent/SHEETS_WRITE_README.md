# SINTARK Meeting Agent · Increment 04.1

Управляемое изменение срока существующего поручения в закрытой тестовой Google Sheets.

По умолчанию выполняется только dry-run. Дата в ячейке срока остаётся календарной. История изменения хранится в примечании. Если в тексте поручения остался старый срок, модуль выдаёт предупреждение и не меняет техническое задание без отдельного подтверждения.

Рабочий реестр изменять нельзя. LLM запись не вызывает.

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

Сейчас срок SAB-001.01 уже равен 31.01.2027. Dry-run не откатывает дату и не записывает её повторно. Он показывает восстановление примечания и противоречие в техническом задании.

## Подтверждённая запись примечания

Эту команду запускает руководитель вручную. Дата не переписывается.

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent.sheets_write_cli --confirm-note --task-id SAB-001.01 --field due_date --expected-current 30.01.2027 --proposed-value 31.01.2027
```

## Проверка результата

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent.sheets_write_cli --verify
```

Журнал пишется в `.runtime/meeting_agent/sheets_write/journal.json`.

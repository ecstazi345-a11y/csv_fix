# SINTARK Meeting Agent · Increment 03

Сопоставление TXT-расшифровки совещания с актуальным реестром поручений.

Используются сохранённая расшифровка Increment 01 и read-only чтение Google Sheets Increment 02.
YandexGPT вызывается только через существующий адаптер DYNAMIS и только если он настроен.
Инструкция модели берётся из `MEETING_AGENT_STANDARD_v0.1.md`.
Если вызов не удался, терминал печатает безопасную диагностику без ключей и адресов.
Параметр `--require-llm` запрещает скрытый переход в deterministic.
Результат модели проверяется правилами. Google Sheets не изменяются.

## Локальные тесты

```powershell
cd C:\csv_fix_meeting
python -m unittest tests.test_meeting_agent_intelligence -v
```

## Живое испытание

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent.intelligence_cli --require-llm
```

Отчёт появится в терминале, JSON — в `.runtime/meeting_agent/intelligence/meeting_proposals.json`.

## Тестовая расшифровка через YandexGPT

Исходная расшифровка 24.12.2026 не используется. Google Sheets только читаются.

```powershell
cd C:\csv_fix_meeting
py -m agents.meeting_agent.intelligence_cli --require-llm --transcript agents\meeting_agent\fixtures\increment03_due_date_decision.txt --meeting-id increment03-test --meeting-date 2026-12-25 --report-path .runtime\meeting_agent\intelligence\test_due_date_proposals.json
```

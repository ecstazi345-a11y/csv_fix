"""
Meeting Agent Increment 02 — Google Sheets read-only tests.

No live Google access. Run:
  python -m unittest tests.test_meeting_agent_sheets_read -v
"""

from __future__ import annotations

import ast
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from agents.meeting_agent.sheets_cli import main
from agents.meeting_agent.sheets_config import RELATIONS_SHEET_NAME, TASKS_SHEET_NAME
from agents.meeting_agent.sheets_reader import (
    ReadOnlySheetsTransport,
    SheetsReadError,
    attach_relations,
    parse_relations_csv,
    parse_tasks_csv,
    read_assignment_registry,
)

REPO = Path(__file__).resolve().parents[1]
READER_PY = REPO / "agents" / "meeting_agent" / "sheets_reader.py"

TASKS_CSV = """\
"", "Сабетта | Реестр обязательств 01 Задачи ... ID поручения","Проект","Блок","Ответственный","Обязательство","Срок","Статус","Ожидаемый результат","Контроль (авто)","Техническое задание","Код операции","Дата совещания","Кто принял","Дата приёмки","Факт / подтверждение","Факт чел.-ч","Принято чел.-ч","Причина / ограничение","Доказательство / ссылка"
"","SAB-001.02","SAB","01 CONTRACT","Храпов А.С.","Расценки в ВОР","18.01.2027","Назначено","Стоимостная ВОР передана","По плану","Сопоставить ВОР","OP-01-02","23.12.2026","","","","","","",""
"","SAB-006","SAB","05 PRODUCTION","Тронин В.А.","Декомпозиция системы П1","25.12.2026","Назначено","Пилотный комплект пакетов","До 7 дней","Разметить РД П1","OP-05-01","23.12.2026","","","","","","",""
"""

RELATIONS_CSV = """\
"","Сквозные связи и причинность","","","","","",""
"","04 Связи","","","","","",""
"","note","","","","","",""
"","ID связи","Проект","Источник ID","Зависимый ID","Тип связи","Условие / влияние","Статус связи"
"","REL-001","SAB","SAB-001.02","SAB-006","Условие утверждения","Расценки нужны для утверждения","Подтверждено"
"""


class FakeResponse:
    def __init__(self, status_code: int, content: bytes, content_type: str = "text/csv") -> None:
        self.status_code = status_code
        self.content = content
        self.headers = {"content-type": content_type}


class SheetsParserTests(unittest.TestCase):
    def test_parses_task_fields(self) -> None:
        tasks = parse_tasks_csv(TASKS_CSV)
        self.assertEqual(len(tasks), 2)
        first = tasks[0]
        self.assertEqual(first.task_id, "SAB-001.02")
        self.assertEqual(first.assignment, "Расценки в ВОР")
        self.assertEqual(first.owner, "Храпов А.С.")
        self.assertEqual(first.due_date, "18.01.2027")
        self.assertEqual(first.status, "Назначено")
        self.assertEqual(first.expected_result, "Стоимостная ВОР передана")

    def test_parses_relations_and_attaches_dependencies(self) -> None:
        tasks = parse_tasks_csv(TASKS_CSV)
        relations = parse_relations_csv(RELATIONS_CSV)
        attached = attach_relations(tasks, relations)
        by_id = {task.task_id: task for task in attached}
        self.assertEqual(by_id["SAB-006"].depends_on, ("SAB-001.02",))
        self.assertEqual(by_id["SAB-001.02"].feeds, ("SAB-006",))
        self.assertEqual(relations[0].relation_id, "REL-001")

    def test_missing_header_fails_closed(self) -> None:
        with self.assertRaises(SheetsReadError):
            parse_tasks_csv("a,b,c\n1,2,3\n")


class SheetsTransportTests(unittest.TestCase):
    def test_transport_uses_get_only(self) -> None:
        session = Mock()
        session.get.return_value = FakeResponse(200, TASKS_CSV.encode("utf-8"))
        transport = ReadOnlySheetsTransport(session=session)
        text = transport.fetch_csv("sheet-id", TASKS_SHEET_NAME)
        self.assertIn("SAB-001.02", text)
        session.get.assert_called_once()
        self.assertFalse(session.post.called)
        self.assertFalse(session.put.called)
        self.assertFalse(session.patch.called)
        self.assertFalse(session.delete.called)

    def test_html_response_requires_auth(self) -> None:
        session = Mock()
        session.get.return_value = FakeResponse(
            200,
            b"<!DOCTYPE html><html>Sign in</html>",
            "text/html; charset=utf-8",
        )
        transport = ReadOnlySheetsTransport(session=session)
        with self.assertRaises(SheetsReadError) as ctx:
            transport.fetch_csv("sheet-id", TASKS_SHEET_NAME)
        self.assertIn("auth_required", str(ctx.exception))

    def test_reader_module_has_no_write_http_verbs(self) -> None:
        source = READER_PY.read_text(encoding="utf-8")
        tree = ast.parse(source)
        called: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                called.add(node.func.attr.lower())
        for forbidden in ("post", "put", "patch", "delete"):
            self.assertNotIn(forbidden, called)


class SheetsRegistryTests(unittest.TestCase):
    def setUp(self) -> None:
        self._obs = tempfile.TemporaryDirectory()
        self.addCleanup(self._obs.cleanup)
        self._obs_patch = patch.dict(
            "os.environ",
            {"MEETING_AGENT_OBSERVABILITY_PATH": str(Path(self._obs.name) / "observability.sqlite")},
        )
        self._obs_patch.start()
        self.addCleanup(self._obs_patch.stop)

    def test_read_registry_from_injected_csv(self) -> None:
        def fetch(spreadsheet_id: str, sheet_name: str) -> str:
            self.assertEqual(spreadsheet_id, "sheet-id")
            if sheet_name == TASKS_SHEET_NAME:
                return TASKS_CSV
            if sheet_name == RELATIONS_SHEET_NAME:
                return RELATIONS_CSV
            raise AssertionError(sheet_name)

        snapshot = read_assignment_registry(
            spreadsheet_id="sheet-id",
            fetch_csv=fetch,
        )
        self.assertEqual(len(snapshot.tasks), 2)
        self.assertEqual(len(snapshot.relations), 1)
        public = snapshot.to_public_dict()
        self.assertEqual(public["task_count"], 2)
        self.assertNotIn("техническое", json.dumps(public, ensure_ascii=False).lower())

    def test_cli_reads_injected_registry_without_network(self) -> None:
        snapshot_dir = tempfile.TemporaryDirectory()
        self.addCleanup(snapshot_dir.cleanup)
        snapshot_path = Path(snapshot_dir.name) / "assignment_registry.json"

        def fake_read(**kwargs: object):
            return read_assignment_registry(
                spreadsheet_id="sheet-id",
                fetch_csv=lambda _sid, sheet: TASKS_CSV if sheet == TASKS_SHEET_NAME else RELATIONS_CSV,
            )

        from unittest.mock import patch

        with patch("agents.meeting_agent.sheets_cli.read_assignment_registry", side_effect=fake_read):
            code = main(["--snapshot-path", str(snapshot_path), "--spreadsheet-id", "sheet-id"])
        self.assertEqual(code, 0)
        saved = json.loads(snapshot_path.read_text(encoding="utf-8"))
        self.assertEqual(saved["task_count"], 2)
        self.assertEqual(saved["tasks"][1]["depends_on"], ["SAB-001.02"])


if __name__ == "__main__":
    unittest.main()

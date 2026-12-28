"""
Meeting Agent Increment 01 — local transcript ingestion tests.

No real IMAP server. Run:
  python -m unittest tests.test_meeting_agent_ingestion -v
"""

from __future__ import annotations

import ast
import inspect
import json
import ssl
import tempfile
import unittest
from datetime import date
from email.message import EmailMessage
from pathlib import Path
from unittest.mock import Mock, patch

from agents.meeting_agent.cli import build_parser, main
from agents.meeting_agent.contracts import RawMailboxMessage
from agents.meeting_agent.ingest import ingest_meeting_transcripts
from agents.meeting_agent.mailbox import (
    InMemoryMailbox,
    ReadOnlyImapMailbox,
    _default_imap_factory,
    format_imap_date,
)
from agents.meeting_agent.mime_parser import decode_mime_header
from agents.meeting_agent.password_input import prompt_gui_password
from agents.meeting_agent.telemost import extract_meeting_date, extract_meeting_id, parse_meeting_mail
from agents.meeting_agent.contracts import MailboxConfig

REPO = Path(__file__).resolve().parents[1]
MAILBOX_PY = REPO / "agents" / "meeting_agent" / "mailbox.py"
TRANSCRIPT_TEXT = (
    "Расшифровка тестовой встречи.\n"
    "Спикер 1: Начинаем производственное совещание.\n"
)
MEETING_ID = "4701733774"


def build_telemost_eml(
    *,
    meeting_id: str = MEETING_ID,
    meeting_date: str = "24.12.2026",
    subject: str | None = None,
    from_addr: str = "Keeper <keeper@telemost.yandex.ru>",
    filename: str = "transcript.txt",
    transcript: str = TRANSCRIPT_TEXT,
    include_txt: bool = True,
    html_only: bool = False,
    message_id: str = "<telemost-4701733774@telemost.yandex.ru>",
    body: str | None = None,
) -> bytes:
    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = "oleynik.sintark@sintark.360org.ru"
    msg["Subject"] = subject or f"Конспект встречи {meeting_date}"
    msg["Date"] = "Thu, 24 Dec 2026 18:05:00 +0300"
    msg["Message-ID"] = message_id
    msg.set_content(
        body
        or (
            "Краткий конспект встречи.\n"
            f"Встреча №{meeting_id} от {meeting_date}.\n"
            f"https://telemost.yandex.ru/j/{meeting_id}\n"
        )
    )
    if html_only:
        msg.add_attachment(
            b"<html><body>transcript</body></html>",
            maintype="text",
            subtype="html",
            filename="transcript.html",
        )
    elif include_txt:
        msg.add_attachment(
            transcript.encode("utf-8"),
            maintype="text",
            subtype="plain",
            filename=filename,
        )
    return msg.as_bytes()


def build_unrelated_eml() -> bytes:
    msg = EmailMessage()
    msg["From"] = "news@example.com"
    msg["To"] = "oleynik.sintark@sintark.360org.ru"
    msg["Subject"] = "Обычное письмо"
    msg["Date"] = "Thu, 24 Dec 2026 12:00:00 +0300"
    msg["Message-ID"] = "<other@example.com>"
    msg.set_content("Это не конспект Телемоста.")
    msg.add_attachment(
        b"not a meeting",
        maintype="text",
        subtype="plain",
        filename="notes.txt",
    )
    return msg.as_bytes()


class FakeImapConnection:
    def __init__(self) -> None:
        self.commands: list[tuple[str, tuple[object, ...]]] = []
        self.selected_readonly = False
        self.raw_by_uid = {"11": build_telemost_eml()}

    def login(self, username: str, password: str) -> tuple[str, list[bytes]]:
        self.commands.append(("login", (username, password)))
        return "OK", [b"logged"]

    def select(self, folder: str, readonly: bool = False) -> tuple[str, list[bytes]]:
        self.commands.append(("select", (folder, readonly)))
        self.selected_readonly = bool(readonly)
        return "OK", [b"1"]

    def uid(self, command: str, *args: object) -> tuple[str, list[object]]:
        self.commands.append(("uid", (command, *args)))
        if command.upper() == "SEARCH":
            return "OK", [b"11"]
        if command.upper() == "FETCH":
            uid = str(args[0])
            raw = self.raw_by_uid[uid]
            return "OK", [(b"11 (UID 11 BODY[] {1})", raw)]
        raise AssertionError(f"unexpected uid command: {command}")

    def store(self, *args: object, **kwargs: object) -> None:
        raise AssertionError("STORE is forbidden")

    def expunge(self) -> None:
        raise AssertionError("EXPUNGE is forbidden")

    def logout(self) -> tuple[str, list[bytes]]:
        self.commands.append(("logout", ()))
        return "OK", [b"bye"]


class MeetingAgentParserTests(unittest.TestCase):
    def test_extracts_txt_meeting_id_and_date(self) -> None:
        parsed = parse_meeting_mail("11", build_telemost_eml())
        self.assertTrue(parsed.is_telemost_summary)
        self.assertEqual(parsed.meeting_id, MEETING_ID)
        self.assertEqual(parsed.meeting_date, date(2026, 12, 24))
        self.assertEqual(len(parsed.txt_attachments), 1)
        self.assertIn("производственное совещание", parsed.txt_attachments[0].text)
        self.assertIsNone(parsed.skip_reason)

    def test_extracts_id_from_telemost_url_when_subject_has_only_date(self) -> None:
        raw = build_telemost_eml(
            body="Ссылка: https://telemost.yandex.ru/j/4701733774",
            filename="speech.txt",
        )
        parsed = parse_meeting_mail("12", raw)
        self.assertEqual(parsed.meeting_id, MEETING_ID)

    def test_extracts_id_from_filename_as_fallback(self) -> None:
        self.assertEqual(
            extract_meeting_id("Конспект без номера", attachments_filenames=["meet_4701733774.txt"]),
            MEETING_ID,
        )

    def test_parses_russian_month_date(self) -> None:
        self.assertEqual(extract_meeting_date("Конспект встречи 24 декабря 2026"), date(2026, 12, 24))

    def test_decodes_rfc2047_subject(self) -> None:
        encoded = "=?utf-8?B?0JrQvtC90YHQv9C10LrRgiDQstGB0YLRgNC10YfQuA==?="
        self.assertIn("Конспект", decode_mime_header(encoded))

    def test_unrelated_mail_is_not_telemost(self) -> None:
        parsed = parse_meeting_mail("99", build_unrelated_eml())
        self.assertFalse(parsed.is_telemost_summary)
        self.assertEqual(parsed.skip_reason, "not_telemost_summary")

    def test_html_only_attachment_is_skipped(self) -> None:
        parsed = parse_meeting_mail("13", build_telemost_eml(include_txt=False, html_only=True))
        self.assertTrue(parsed.is_telemost_summary)
        self.assertEqual(parsed.skip_reason, "no_txt_attachment")


class MeetingAgentIngestTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.transcripts = self.root / "transcripts"
        self.registry = self.root / "processed_registry.json"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _ingest(self, messages: list[RawMailboxMessage], **kwargs: object):
        return ingest_meeting_transcripts(
            InMemoryMailbox(messages),
            transcripts_dir=self.transcripts,
            registry_path=self.registry,
            **kwargs,
        )

    def test_saves_txt_and_does_not_store_password_or_body_in_registry(self) -> None:
        report = self._ingest(
            [RawMailboxMessage(uid="11", raw_bytes=build_telemost_eml())],
            meeting_id=MEETING_ID,
            meeting_date=date(2026, 12, 24),
        )
        self.assertEqual(len(report.saved), 1)
        saved_path = Path(report.saved[0].saved_path)
        self.assertTrue(saved_path.is_file())
        self.assertEqual(saved_path.read_text(encoding="utf-8"), TRANSCRIPT_TEXT)
        registry = json.loads(self.registry.read_text(encoding="utf-8"))
        blob = json.dumps(registry, ensure_ascii=False)
        self.assertNotIn("производственное совещание", blob)
        self.assertNotIn("password", blob.lower())
        public = json.dumps(report.to_public_dict(), ensure_ascii=False)
        self.assertNotIn(TRANSCRIPT_TEXT, public)

    def test_second_run_skips_already_processed_attachment(self) -> None:
        messages = [RawMailboxMessage(uid="11", raw_bytes=build_telemost_eml())]
        first = self._ingest(messages, meeting_id=MEETING_ID)
        second = self._ingest(messages, meeting_id=MEETING_ID)
        self.assertEqual(len(first.saved), 1)
        self.assertEqual(second.saved, [])
        self.assertEqual(second.skipped[0]["reason"], "already_processed")
        files = list(self.transcripts.glob("*.txt"))
        self.assertEqual(len(files), 1)

    def test_ignores_unrelated_mail_and_other_meeting_id(self) -> None:
        report = self._ingest(
            [
                RawMailboxMessage(uid="1", raw_bytes=build_unrelated_eml()),
                RawMailboxMessage(
                    uid="2",
                    raw_bytes=build_telemost_eml(
                        meeting_id="1111111111",
                        message_id="<other-meeting@telemost.yandex.ru>",
                    ),
                ),
            ],
            meeting_id=MEETING_ID,
            meeting_date=date(2026, 12, 24),
        )
        self.assertEqual(report.saved, [])
        self.assertEqual(report.telemost_matched, 1)
        self.assertEqual(report.skipped[0]["reason"], "filter_mismatch")

    def test_dry_run_does_not_write_files(self) -> None:
        report = self._ingest(
            [RawMailboxMessage(uid="11", raw_bytes=build_telemost_eml())],
            dry_run=True,
        )
        self.assertEqual(report.saved[0].status, "dry_run")
        self.assertFalse(self.transcripts.exists())
        self.assertFalse(self.registry.exists())


class MeetingAgentImapSafetyTests(unittest.TestCase):
    def test_imap_adapter_is_readonly_and_uses_peek(self) -> None:
        fake = FakeImapConnection()
        mailbox = ReadOnlyImapMailbox(
            MailboxConfig(),
            "app-password-secret",
            imap_factory=lambda host, port: fake,
        )
        messages = mailbox.fetch_messages(since=date(2026, 12, 23))
        self.assertEqual(len(messages), 1)
        self.assertTrue(fake.selected_readonly)
        rendered = json.dumps(fake.commands, ensure_ascii=False)
        self.assertIn("BODY.PEEK[]", rendered)
        self.assertNotIn("STORE", rendered)
        self.assertNotIn("EXPUNGE", rendered)
        self.assertNotIn("DELETE", rendered)
        fetch_calls = [item for item in fake.commands if item[0] == "uid" and item[1][0] == "FETCH"]
        self.assertTrue(fetch_calls)
        self.assertEqual(fetch_calls[0][1][2], "(UID BODY.PEEK[])")
        search_calls = [item for item in fake.commands if item[0] == "uid" and item[1][0] == "SEARCH"]
        self.assertEqual(search_calls[0][1][2], "(SINCE 23-Dec-2026)")
        self.assertEqual(format_imap_date(date(2026, 12, 23)), "23-Dec-2026")

    def test_mailbox_module_has_no_mutating_imap_calls(self) -> None:
        source = MAILBOX_PY.read_text(encoding="utf-8")
        tree = ast.parse(source)
        called_on_conn: set[str] = set()
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "conn"
            ):
                called_on_conn.add(node.func.attr.lower())
        self.assertIn("select", called_on_conn)
        self.assertIn("uid", called_on_conn)
        for forbidden in ("store", "expunge", "delete", "copy", "append"):
            self.assertNotIn(forbidden, called_on_conn)

    def test_default_factory_matches_successful_yandex_probe(self) -> None:
        with patch("agents.meeting_agent.mailbox.imaplib.IMAP4_SSL") as ctor:
            ctor.return_value = object()
            _default_imap_factory("imap.yandex.ru", 993)
        ctor.assert_called_once()
        args, kwargs = ctor.call_args
        self.assertEqual(args, ("imap.yandex.ru", 993))
        context = kwargs["ssl_context"]
        self.assertIsInstance(context, ssl.SSLContext)
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)

    def test_imap_error_redacts_password(self) -> None:
        class Boom(FakeImapConnection):
            def login(self, username: str, password: str) -> tuple[str, list[bytes]]:
                raise RuntimeError(f"login failed for {password}")

        mailbox = ReadOnlyImapMailbox(
            MailboxConfig(),
            "super-secret-app-password",
            imap_factory=lambda host, port: Boom(),
        )
        with self.assertRaises(RuntimeError) as ctx:
            mailbox.fetch_messages()
        self.assertNotIn("super-secret-app-password", str(ctx.exception))
        self.assertIn("[REDACTED]", str(ctx.exception))


class MeetingAgentCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self._obs = tempfile.TemporaryDirectory()
        self.addCleanup(self._obs.cleanup)
        self._obs_patch = patch.dict(
            "os.environ",
            {"MEETING_AGENT_OBSERVABILITY_PATH": str(Path(self._obs.name) / "observability.sqlite")},
        )
        self._obs_patch.start()
        self.addCleanup(self._obs_patch.stop)

    def test_cli_has_no_password_argument(self) -> None:
        parser = build_parser()
        help_text = parser.format_help()
        self.assertNotRegex(help_text, r"(^|\s)--password(\s|$)")
        ingest_help = parser._subparsers._group_actions[0].choices["ingest"].format_help()
        live_help = parser._subparsers._group_actions[0].choices["live-check"].format_help()
        process_help = parser._subparsers._group_actions[0].choices["process"].format_help()
        self.assertNotRegex(ingest_help, r"(^|\s)--password(\s|$)")
        self.assertNotRegex(process_help, r"(^|\s)--password(\s|$)")
        self.assertIn("--gui-password", ingest_help)
        self.assertIn("--gui-password", live_help)
        self.assertIn("--gui-password", process_help)
        self.assertIn("--meeting-id", process_help)

    def test_live_check_uses_getpass_and_does_not_print_secret(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake = FakeImapConnection()
            with patch(
                "agents.meeting_agent.cli.prompt_console_password",
                return_value="hidden-secret",
            ) as prompted:
                with patch(
                    "agents.meeting_agent.cli.ReadOnlyImapMailbox",
                    side_effect=lambda config, password: ReadOnlyImapMailbox(
                        config,
                        password,
                        imap_factory=lambda host, port: fake,
                    ),
                ):
                    with patch("sys.stdout") as stdout:
                        code = main(
                            [
                                "live-check",
                                "--output-dir",
                                str(root / "transcripts"),
                                "--registry-path",
                                str(root / "registry.json"),
                            ]
                        )
            prompted.assert_called_once()
            self.assertEqual(code, 0)
            printed = "".join(str(call) for call in stdout.write.call_args_list)
            self.assertNotIn("hidden-secret", printed)
            saved = list((root / "transcripts").glob("*.txt"))
            self.assertEqual(len(saved), 1)
            self.assertIn(MEETING_ID, saved[0].name)

    def test_cli_source_uses_getpass(self) -> None:
        source = inspect.getsource(__import__("agents.meeting_agent.password_input", fromlist=["password_input"]))
        self.assertIn("getpass.getpass", source)
        self.assertIn('show="*"', source)
        self.assertIn("simpledialog.askstring", source)

    def test_gui_password_prompt_masks_and_allows_dialog(self) -> None:
        fake_root = Mock()
        with patch("tkinter.Tk", return_value=fake_root):
            with patch("tkinter.simpledialog.askstring", return_value="pasted-secret") as ask:
                value = prompt_gui_password()
        self.assertEqual(value, "pasted-secret")
        ask.assert_called_once()
        self.assertEqual(ask.call_args.kwargs.get("show"), "*")
        fake_root.destroy.assert_called()

    def test_live_check_gui_password_does_not_print_secret(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake = FakeImapConnection()
            with patch(
                "agents.meeting_agent.cli.prompt_gui_password",
                return_value="gui-hidden-secret",
            ) as prompted:
                with patch(
                    "agents.meeting_agent.cli.ReadOnlyImapMailbox",
                    side_effect=lambda config, password: ReadOnlyImapMailbox(
                        config,
                        password,
                        imap_factory=lambda host, port: fake,
                    ),
                ):
                    with patch("sys.stdout") as stdout:
                        code = main(
                            [
                                "live-check",
                                "--gui-password",
                                "--output-dir",
                                str(root / "transcripts"),
                                "--registry-path",
                                str(root / "registry.json"),
                            ]
                        )
            prompted.assert_called_once()
            self.assertEqual(code, 0)
            printed = "".join(str(call) for call in stdout.write.call_args_list)
            self.assertNotIn("gui-hidden-secret", printed)


if __name__ == "__main__":
    unittest.main()

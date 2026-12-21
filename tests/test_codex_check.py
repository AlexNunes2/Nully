import io
import json
import unittest
from unittest.mock import patch

from scripts import check_codex


class CodexCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = {"web_search": "disabled", "forced_login_method": "chatgpt",
                       "features": dict.fromkeys(check_codex.DISABLED, False)}
        self.reply = {"thread": {"ephemeral": True, "turns": []}, "instructionSources": [],
                      "approvalPolicy": "never", "sandbox": {"type": "readOnly", "networkAccess": False}}
        self.output = io.StringIO()

    def verify(self) -> None:
        reader = io.StringIO(json.dumps({"id": 2, "result": {"config": self.config}}) + "\n"
                             + json.dumps({"id": 3, "result": self.reply}) + "\n")
        check_codex.check_restrictions(reader, self.output, "temp")

    def test_no_model_turn(self) -> None:
        self.verify()
        messages = [json.loads(line) for line in self.output.getvalue().splitlines()]
        self.assertEqual([m["method"] for m in messages], ["config/read", "thread/start"])
        self.assertEqual(messages[1]["params"], {"ephemeral": True, "sandbox": "read-only",
                                                 "approvalPolicy": "never", "cwd": "temp"})

    def test_refuse_before_session(self) -> None:
        for change in ({"forced_login_method": "api"}, {"web_search": "live"},
                       {"mcp_servers": {"extra": {}}}, {"features": {}},
                       {"features": {**self.config["features"], "shell_tool": True}}):
            with self.subTest(change=change), patch.dict(self.config, change):
                self.output = io.StringIO()
                with self.assertRaises(ValueError):
                    self.verify()
                self.assertNotIn("thread/start", self.output.getvalue())

    def test_reject_unexpected_session(self) -> None:
        for change in ({"thread": {"ephemeral": False, "turns": []}}, {"instructionSources": ["file"]},
                       {"sandbox": {"type": "readOnly", "networkAccess": True}},
                       {"sandbox": {"type": "workspaceWrite", "networkAccess": False}}):
            with self.subTest(change=change), patch.dict(self.reply, change):
                with self.assertRaises(ValueError):
                    self.verify()

    def test_only_handshake(self) -> None:
        reader = io.StringIO('{"method":"notice"}\n{"id":1,"result":{"userAgent":"test"}}\n')
        output = io.StringIO()
        check_codex.initialize(reader, output)
        messages = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual([m["method"] for m in messages], ["initialize", "initialized"])
        self.assertEqual(messages[0]["id"], 1)

    def test_invalid_reply_never_acknowledged(self) -> None:
        for raw in ("", "invalid", "[]", '{"id":1,"error":{}}', '{"id":1,"result":{}}',
                    '{"id":2,"result":{"userAgent":"test"}}', '{"method":"notice"}\n' * 32):
            with self.subTest(raw=raw):
                output = io.StringIO()
                with self.assertRaises(ValueError):
                    check_codex.initialize(io.StringIO(raw), output)
                self.assertEqual(len(output.getvalue().splitlines()), 1)

    def test_missing_cli(self) -> None:
        with patch.object(check_codex.shutil, "which", return_value=None), patch.object(
            check_codex, "probe"
        ) as probe, patch("builtins.print"):
            self.assertEqual(check_codex.main([]), 2)
            probe.assert_not_called()

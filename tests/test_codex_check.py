import io
import json
import unittest
from unittest.mock import patch

from scripts import check_codex


class CodexCheckTests(unittest.TestCase):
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
            self.assertEqual(check_codex.main(), 2)
            probe.assert_not_called()

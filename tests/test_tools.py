import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nully import tools


class ToolTests(unittest.TestCase):
    def test_local_day_end(self) -> None:
        for text in ("Quantas horas faltam para o final do dia?",
                     "Quantas horas faltavam para o final do dia",
                     "Nully, quanto tempo falta para o dia acabar?",
                     "Ei Nuli, quanto falta até a meia-noite?",
                     "Quantas horas restam pro fim do dia de hoje?"):
            self.assertEqual(tools.identify_request(text), ("until_midnight",))
        for text in ("Quanto falta para o fim do projeto?", "Quanto falta para o fim do dia em Roma?"):
            self.assertEqual(tools.identify_request(text), ())
        self.assertEqual(tools.identify_request("Que horas são?"), ("clock",))
        for level in (0, 1, 2):
            reply = tools.run("until_midnight", tools.Policy(level), self.folder)
            self.assertEqual("meia-noite" in reply, level > 0)
        self.assertEqual(self.events(), ["denied", "start", "ok", "start", "ok"])
        self.launch.assert_not_called()

    def test_midnight_boundaries(self) -> None:
        for h, m, s, expected in (
            (0, 0, 0, "Faltam 24 horas"),
            (12, 10, 25, "Faltam 11 horas e 49 minutos"),
            (22, 59, 0, "Faltam 1 hora e 1 minuto"),
            (23, 0, 0, "Falta 1 hora"),
            (23, 59, 0, "Falta 1 minuto"),
            (23, 59, 59, "Falta menos de um minuto"),
        ):
            now = datetime(2026, 12, 31, h, m, s)
            self.assertEqual(tools.until_midnight(now), expected + " para a meia-noite.")

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.policy = tools.Policy(2, False, frozenset({"calculadora"}))
        launcher = patch("nully.tools.subprocess.Popen")
        self.launch = launcher.start()
        self.addCleanup(launcher.stop)

    def events(self):
        lines = (self.folder / "acoes.jsonl").read_text(encoding="utf-8").splitlines()
        return [json.loads(line)["result"] for line in lines]

    def test_invalid_preferences_use_defaults(self) -> None:
        path = self.folder / "ferramentas.json"
        for data in ("{", "null", '{"level":2,"simulate":0,"allowed":["paint"]}',
                     '{"level":2,"simulate":false,"allowed":["cmd"]}'):
            path.write_text(data, encoding="utf-8")
            self.assertEqual(tools.load_policy(self.folder), tools.Policy())

    def test_batch_summary_preserves_failures(self) -> None:
        keys = ("calculadora", "paint")
        policy = tools.Policy(2, False, frozenset(keys))
        with patch.object(tools, "system_app", return_value=self.folder / "fake.exe"), patch.object(tools.time, "sleep"):
            self.launch.return_value.poll.side_effect = [None, 0, 0, 1, None, None]
            self.assertIn("dois aplicativos", tools.run_request(keys, policy, self.folder, confirmed=True))
            self.assertIn("Paint — O processo", tools.run_request(keys, policy, self.folder, confirmed=True))
            with patch.object(tools, "record", side_effect=[None, OSError(), None, None]):
                self.assertIn("Falha ao registrar", tools.run_request(keys, policy, self.folder, confirmed=True))

    def test_app_list(self) -> None:
        keys = tools.identify_request("Nully, abra a Calculadora, o Bloco de Notas e o Paint")
        self.assertEqual(keys, ("calculadora", "bloco de notas", "paint"))
        policy = tools.Policy(2, False, frozenset(keys))
        for text in ("Abra Paint e Paint", "Abra Paint e abra a calculadora",
                     "Abra Paint, calculadora e cmd", "Abra Paint e calculadora /extra"):
            self.assertEqual(tools.identify_request(text), ("unknown",))
        with patch.object(tools, "system_app", return_value=self.folder / "fake.exe") as resolve:
            self.assertEqual(tools.run_request(keys, tools.Policy(), self.folder, confirmed=False).count("Simulação"), 3)
            self.assertIn("bloqueada", tools.run_request(keys, self.policy, self.folder, confirmed=True))
            self.assertIn("cancelada", tools.run_request(keys, policy, self.folder, confirmed=False))
            resolve.assert_not_called()
            self.launch.assert_not_called()
            self.assertEqual(self.events(), ["simulation"] * 3 + ["denied", "cancelled"])
            self.launch.return_value.poll.return_value = None
            with patch.object(tools.time, "sleep"):
                reply = tools.run_request(keys, policy, self.folder, confirmed=True)
                self.assertEqual(reply, "Pedi ao Windows para abrir os três aplicativos. Confira as janelas.")
            self.assertEqual([call.args[0] for call in resolve.call_args_list], list(keys))
            self.assertEqual(self.launch.call_count, 3)

    def test_complete_requests(self):
        self.assertEqual(tools.identify_request("Nully, abra a Calculadora!"), ("calculadora",))
        self.assertEqual(tools.identify_request("Pode abrir o Bloco de Notas?"), ("bloco de notas",))
        self.assertEqual(tools.identify_request("Abra Paint, por favor."), ("paint",))
        for request in ("Não abra a calculadora", "Abra calc.exe", "Abra Paint e inicie Calculadora",
                        "Abra o Paint arquivo.txt", "abrir C:\\pasta", "Abra a calculadora & echo"):
            self.assertIn(tools.identify_request(request), ((), ("unknown",)))

    def test_spoken_greeting_preserves_command_boundaries(self):
        for text in ("Ei nully abra a calculadora.", "Ei, Nuli, abra a calculadora!",
                     "Em Nul, abra a calculadora.", "Em Null, abra a calculadora.",
                     "Ei Nú-li! Por favor, abra a calculadora"):
            self.assertEqual(tools.identify_request(text), ("calculadora",))
        for text in ("Ei Nully, não abra a calculadora", "Ei Nully abra a calculadora e abra o Paint",
                     "Em Nul, não abra a calculadora", "Em Null, abra a calculadora /extra",
                     "Ei Nully, abra a calculadora /extra"):
            self.assertIn(tools.identify_request(text), ((), ("unknown",)))

    def test_policy_denials_and_default_simulation(self):
        for policy in (tools.Policy(), tools.Policy(0), tools.Policy(1, False),
                       tools.Policy(2, False), tools.Policy(6, False, self.policy.allowed)):
            tools.run("calculadora", policy, self.folder, confirmed=True)
        tools.run("calculadora", self.policy, self.folder)
        self.launch.assert_not_called()
        self.assertEqual(self.events(), ["simulation", "denied", "denied", "denied", "denied", "cancelled"])

    def test_no_launch_without_audit(self):
        with patch.object(tools, "record", side_effect=PermissionError):
            reply = tools.run("calculadora", self.policy, self.folder, confirmed=True)
        self.assertIn("bloqueada", reply)
        self.launch.assert_not_called()

    def test_untrusted_text_does_not_reach_log(self):
        tools.run("conteúdo privado", self.policy, self.folder, confirmed=True)
        self.assertEqual(self.events(), ["unknown"])
        event = json.loads((self.folder / "acoes.jsonl").read_text())
        self.assertEqual(event["tool"], "unknown")
        self.assertEqual(set(event), {"utc", "tool", "level", "result"})
        self.launch.assert_not_called()

    def test_fixed_executable_and_process_results(self):
        path = self.folder / "calc.exe"
        with patch.object(tools, "system_app", return_value=path), patch.object(tools.time, "sleep"):
            for code, event in ((None, "running"), (0, "unverified"), (1, "failed")):
                self.launch.return_value.poll.return_value = code
                tools.run("calculadora", self.policy, self.folder, confirmed=True)
                self.launch.assert_called_with([str(path)], cwd=str(self.folder), shell=False)
                self.assertEqual(self.events()[-2:], ["start", event])

    def test_missing_application(self):
        with patch.object(tools, "system_app", side_effect=FileNotFoundError):
            tools.run("calculadora", self.policy, self.folder, confirmed=True)
        self.assertEqual(self.events(), ["start", "error"])
        self.launch.assert_not_called()

    def test_packaged_paint_only_uses_fixed_target(self):
        policy = tools.Policy(2, False, frozenset({"paint"}))
        with patch.object(tools, "system_app", side_effect=FileNotFoundError), patch.object(
            tools.os, "startfile", create=True
        ) as open_app:
            tools.run("paint", policy, self.folder)
            open_app.assert_not_called()
            tools.run("paint", policy, self.folder, confirmed=True)
            open_app.assert_called_once_with(r"shell:AppsFolder\Microsoft.Paint_8wekyb3d8bbwe!App")
        self.assertEqual(self.events()[-1], "unverified")
        self.launch.assert_not_called()

    def test_query_requires_level_one(self):
        with patch.object(tools.shutil, "disk_usage") as disk:
            tools.run("disk", tools.Policy(0), self.folder)
            disk.assert_not_called()
        self.assertIn("horas", tools.run("clock", tools.Policy(), self.folder))
        self.assertEqual(self.events(), ["denied", "start", "ok"])

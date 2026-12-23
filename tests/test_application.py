"""Integração entre a interface existente e os novos controles de voz."""

import sys
import base64
import gc
import tempfile
import time
import unittest
from pathlib import Path
from threading import Event
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import Nully as app
from nully.voice import Microphone
from nully.voice_ui import VoicePanel


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


class ApplicationTests(unittest.TestCase):
    def test_basic_portable_has_no_capture_or_model_download(self) -> None:
        def check(window, widgets):
            panel = next(w for w in widgets if isinstance(w, VoicePanel))
            self.assertTrue(panel.disabled)
            self.assertIn("somente entrada por texto", panel.status.get())
            self.assertFalse(any(isinstance(w, app.ttk.Button) for w in descendants(panel)))
            panel.service = MagicMock()
            panel.refresh()
            panel.start()
            panel.start(activation=True)
            panel.prepare()
            window.update_idletasks()
            self.assertFalse(panel.busy)
            self.assertIsNone(panel.worker)
            panel.service.list_microphones.assert_not_called()
            panel.service.capture.assert_not_called()
            panel.service.prepare_model.assert_not_called()

        self.exercise(check, portable=True)

    def test_day_end_question_without_ollama(self) -> None:
        def check(window, widgets):
            entry, output = [w for w in widgets if isinstance(w, app.tk.Text)]
            buttons = {w["text"]: w for w in widgets if isinstance(w, (app.ttk.Button, app.ttk.Checkbutton))}
            buttons["Falar respostas"].invoke()
            entry.insert("1.0", "Quantas horas faltam para o final do dia?")
            with patch.object(app, "conversar", side_effect=ConnectionRefusedError) as chat:
                buttons["Perguntar à Nully"].invoke()
                window.after(500, window.quit)
                app.tk.Misc.mainloop(window)
                self.assertIn("para a meia-noite.", output.get("1.0", "end-1c"))
                chat.assert_not_called()

        self.exercise(check)

    @unittest.skipUnless(sys.platform == "win32", "Bandeja do Windows")
    def test_tray_waits_for_audio_and_skips_cancelled_input(self) -> None:
        def check(window, widgets):
            panel = next(w for w in widgets if isinstance(w, VoicePanel))
            entry = next(w for w in widgets if isinstance(w, app.tk.Text))
            panel.service = MagicMock()
            panel.service.list_microphones.return_value = []
            panel.devices = [Microphone(1, "Entrada fictícia")]
            panel.device_box.configure(values=["Entrada fictícia"])
            panel.device_box.current(0)
            started, release = Event(), Event()

            def capture(*args, **kwargs):
                started.set()
                release.wait(3)
                return b""

            panel.service.capture.side_effect = capture
            panel.service.transcribe.return_value = "texto tardio"
            panel.service.recognizes_name.return_value = True
            icon = MagicMock(action="")
            with patch("nully.tray.create_icon", return_value=icon) as create:
                try:
                    panel.start(activation=activation)
                    self.assertTrue(started.wait(2))
                    window.tk.call(window.protocol("WM_DELETE_WINDOW"))
                    self.assertTrue(panel.cancel_event.is_set())
                    self.assertTrue(panel.stop_event.is_set())
                    self.assertFalse(panel.can_record())
                    create.assert_not_called()
                finally:
                    release.set()
                deadline = time.monotonic() + 3
                while not create.called and time.monotonic() < deadline:
                    window.update()
                    time.sleep(0.01)
                create.assert_called_once()
                self.assertFalse(panel.busy)
                self.assertEqual(entry.get("1.0", "end-1c"), "")
                panel.start()
                panel.service.capture.assert_called_once()
                panel.service.transcribe.assert_not_called()
                panel.service.recognizes_name.assert_not_called()
                icon.action = "open"
                window.after(250, window.quit)
                app.tk.Misc.mainloop(window)
                self.assertTrue(panel.can_record())
                icon.close.assert_called_once()

        for activation in (False, True):
            with self.subTest(activation=activation):
                self.exercise(check)

    @unittest.skipUnless(sys.platform == "win32", "Bandeja do Windows")
    def test_close_to_tray_preserves_input_and_blocks_capture(self) -> None:
        def check(window, widgets):
            entry = next(w for w in widgets if isinstance(w, app.tk.Text))
            panel = next(w for w in widgets if isinstance(w, VoicePanel))
            entry.insert("1.0", "Rascunho fictício")
            icon = MagicMock(action="")
            with patch("nully.tray.create_icon", return_value=icon):
                window.tk.call(window.protocol("WM_DELETE_WINDOW"))
                self.assertFalse(panel.can_record())
                self.assertEqual(window.state(), "withdrawn")
                icon.action = "open"
                window.after(250, window.quit)
                app.tk.Misc.mainloop(window)
                self.assertTrue(panel.can_record())
                self.assertEqual(entry.get("1.0", "end-1c"), "Rascunho fictício")
                icon.close.assert_called_once()
                self.assertNotEqual(window.state(), "withdrawn")

        self.exercise(check)

    def test_tool_permissions_reset_on_restart(self) -> None:
        def controls(window, widgets):
            next(w for w in widgets if isinstance(w, app.ttk.Button)
                 and w["text"].startswith("Ferramentas")).invoke()
            dialog = window.grab_current()
            self.assertIsInstance(dialog, app.tk.Toplevel)
            return {w["text"]: w for w in descendants(dialog)
                    if isinstance(w, (app.ttk.Button, app.ttk.Checkbutton, app.ttk.Radiobutton))}

        simulate = "Simular abertura sem iniciar aplicativos"

        def authorize(window, widgets):
            panel = controls(window, widgets)
            panel["2 · Consultas e abertura com confirmação"].invoke()
            panel[simulate].invoke()
            panel["Calculadora"].invoke()
            panel["Aplicar"].invoke()
            panel = controls(window, widgets)
            self.assertTrue(panel["Calculadora"].instate(["selected"]))
            self.assertFalse(panel[simulate].instate(["selected"]))
            panel["Cancelar"].invoke()

        def verify(window, widgets):
            panel = controls(window, widgets)
            self.assertTrue(panel["1 · Horário e espaço livre"].instate(["selected"]))
            self.assertTrue(panel[simulate].instate(["selected"]))
            for label, _ in app.tools.APPS.values():
                self.assertFalse(panel[label].instate(["selected"]), label)
            panel["Cancelar"].invoke()

        remember = "Lembrar configurações neste computador"

        def toggle(window, widgets):
            panel = controls(window, widgets)
            enabled = panel[remember].instate(["selected"])
            if enabled:
                self.assertTrue(panel["2 · Consultas e abertura com confirmação"].instate(["selected"]))
                self.assertTrue(panel["Calculadora"].instate(["selected"]))
                self.assertFalse(panel[simulate].instate(["selected"]))
            else:
                panel["2 · Consultas e abertura com confirmação"].invoke()
                panel[simulate].invoke()
                panel["Calculadora"].invoke()
            panel[remember].invoke()
            panel["Aplicar"].invoke()
            window.after(350, window.quit)
            app.tk.Misc.mainloop(window)
            self.assertIsNone(window.grab_current())
            states.append(enabled)

        states = []
        self.exercise(authorize, verify, toggle, toggle, verify)
        self.assertEqual(states, [False, True])

    def test_tool_request_requires_user_input_and_confirmation(self):
        def check(window, widgets):
            entry, output = [w for w in widgets if isinstance(w, app.tk.Text)]
            buttons = {w["text"]: w for w in widgets if isinstance(w, app.ttk.Button)}
            next(w for w in widgets if isinstance(w, app.ttk.Checkbutton)).invoke()
            ask = buttons["Perguntar à Nully"]
            entry.insert("1.0", "Abra a calculadora")
            buttons["Salvar nota"].invoke()
            with patch.object(app.tools, "run_request") as run:
                ask.invoke()
                run.assert_not_called()
            entry.insert("1.0", "Em Nul, abra a calculadora.")
            def wait():
                window.after(350, window.quit)
                app.tk.Misc.mainloop(window)
            with patch.object(app, "conversar", side_effect=ConnectionRefusedError) as chat, patch.object(app.tools.subprocess, "Popen") as launch:
                ask.invoke()
                wait()
                self.assertIn("Simulação", output.get("1.0", "end-1c"))
                policy = app.tools.Policy(2, False, frozenset({"calculadora"}))
                with patch.object(app.tools_ui, "configure", side_effect=lambda w,p,save,folder: save(policy)):
                    next(b for k,b in buttons.items() if k.startswith("Ferramentas")).invoke()
                with patch.object(app.messagebox, "askyesno", return_value=False) as confirm:
                    ask.invoke()
                    wait()
                    confirm.assert_called_once()
                self.assertIn("cancelada", output.get("1.0", "end-1c"))
                entry.delete("1.0", "end")
                entry.insert("1.0", "Nully, abra a Calculadora, o Bloco de Notas e o Paint")
                policy = app.tools.Policy(2, False, frozenset(app.tools.APPS))
                with patch.object(app.tools_ui, "configure", side_effect=lambda w,p,save,folder: save(policy)):
                    next(b for k,b in buttons.items() if k.startswith("Ferramentas")).invoke()
                with patch.object(app.messagebox, "askyesno", return_value=False) as confirm:
                    ask.invoke()
                    wait()
                    confirm.assert_called_once()
                    self.assertEqual(confirm.call_args.kwargs["default"], "no")
                    for label, _ in app.tools.APPS.values():
                        self.assertIn(label, confirm.call_args.args[1])
                self.assertIn("Lista cancelada", output.get("1.0", "end-1c"))
                with patch.object(app.messagebox, "askyesno", return_value=True) as confirm, patch.object(
                    app.tools, "run_request", return_value="Execução simulada"
                ) as execute:
                    ask.invoke()
                    wait()
                    confirm.assert_called_once()
                    execute.assert_called_once()
                    self.assertEqual(execute.call_args.args[0], ("calculadora", "bloco de notas", "paint"))
                    self.assertIs(execute.call_args.kwargs["confirmed"], True)
                launch.assert_not_called()
                chat.assert_not_called()
        self.exercise(check)

    def test_memory_modes_and_history_isolation(self):
        def check(window, widgets):
            entry, output = [w for w in widgets if isinstance(w, app.tk.Text)]
            buttons = {w["text"]: w for w in widgets if isinstance(w, app.ttk.Button)}
            mode = next(w for w in widgets if isinstance(w, app.ttk.Combobox) and w.get() == "Assistido")
            next(w for w in widgets if isinstance(w, app.ttk.Checkbutton)).invoke()
            entry.insert("1.0", "Projeto de irrigação na terça")
            buttons["Salvar nota"].invoke()
            buttons["Nova conversa"].invoke()
            entry.insert("1.0", "Qual projeto?")
            with patch.object(app.messagebox, "askyesnocancel") as confirm, patch.object(
                app, "conversar", return_value="Resposta fictícia"
            ) as chat:
                def ask():
                    buttons["Perguntar à Nully"].invoke()
                    window.after(300, window.quit)
                    app.tk.Misc.mainloop(window)

                confirm.return_value = None
                ask()
                chat.assert_not_called()
                self.assertEqual(entry.get("1.0", "end-1c"), "Qual projeto?")
                confirm.return_value = True
                ask()
                self.assertIn("terça", chat.call_args.args[2])
                entry.insert("1.0", "Qual projeto?")
                confirm.return_value = False
                ask()
                self.assertEqual(chat.call_args.args[1:], ([], "Qual projeto?"))
                mode.set("Manual")
                entry.insert("1.0", "Qual projeto?")
                ask()
                self.assertNotIn("terça", chat.call_args.args[2])
                mode.set("Automático")
                entry.insert("1.0", "Qual projeto?")
                ask()
                self.assertNotIn("terça", chat.call_args.args[2])
                self.assertEqual(confirm.call_count, 3)
        self.exercise(check)

    def test_suggestion_requires_explicit_inclusion(self):
        def check(window, widgets):
            entry, output = [w for w in widgets if isinstance(w, app.tk.Text)]
            buttons = {w["text"]: w for w in widgets if isinstance(w, app.ttk.Button)}
            entry.insert("1.0", "Projeto fictício de irrigação")
            buttons["Salvar nota"].invoke()
            buttons["Nova conversa"].invoke()
            entry.insert("1.0", "Qual projeto?")
            window.geometry("820x820+30000+30000")
            window.deiconify()
            window.update()
            buttons["Gerenciar memórias"].invoke()
            dialog = next(w for w in window.winfo_children() if isinstance(w, app.tk.Toplevel))
            items = list(descendants(dialog))
            results = next(w for w in items if isinstance(w, app.tk.Listbox))
            self.assertEqual(results.size(), 1)
            dialog.geometry("680x530+30000+30000")
            window.update()
            results.selection_set(0)
            results.event_generate("<<ListboxSelect>>")
            editor = next(w for w in items if isinstance(w, app.tk.Text))
            self.assertIn("irrigação", editor.get("1.0", "end-1c"))
            buttons["Gerar prévia"].invoke()
            self.assertEqual(output.get("1.0", "end-1c"), "Qual projeto?")
            next(w for w in items if isinstance(w, app.ttk.Button) and w["text"] == "Incluir no contexto").invoke()
            buttons["Gerar prévia"].invoke()
            self.assertIn("irrigação", output.get("1.0", "end-1c"))
            buttons["Gerenciar memórias"].invoke()
            dialog = next(w for w in window.winfo_children() if isinstance(w, app.tk.Toplevel))
            dialog.geometry("680x530+30000+30000")
            window.update()
            items = list(descendants(dialog))
            results = next(w for w in items if isinstance(w, app.tk.Listbox))
            results.selection_set(0)
            results.event_generate("<<ListboxSelect>>")
            next(w for w in items if isinstance(w, app.tk.Text)).insert("end", " revisado")
            next(w for w in items if isinstance(w, app.ttk.Combobox)).set("Operacional")
            next(w for w in items if isinstance(w, app.ttk.Checkbutton)).invoke()
            next(w for w in items if isinstance(w, app.ttk.Button) and w["text"] == "Salvar edição").invoke()
            buttons["Gerar prévia"].invoke()
            self.assertIn("irrigação revisado", output.get("1.0", "end-1c"))
            buttons["Nova conversa"].invoke()
            mode = next(w for w in widgets if isinstance(w, app.ttk.Combobox) and w.get() == "Assistido")
            mode.set("Automático")
            entry.insert("1.0", "Qual projeto?")
            buttons["Gerar prévia"].invoke()
            self.assertIn("irrigação revisado", output.get("1.0", "end-1c"))
            next(w for w in widgets if isinstance(w, app.ttk.Checkbutton)).invoke()
            with patch.object(app, "conversar", return_value="Resposta") as chat:
                buttons["Perguntar à Nully"].invoke()
                window.after(300, window.quit)
                app.tk.Misc.mainloop(window)
                self.assertIn("irrigação revisado", chat.call_args.args[2])
                self.assertTrue(any(isinstance(w, app.ttk.Label) and
                                    w.cget("text") == "Notas na última resposta: 1" for w in widgets))
        self.exercise(check)

    def test_display_hides_markers_but_preserves_source(self):
        def check(window, widgets):
            output = [w for w in widgets if isinstance(w, app.tk.Text)][1]
            source = 'A capital da Itália é **Roma**. *Teste* e 2 * 3.'
            app.exibir_resposta(output, source)
            visible = output.tk.call(output._w, 'get', '-displaychars', '1.0', 'end-1c')
            self.assertEqual(visible, 'A capital da Itália é Roma. Teste e 2 * 3.')
            self.assertEqual(output.get('1.0', 'end-1c'), source)
            self.assertEqual(output.get(*output.tag_ranges('bold')), 'Roma')
        self.exercise(check)

    def test_speech_receives_plain_text_for_both_voices(self):
        with patch.object(app.subprocess, "run") as run:
            for voice in app.VOZES:
                app.falar(voice, "A capital da Itália é **Roma**.", teste=True)
                spoken = base64.b64decode(run.call_args.kwargs["input"]).decode()
                self.assertEqual(spoken, "A capital da Itália é Roma.")

    def test_emphasis_preserves_operators_and_identifiers(self):
        text = "*Teste* e __outro__ com 2 * 3 * 4, a*b*c e nome__de__arquivo."
        self.assertEqual(app.texto_para_fala(text),
                         "Teste e outro com 2 * 3 * 4, a*b*c e nome__de__arquivo.")

    def tearDown(self):
        # Objetos Tcl de janelas já encerradas devem ser coletados na thread Tk.
        gc.collect()

    def exercise(self, *callbacks, portable: bool = False):
        def run(window):
            window.withdraw()
            try:
                callback(window, list(descendants(window)))
            finally:
                window.destroy()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            for callback in callbacks:
                with app.closing(app.banco(path)) as db, patch.object(app.tk.Tk, "mainloop", run):
                    app.iniciar(db, path, portable=portable)

    def test_transcript_preserves_input_and_capture_blocks_send(self):
        def check(window, widgets):
            entry = next(w for w in widgets if isinstance(w, app.tk.Text))
            panel = next(w for w in widgets if isinstance(w, VoicePanel))
            ask = next(w for w in widgets if isinstance(w, app.ttk.Button) and w["text"] == "Perguntar à Nully")
            entry.insert("1.0", "Pedido digitado")
            panel.deliver("Complemento ditado")
            self.assertEqual(entry.get("1.0", "end-1c"), "Pedido digitado\nComplemento ditado")
            panel.busy = True
            with patch.object(app, "conversar") as conversation:
                ask.invoke()
                conversation.assert_not_called()
        self.exercise(check)

    def test_real_ui_wiring_blocks_microphone_while_speaking(self):
        release = Event()
        def check(window, widgets):
            panel = next(w for w in widgets if isinstance(w, VoicePanel))
            button = next(w for w in widgets if isinstance(w, app.ttk.Button) and w["text"] == "Testar voz")
            panel.service = MagicMock()
            panel.devices = [Microphone(1, "Entrada fictícia")]
            panel.device_box.configure(values=["Entrada fictícia"])
            panel.device_box.current(0)
            with patch.object(app, "falar", side_effect=lambda *args: release.wait(2)):
                try:
                    button.invoke()
                    panel.start()
                    panel.service.capture.assert_not_called()
                    self.assertFalse(panel.can_record())
                finally:
                    release.set()
                deadline = time.monotonic() + 3
                while not panel.can_record() and time.monotonic() < deadline:
                    window.update()
                    time.sleep(0.01)
                self.assertTrue(panel.can_record())
        self.exercise(check)

    def test_existing_database_retains_notes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with app.closing(app.banco(path)) as db:
                app.guardar(db, "Nota fictícia de compatibilidade")
            with app.closing(app.banco(path)) as db:
                self.assertEqual(db.execute("SELECT texto FROM notas").fetchall(), [("Nota fictícia de compatibilidade",)])


if __name__ == "__main__":
    unittest.main()

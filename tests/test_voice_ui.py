import sys
import gc
import time
import tkinter as tk
import unittest
from pathlib import Path
from threading import Event
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nully.voice import Microphone
from nully.voice_ui import VoicePanel


class PanelTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.service = MagicMock()
        self.service.list_microphones.return_value = [Microphone(7, "Entrada fictícia", True)]
        self.service.transcribe.return_value = "Texto para revisar"
        self.deliver = MagicMock()
        self.panel = VoicePanel(self.root, deliver=self.deliver, can_record=lambda: True, service=self.service)
    def tearDown(self):
        self.panel.close()
        if self.panel.worker is not None:
            self.panel.worker.join(timeout=3)
            self.assertFalse(self.panel.worker.is_alive())
        self.root.destroy()
        self.panel = None
        self.root = None
        gc.collect()

    def pump(self):
        deadline = time.monotonic() + 3
        while self.panel.busy and time.monotonic() < deadline:
            self.root.update()
            time.sleep(0.01)
        self.assertFalse(self.panel.busy)

    def select_device(self):
        self.panel.refresh()
        self.pump()

    def test_startup_never_captures(self):
        self.service.list_microphones.return_value = [
            Microphone(0, "Outra"), Microphone(7, "Padrão", True)
        ]
        self.root.update_idletasks()
        self.pump()
        self.assertEqual(self.panel.device_box.current(), 1)
        self.service.capture.assert_not_called()

    def test_missing_default_requires_manual_choice(self):
        self.service.list_microphones.return_value = [Microphone(3, "Outra")]
        self.select_device()
        self.assertEqual(self.panel.device_box.current(), -1)
        self.panel.start()
        self.service.capture.assert_not_called()

    def test_requires_device(self):
        self.panel.start()
        self.service.capture.assert_not_called()

    def test_wake_once_delivers_only_command(self):
        self.select_device()
        self.service.capture.side_effect = [b"name", b"command"]
        self.service.recognizes_name.return_value = True
        self.panel.wake_button.invoke()
        self.pump()
        self.service.recognizes_name.assert_called_once_with(b"name", self.panel.cancel_event)
        self.service.transcribe.assert_called_once_with(b"command", self.panel.cancel_event)
        self.assertEqual(self.service.capture.call_count, 2)
        self.deliver.assert_called_once_with("Texto para revisar")

    def test_rejected_name_never_records_command(self):
        self.select_device()
        self.service.recognizes_name.return_value = False
        self.panel.wake_button.invoke()
        self.pump()
        self.service.capture.assert_called_once()
        self.deliver.assert_not_called()

    def test_cancel_while_checking_name(self):
        self.select_device()
        release = Event()
        self.service.recognizes_name.side_effect = lambda *_: release.wait(2)
        self.panel.wake_button.invoke()
        self.panel.cancel()
        release.set()
        self.pump()
        self.service.capture.assert_called_once()
        self.deliver.assert_not_called()

    def test_refresh_preserves_selection_when_list_order_changes(self):
        selected = Microphone(9, "Entrada escolhida")
        other = Microphone(7, "Outra entrada")
        self.service.list_microphones.return_value = [other, selected]
        self.select_device()
        self.panel.device_box.current(1)
        self.service.list_microphones.return_value = [selected, Microphone(7, "Outra entrada", True)]
        self.select_device()
        self.assertEqual(self.panel.devices[self.panel.device_box.current()], selected)

    def test_removed_or_renamed_device_requires_new_selection(self):
        self.select_device()
        self.service.list_microphones.return_value = [Microphone(7, "Outro dispositivo no mesmo índice")]
        self.select_device()
        self.assertEqual(self.panel.device_box.current(), -1)
        self.select_device()
        self.assertEqual(self.panel.device_box.current(), -1)
        self.panel.start()
        self.service.capture.assert_not_called()

    def test_failed_refresh_clears_stale_devices(self):
        self.select_device()
        self.service.list_microphones.side_effect = OSError("Desconectado")
        self.select_device()
        self.assertEqual(self.panel.devices, [])
        self.panel.start()
        self.service.capture.assert_not_called()

    def test_empty_refresh_clears_selection(self):
        self.select_device()
        self.service.list_microphones.return_value = []
        self.select_device()
        self.assertEqual(self.panel.device_box.current(), -1)
        self.panel.start()
        self.service.capture.assert_not_called()

    def test_cancelled_refresh_does_not_reuse_previous_devices(self):
        self.select_device()
        release = Event()
        self.service.list_microphones.side_effect = lambda: (release.wait(2), [Microphone(8, "Entrada")])[1]
        self.panel.refresh()
        self.panel.cancel()
        release.set()
        self.pump()
        self.assertEqual(self.panel.devices, [])

    def test_speaking_blocks_capture(self):
        self.select_device()
        self.panel.can_record = lambda: False
        self.panel.start()
        self.service.capture.assert_not_called()

    def test_transcript_is_delivered_for_review(self):
        self.select_device()
        self.panel.start()
        self.pump()
        self.assertEqual(self.service.capture.call_args.args[0], 7)
        self.deliver.assert_called_once_with("Texto para revisar")

    def test_cancel_discards_pending_result(self):
        self.select_device()
        release = Event()
        self.service.capture.side_effect = lambda *args: release.wait(2)
        self.panel.start()
        self.panel.cancel()
        release.set()
        self.pump()
        self.deliver.assert_not_called()

    def test_declined_download_does_not_connect(self):
        with patch("nully.voice_ui.messagebox.askyesno", return_value=False):
            self.panel.prepare()
        self.service.prepare_model.assert_not_called()

    def test_error_is_recoverable(self):
        self.select_device()
        self.service.capture.side_effect = RuntimeError("simulação")
        self.panel.start()
        self.pump()
        self.assertEqual(str(self.panel.start_button["state"]), "normal")
        self.deliver.assert_not_called()

    def test_close_signals_cancel(self):
        self.panel.close()
        self.assertTrue(self.panel.cancel_event.is_set())
        self.assertTrue(self.panel.stop_event.is_set())


if __name__ == "__main__":
    unittest.main()

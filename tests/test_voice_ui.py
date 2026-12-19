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
        self.service.list_microphones.return_value = [Microphone(7, "Entrada fictícia")]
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
        self.service.capture.assert_not_called()
        self.service.list_microphones.assert_not_called()

    def test_requires_device(self):
        self.panel.start()
        self.service.capture.assert_not_called()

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

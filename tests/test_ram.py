import sys
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nully import ram
from nully.voice import VoiceService
from nully.voice_ui import VoicePanel


class RamTests(unittest.TestCase):
    def test_threshold_includes_exactly_ten_percent(self) -> None:
        self.assertFalse(ram.Usage(99, 1000).high)
        self.assertTrue(ram.Usage(100, 1000).high)
        self.assertTrue(ram.Usage(101, 1000).high)

    def test_release_only_when_idle_and_loaded(self) -> None:
        service = VoiceService()
        panel = Mock(busy=False, closed=False, service=service)
        VoicePanel.release_idle_model(panel)
        panel._launch.assert_not_called()
        service._model = object()
        panel.busy = True
        VoicePanel.release_idle_model(panel)
        panel._launch.assert_not_called()
        panel.busy = False
        VoicePanel.release_idle_model(panel)
        panel._launch.assert_called_once_with("release", service.release_model)
        service.release_model()
        self.assertFalse(service.model_loaded)

    def test_optional_sampling_and_failures(self) -> None:
        window = tk.Tk()
        self.addCleanup(window.destroy)
        window.withdraw()
        release = Mock()
        monitor = ram.Monitor(window, release)
        with patch.object(ram, "measure", side_effect=[
            ram.Usage(10, 1000), OSError(), ram.Usage(100, 1000)
        ]) as measure:
            self.assertFalse(monitor.enabled.get())
            measure.assert_not_called()
            for text, hits in (("1,00%", 0), ("indisponível", 0), ("Atenção", 1)):
                monitor.enabled.set(True)
                monitor.toggle()
                deadline = time.monotonic() + 2
                while not monitor.indicator["text"] and time.monotonic() < deadline:
                    window.update()
                    time.sleep(0.01)
                self.assertIn(text, monitor.indicator["text"])
                self.assertEqual(release.call_count, hits)
                monitor.enabled.set(False)
                monitor.toggle()
                self.assertIsNone(monitor.timer)
                self.assertEqual(monitor.indicator["text"], "")

    @unittest.skipUnless(sys.platform == "win32", "Contadores do Windows")
    def test_native_measurement(self) -> None:
        sample = ram.measure()
        self.assertGreater(sample.installed, 0)
        self.assertGreater(sample.resident, 0)

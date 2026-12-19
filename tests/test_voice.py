"""Testes determinísticos: nenhum microfone ou serviço externo é utilizado."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nully.voice import Cancelled, CapturePolicy, SilenceGate, VoiceError, VoiceService


class SilenceTests(unittest.TestCase):
    def test_initial_silence_stops(self):
        gate = SilenceGate(CapturePolicy())
        self.assertFalse(gate.feed(0, 7))
        self.assertTrue(gate.feed(0, 1))
        self.assertFalse(gate.heard_sound)

    def test_speech_then_silence(self):
        gate = SilenceGate(CapturePolicy())
        self.assertFalse(gate.feed(0.1, 1))
        self.assertFalse(gate.feed(0, 1))
        self.assertTrue(gate.feed(0, 1))

    def test_continuous_noise_is_bounded(self):
        gate = SilenceGate(CapturePolicy())
        self.assertTrue(gate.feed(0.1, 30))

    def test_invalid_policy(self):
        for kwargs in ({"max_seconds": 0}, {"max_seconds": 90}, {"rms_threshold": -1}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                CapturePolicy(**kwargs)


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.service = VoiceService(Path(self.temp.name))

    def test_list_excludes_outputs_and_incompatible_inputs_without_capture(self):
        sd = MagicMock()
        sd.PortAudioError = type("PortAudioError", (Exception,), {})
        sd.query_hostapis.return_value = [{"name": "API fictícia"}]
        sd.query_devices.return_value = [
            {"name": "Saída", "hostapi": 0, "max_input_channels": 0},
            {"name": "Compatível", "hostapi": 0, "max_input_channels": 1},
            {"name": "Incompatível", "hostapi": 0, "max_input_channels": 1},
        ]
        sd.check_input_settings.side_effect = [None, sd.PortAudioError()]
        sd.default.device = (1, 0)
        with patch("nully.voice._audio_modules", return_value=(MagicMock(), sd)):
            microphones = self.service.list_microphones()
        self.assertEqual([(m.index, m.name) for m in microphones], [(1, "Compatível (API fictícia)")])
        self.assertEqual(sd.check_input_settings.call_count, 2)
        self.assertTrue(microphones[0].is_default)
        sd.InputStream.assert_not_called()

    def test_unexpected_device_query_failure_is_not_hidden(self):
        sd = MagicMock()
        sd.query_hostapis.side_effect = OSError("Dispositivo indisponível")
        with patch("nully.voice._audio_modules", return_value=(MagicMock(), sd)):
            with self.assertRaises(VoiceError):
                self.service.list_microphones()
        sd.InputStream.assert_not_called()

    def test_missing_model_does_not_open_stream(self):
        with patch("nully.voice._audio_modules") as modules:
            modules.return_value = (MagicMock(), MagicMock())
            with self.assertRaises(VoiceError):
                self.service.capture(0, Event(), Event(), lambda _: None)
            modules.return_value[1].InputStream.assert_not_called()

    def test_cancel_before_transcription(self):
        cancel = Event()
        cancel.set()
        with self.assertRaises(Cancelled):
            self.service.transcribe([], cancel)

    def test_cancel_before_capture_never_opens_device(self):
        cancel = Event()
        cancel.set()
        with patch("nully.voice._audio_modules") as modules:
            with self.assertRaises(Cancelled):
                self.service.capture(0, Event(), cancel, lambda _: None)
            modules.assert_not_called()

    def test_empty_audio_skips_model(self):
        self.assertEqual(self.service.transcribe([], Event()), "")

    def test_only_isolated_name_activates(self):
        with patch.object(self.service, "transcribe") as recognize:
            for text in ("", "Olá", "Nully, abra", "minha Nully", "Nullyx",
                         "nulai agora", "oi nuuli", "Nú-li, abra", "nula", "anule"):
                recognize.return_value = text
                self.assertFalse(self.service.recognizes_name([], Event()))
            for text in (" NULLY!", "Nulai.", "NUULI", "Nú-li", "Nu-li", "Nuli", "Nu\u0301li…"):
                with self.subTest(text=text):
                    recognize.return_value = text
                    self.assertTrue(self.service.recognizes_name([], Event()))

    def test_model_uses_cpu_offline_and_vad(self):
        model = MagicMock()
        model.return_value.transcribe.return_value = (iter([SimpleNamespace(text=" Olá ")]), None)
        with patch.dict(sys.modules, {"faster_whisper": SimpleNamespace(WhisperModel=model)}), patch.object(self.service, "model_ready", return_value=True):
            self.assertEqual(self.service.transcribe([0.1], Event()), "Olá")
        self.assertTrue(model.call_args.kwargs["local_files_only"])
        self.assertEqual(model.call_args.kwargs["compute_type"], "int8")
        self.assertEqual(model.return_value.transcribe.call_args.kwargs["language"], "pt")
        self.assertTrue(model.return_value.transcribe.call_args.kwargs["vad_filter"])

    def test_cancel_during_inference_discards_result(self):
        cancel = Event()
        def segments():
            cancel.set()
            yield SimpleNamespace(text="não entregar")
        self.service._model = MagicMock()
        self.service._model.transcribe.return_value = (segments(), None)
        with patch.dict(sys.modules, {"faster_whisper": MagicMock()}), patch.object(self.service, "model_ready", return_value=True):
            with self.assertRaises(Cancelled):
                self.service.transcribe([0.1], cancel)

    def test_capture_closes_stream_and_bounds_memory(self):
        import numpy as np
        device = MagicMock()
        stream = device.InputStream.return_value.__enter__.return_value
        stream.read.return_value = (np.full((1600, 1), 0.1, dtype="float32"), False)
        self.service.policy = CapturePolicy(max_seconds=1, initial_silence=1, trailing_silence=1)
        with patch("nully.voice._audio_modules", return_value=(np, device)), patch.object(self.service, "model_ready", return_value=True):
            audio = self.service.capture(3, Event(), Event(), lambda _: None)
        self.assertLessEqual(len(audio), 17600)
        self.assertEqual(device.InputStream.call_args.kwargs["device"], 3)
        device.InputStream.return_value.__exit__.assert_called_once()
        self.assertEqual(list(Path(self.temp.name).iterdir()), [])

    def test_overflow_closes_stream(self):
        import numpy as np
        device = MagicMock()
        device.InputStream.return_value.__enter__.return_value.read.return_value = (np.zeros((1600, 1)), True)
        with patch("nully.voice._audio_modules", return_value=(np, device)), patch.object(self.service, "model_ready", return_value=True):
            with self.assertRaises(VoiceError):
                self.service.capture(0, Event(), Event(), lambda _: None)
        device.InputStream.return_value.__exit__.assert_called_once()

    def test_cancelled_capture_releases_stream(self):
        import numpy as np
        device = MagicMock()
        cancel = Event()
        def read(_):
            cancel.set()
            return np.ones((1600, 1), dtype="float32"), False
        device.InputStream.return_value.__enter__.return_value.read.side_effect = read
        with patch("nully.voice._audio_modules", return_value=(np, device)), patch.object(self.service, "model_ready", return_value=True):
            with self.assertRaises(Cancelled):
                self.service.capture(0, Event(), cancel, lambda _: None)
        device.InputStream.return_value.__exit__.assert_called_once()


if __name__ == "__main__":
    unittest.main()

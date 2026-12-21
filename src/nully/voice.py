"""Captura limitada em RAM e transcrição offline. Não depende de Tkinter."""

from __future__ import annotations

import os
import time
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from threading import Event
from typing import Callable

SAMPLE_RATE = 16000
WAKE_NAMES = frozenset({"nully", "nulai", "nuuli", "nú-li", "nu-li", "núli", "nuli"})
MODEL_REPO = "Systran/faster-whisper-small"


class VoiceError(RuntimeError):
    """Erro recuperável e apropriado para exibição ao usuário."""


class Cancelled(Exception):
    """Operação cancelada; nenhum texto deve ser entregue."""


@dataclass(frozen=True)
class Microphone:
    index: int
    name: str
    is_default: bool = field(default=False, compare=False)


@dataclass(frozen=True)
class CapturePolicy:
    max_seconds: float = 30.0
    initial_silence: float = 8.0
    trailing_silence: float = 2.0
    rms_threshold: float = 0.008

    def __post_init__(self) -> None:
        if not (0 < self.initial_silence <= self.max_seconds <= 60):
            raise ValueError("Limites de captura inválidos")
        if not (0 < self.trailing_silence <= self.max_seconds):
            raise ValueError("Limite de silêncio inválido")
        if not 0 < self.rms_threshold < 1:
            raise ValueError("Limiar de áudio inválido")


class SilenceGate:
    """Limita duração e encerra após silêncio; VAD filtra a fala posteriormente."""

    def __init__(self, policy: CapturePolicy) -> None:
        self.policy = policy
        self.elapsed = 0.0
        self.quiet = 0.0
        self.heard_sound = False

    def feed(self, rms: float, seconds: float) -> bool:
        self.elapsed += seconds
        if rms >= self.policy.rms_threshold:
            self.heard_sound = True
            self.quiet = 0.0
        else:
            self.quiet += seconds
        return (
            self.elapsed >= self.policy.max_seconds
            or (not self.heard_sound and self.elapsed >= self.policy.initial_silence)
            or (self.heard_sound and self.quiet >= self.policy.trailing_silence)
        )


def model_directory() -> Path:
    return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Nully" / "models" / "whisper-small"


def _audio_modules():
    try:
        import numpy as np
        import sounddevice as sd
    except (ImportError, OSError) as exc:
        raise VoiceError('Instale a opção de voz: python -m pip install ".[voice]"') from exc
    return np, sd


class VoiceService:
    """Chamado serialmente por um único worker; o modelo é reutilizado em RAM."""

    def __init__(self, model_path: Path | None = None, policy: CapturePolicy | None = None) -> None:
        self.model_path = model_path if model_path is not None else model_directory()
        self.policy = policy or CapturePolicy()
        self._model = None

    def list_microphones(self) -> list[Microphone]:
        _, sd = _audio_modules()
        try:
            apis = sd.query_hostapis()
            default_input = sd.default.device[0]
            microphones = []
            for index, device in enumerate(sd.query_devices()):
                if device["max_input_channels"] <= 0:
                    continue
                try:
                    sd.check_input_settings(
                        device=index, channels=1, dtype="float32", samplerate=SAMPLE_RATE,
                    )
                except sd.PortAudioError:
                    continue
                microphones.append(Microphone(
                    index, f"{device['name']} ({apis[device['hostapi']]['name']})",
                    is_default=index == default_input,
                ))
            return microphones
        except Exception as exc:
            raise VoiceError("Não foi possível listar microfones. Verifique o áudio do Windows.") from exc

    @property
    def model_loaded(self) -> bool:
        return self._model is not None

    def release_model(self) -> None:
        """Libera a referência do Whisper sem remover os arquivos locais."""
        self._model = None

    def model_ready(self) -> bool:
        return all((self.model_path / f).is_file() for f in ("model.bin", "config.json", "tokenizer.json"))

    def prepare_model(self) -> None:
        """Única operação de rede de voz; acionada por confirmação explícita na UI."""
        try:
            from huggingface_hub import snapshot_download
        except ImportError as exc:
            raise VoiceError('Instale a opção de voz: python -m pip install ".[voice]"') from exc
        try:
            snapshot_download(
                MODEL_REPO,
                local_dir=str(self.model_path),
                allow_patterns=["model.bin", "config.json", "tokenizer.json", "vocabulary.*", "README.md"],
                token=False,
            )
        except Exception as exc:
            raise VoiceError("Download incompleto. Verifique a conexão e tente Preparar modelo novamente.") from exc

    def capture(self, device: int, stop: Event, cancel: Event, notify: Callable[[str], None],
                *, policy: CapturePolicy | None = None):
        if cancel.is_set() or stop.is_set():
            raise Cancelled()
        np, sd = _audio_modules()
        if not self.model_ready():
            raise VoiceError("Prepare o modelo antes de iniciar o microfone.")
        gate = SilenceGate(policy or self.policy)
        chunks = []
        block_size = SAMPLE_RATE // 10
        started = time.monotonic()
        try:
            sd.check_input_settings(device=device, channels=1, dtype="float32", samplerate=SAMPLE_RATE)
            if cancel.is_set() or stop.is_set():
                raise Cancelled()
            with sd.InputStream(device=device, channels=1, samplerate=SAMPLE_RATE, dtype="float32", blocksize=block_size) as stream:
                notify("recording")
                while not stop.is_set() and not cancel.is_set():
                    block, overflow = stream.read(block_size)
                    if overflow:
                        raise VoiceError("O áudio sofreu interrupção. Feche aplicativos pesados e tente novamente.")
                    chunks.append(block[:, 0].copy())
                    rms = float(np.sqrt(np.mean(block * block)))
                    if gate.feed(rms, len(block) / SAMPLE_RATE):
                        break
                    if time.monotonic() - started >= gate.policy.max_seconds:
                        break
        except (VoiceError, Cancelled):
            raise
        except Exception as exc:
            raise VoiceError("Não foi possível capturar áudio em 16 kHz. Confira a permissão do Windows e tente outra entrada, como MME.") from exc
        if cancel.is_set():
            raise Cancelled()
        if not chunks or not gate.heard_sound:
            return np.empty(0, dtype="float32")
        return np.concatenate(chunks)

    def recognizes_name(self, audio, cancel: Event) -> bool:
        text = self.transcribe(audio, cancel, activation=True)
        name = unicodedata.normalize("NFC", text.strip(" \t\r\n.,!?…").casefold())
        return name in WAKE_NAMES

    def transcribe(self, audio, cancel: Event, *, activation: bool = False) -> str:
        if cancel.is_set():
            raise Cancelled()
        if not len(audio):
            return ""
        if not self.model_ready():
            raise VoiceError("Modelo local ausente. Use Preparar modelo.")
        try:
            from faster_whisper import WhisperModel
            if self._model is None:
                self._model = WhisperModel(
                    str(self.model_path), device="cpu", compute_type="int8",
                    cpu_threads=min(6, os.cpu_count() or 1), local_files_only=True,
                )
            if cancel.is_set():
                raise Cancelled()
            options = dict(initial_prompt="O nome da assistente é Nully.", temperature=0.0) if activation else {}
            segments, _ = self._model.transcribe(
                audio, language="pt", beam_size=5, vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 500},
                condition_on_previous_text=False,
                **options,
            )
            texts = []
            for segment in segments:
                if cancel.is_set():
                    raise Cancelled()
                texts.append(segment.text.strip())
            if cancel.is_set():
                raise Cancelled()
            return " ".join(texts).strip()
        except Cancelled:
            raise
        except (ImportError, OSError) as exc:
            raise VoiceError("Não foi possível carregar o transcritor. Confira as dependências e o modelo local.") from exc
        except Exception as exc:
            raise VoiceError("A transcrição local falhou. Tente novamente ou prepare o modelo novamente.") from exc

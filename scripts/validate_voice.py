"""Integração real opt-in, com fala sintética fictícia e sem abrir microfone.

python scripts/validate_voice.py --download  # baixa o modelo antes de validar
python scripts/validate_voice.py             # usa somente o modelo já local
"""

import argparse
import base64
import io
import os
from pathlib import Path
import subprocess
import sys
from threading import Event
import time
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import Nully
from nully.voice import VoiceService


def synthetic_audio(voice: str, phrase: str = "A reunião começa às nove horas. Preciso organizar os documentos de amanhã.") -> bytes:
    # Reutiliza a síntese Windows, retornando WAV somente por pipe, sem reprodução.
    script = Nully.SCRIPT.split("$p=New-Object System.Media.SoundPlayer")[0] + r"""
$memory=New-Object System.IO.MemoryStream
$wav.CopyTo($memory)
$bytes=$memory.ToArray()
[Console]::OpenStandardOutput().Write($bytes,0,$bytes.Length)
$memory.Dispose()
$wav.Dispose()
$s.Dispose()
"""
    powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run(
        [str(powershell), "-NoProfile", "-NonInteractive", "-EncodedCommand",
         base64.b64encode(script.encode("utf-16le")).decode()],
        input=base64.b64encode(phrase.encode()), capture_output=True, check=True,
        env=dict(os.environ, NULLY_VOICE=voice), timeout=60,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    return result.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--wake", action="store_true", help="Testa o nome e saudações sintéticas")
    args = parser.parse_args()
    service = VoiceService()
    if args.download:
        print("Baixando modelo público para armazenamento local; nenhum áudio será enviado.", flush=True)
        service.prepare_model()
    if not service.model_ready():
        raise SystemExit("Modelo ausente. Prepare pela interface ou execute com --download.")
    from faster_whisper.audio import decode_audio
    import numpy as np
    for voice in Nully.VOZES:
        if args.wake:
            for phrase, expected in (("Nully!", True), ("Núli!", True), ("Bom dia.", False), ("Olá.", False)):
                sample = decode_audio(io.BytesIO(synthetic_audio(voice, phrase)), sampling_rate=16000)
                if service.recognizes_name(sample, Event()) != expected:
                    raise AssertionError(f"Ativação inesperada para {voice}: {phrase}")
            print(f"{voice}: ativação sintética OK", flush=True)
            continue
        audio = decode_audio(io.BytesIO(synthetic_audio(voice)), sampling_rate=16000)
        started = time.perf_counter()
        text = service.transcribe(audio, Event())
        elapsed = time.perf_counter() - started
        normalized = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
        if not (all(word in normalized for word in ("reuniao", "documentos", "amanha"))
                and ("nove" in normalized or "9" in normalized)):
            raise AssertionError(f"Transcrição sintética inesperada ({voice}): {text}")
        print(f"{voice}: áudio={len(audio)/16000:.2f}s; transcrição={elapsed:.2f}s; texto={text}", flush=True)
    if service.transcribe(np.zeros(16000, dtype="float32"), Event()):
        raise AssertionError("O silêncio produziu transcrição")
    print("Silêncio: nenhuma transcrição. Microfone não foi aberto.", flush=True)


if __name__ == "__main__":
    main()

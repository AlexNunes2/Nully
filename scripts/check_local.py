"""Diagnóstico opt-in sem captura de áudio nem acesso a memórias pessoais."""

import argparse
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import Nully
from nully.voice import VoiceService


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ollama", action="store_true", help="Testa contexto real dos dois modelos locais")
    args = parser.parse_args()
    import sounddevice as sd
    devices = VoiceService().list_microphones()
    valid = 0
    for device in devices:
        try:
            sd.check_input_settings(device=device.index, channels=1, dtype="float32", samplerate=16000)
            valid += 1
        except sd.PortAudioError:
            pass
    print(f"Entradas encontradas: {len(devices)}; compatíveis com mono 16 kHz: {valid}. Nenhuma captura.", flush=True)
    for voice in Nully.VOZES:
        Nully.falar(voice, "Olá, este é um teste local da Nully.", teste=True)
        print(f"Síntese {voice}: OK, sem reprodução sonora.", flush=True)
    if args.ollama:
        for model in Nully.MODELOS:
            started = time.perf_counter()
            prompt = "Neste teste fictício, minha cidade se chama Vale Azul. Responda somente entendido."
            answer = Nully.conversar(model, [], prompt)
            recall = Nully.conversar(model, [(prompt, answer)], "Qual cidade informei? Responda só o nome.")
            if "vale azul" not in recall.lower():
                raise AssertionError(f"Falha de contexto no modelo {model}")
            print(f"{model}: contexto real OK; duas consultas em {time.perf_counter()-started:.2f}s.", flush=True)


if __name__ == "__main__":
    main()

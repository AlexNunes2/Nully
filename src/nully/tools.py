"""Comandos locais explícitos. Nenhum argumento do pedido vai para o processo."""

import json
import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from types import MappingProxyType


APPS = MappingProxyType({
    "calculadora": ("Calculadora", "calc.exe"),
    "bloco de notas": ("Bloco de Notas", "notepad.exe"),
    "paint": ("Paint", "mspaint.exe"),
})
PAINT_TARGET = r"shell:AppsFolder\Microsoft.Paint_8wekyb3d8bbwe!App"
OPEN = re.compile(
    r"(?:(?:(?:ei,? )?(?:nully|n[uú]-?li)|em null?)[,!.]? )?"
    r"(?:por favor,? )?(?:abra|abrir|inicie|iniciar|pode abrir)"
    r"(?: (?:o|a))? (.+?)(?:,? por favor)?[.!?]?"
)


@dataclass(frozen=True)
class Policy:
    level: int = 1
    simulate: bool = True
    allowed: frozenset[str] = frozenset()

    def permits(self, key: str) -> bool:
        return self.level == 2 and key in APPS and key in self.allowed


def identify(text: str) -> str | None:
    request = " ".join(text.casefold().split())
    match = OPEN.fullmatch(request)
    if match:
        key = match.group(1)
        return key if key in APPS else "unknown"
    if "que horas" in request:
        return "clock"
    if "espaço livre" in request or "espaco livre" in request:
        return "disk"
    return None


def system_app(key: str) -> Path:
    import ctypes

    buffer = ctypes.create_unicode_buffer(32768)
    size = ctypes.windll.kernel32.GetSystemDirectoryW(buffer, len(buffer))
    if not 0 < size < len(buffer):
        raise OSError("Diretório do sistema indisponível")
    directory = Path(buffer.value).resolve(strict=True)
    executable = (directory / APPS[key][1]).resolve(strict=True)
    if executable.parent != directory or not executable.is_file():
        raise OSError("Aplicativo indisponível")
    return executable


def record(folder: Path, key: str, level: int, result: str) -> None:
    event = dict(utc=datetime.now(timezone.utc).isoformat(), tool=key, level=level, result=result)
    with (folder / "acoes.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event) + "\n")


def run(key: str, policy: Policy, folder: Path, *, confirmed: bool = False) -> str:
    if key not in APPS and key not in ("clock", "disk"):
        key = "unknown"

    def finish(result: str, message: str) -> str:
        try:
            record(folder, key, policy.level, result)
        except OSError:
            return message + " Falha ao registrar o resultado."
        return message

    if key == "unknown":
        return finish("unknown", "Pedido não reconhecido. Consulte Ferramentas para ver os aplicativos disponíveis.")
    if policy.level not in (1, 2):
        return finish("denied", "Ferramentas desativadas. Confira o nível em Ferramentas.")
    if key in APPS:
        label = APPS[key][0]
        if policy.simulate:
            return finish("simulation", f"Simulação: abrir {label}. Nenhum aplicativo foi iniciado.")
        if not policy.permits(key):
            return finish("denied", f"Para abrir {label}, escolha o nível 2 e autorize o aplicativo em Ferramentas.")
        if confirmed is not True:
            return finish("cancelled", "Abertura cancelada.")
    try:
        record(folder, key, policy.level, "start")
    except OSError:
        return "Ação bloqueada porque a auditoria local está indisponível."
    try:
        if key == "clock":
            return finish("ok", datetime.now().strftime("Agora são %H horas e %M minutos."))
        if key == "disk":
            free = shutil.disk_usage(folder).free / 2**30
            return finish("ok", f"O disco tem {free:.1f} gigabytes livres.")
        try:
            path = system_app(key)
        except FileNotFoundError:
            if key != "paint":
                raise
            os.startfile(PAINT_TARGET)
            return finish("unverified", "Pedido enviado ao Windows. Confira se a janela do Paint apareceu.")
        process = subprocess.Popen([str(path)], cwd=str(path.parent), shell=False)
    except OSError:
        return finish("error", "A ferramenta está indisponível. Confira a instalação e as permissões.")
    time.sleep(0.5)
    code = process.poll()
    if code is None:
        return finish("running", f"Processo de {label} iniciado. Confira a janela.")
    if code == 0:
        return finish("unverified", f"O Windows recebeu o pedido para abrir {label}. Confira se a janela apareceu.")
    return finish("failed", f"O processo de {label} terminou com erro.")

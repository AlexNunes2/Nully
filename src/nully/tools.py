"""Comandos locais explícitos. Nenhum argumento do pedido vai para o processo."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import MappingProxyType


APPS = MappingProxyType({
    "calculadora": ("Calculadora", "calc.exe"),
    "bloco de notas": ("Bloco de Notas", "notepad.exe"),
    "paint": ("Paint", "mspaint.exe"),
})
PAINT_TARGET = r"shell:AppsFolder\Microsoft.Paint_8wekyb3d8bbwe!App"
GREETING = r"(?:(?:(?:ei,? )?(?:nully|n[uú]-?li)|em null?)[,!.]? )?"
UNTIL_MIDNIGHT = re.compile(
    GREETING
    + r"(?:por favor,? )?(?:me (?:diga|diz) )?"
    r"(?:quantas horas(?: e minutos)?|quanto tempo|quanto) "
    r"(?:(?:falta(?:m|vam|va)?|restam?|temos|tenho) )?"
    r"(?:para|pra|pro|at[eé]) (?:o |a |à )?"
    r"(?:(?:fim|final) do dia(?: de hoje)?|meia[- ]noite|(?:terminar|acabar) o dia|dia (?:terminar|acabar))"
    r"(?:,? por favor)?[.?!]*"
)
OPEN = re.compile(
    GREETING +
    r"(?:por favor,? )?(?:abra|abrir|inicie|iniciar|pode abrir)"
    r"(?: (?:o|a))? (.+?)(?:,? por favor)?[.!?]?"
)


@dataclass(frozen=True)
class Policy:
    level: int = 1
    simulate: bool = True
    allowed: frozenset[str] = frozenset()
    remember: bool = False

    def permits(self, key: str) -> bool:
        return self.level == 2 and key in APPS and key in self.allowed


def load_policy(folder: Path) -> Policy:
    try:
        data = json.loads((folder / "ferramentas.json").read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) != {"level", "simulate", "allowed"}:
            return Policy()
        level, simulate, allowed = data["level"], data["simulate"], data["allowed"]
        if (type(level) is not int or level not in (0, 1, 2) or type(simulate) is not bool
                or not isinstance(allowed, list)
                or not all(isinstance(k, str) and k in APPS for k in allowed)):
            return Policy()
        return Policy(level, simulate, frozenset(allowed), remember=True)
    except (OSError, ValueError, RecursionError):
        return Policy()


def save_policy(folder: Path, policy: Policy) -> None:
    target = folder / "ferramentas.json"
    if not policy.remember:
        target.unlink(missing_ok=True)
        return
    with tempfile.NamedTemporaryFile(dir=folder, prefix=target.name, mode="w",
                                     encoding="utf-8", delete=False) as stream:
        temp = Path(stream.name)
    try:
        temp.write_text(json.dumps(dict(level=policy.level, simulate=policy.simulate,
                                        allowed=sorted(policy.allowed))), encoding="utf-8")
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)


def until_midnight(now: datetime) -> str:
    midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    minutes = int((midnight.timestamp() - now.timestamp()) // 60)
    if minutes < 1:
        return "Falta menos de um minuto para a meia-noite."
    hours, minutes = divmod(minutes, 60)
    parts = []
    if hours:
        parts.append("1 hora" if hours == 1 else f"{hours} horas")
    if minutes:
        parts.append("1 minuto" if minutes == 1 else f"{minutes} minutos")
    verb = "Falta" if hours + minutes == 1 else "Faltam"
    return f"{verb} {' e '.join(parts)} para a meia-noite."


def identify_request(text: str) -> tuple[str, ...]:
    request = " ".join(text.casefold().split())
    match = OPEN.fullmatch(request)
    if not match:
        if UNTIL_MIDNIGHT.fullmatch(request):
            return ("until_midnight",)
        if "que horas" in request:
            return ("clock",)
        if "espaço livre" in request or "espaco livre" in request:
            return ("disk",)
        return ()
    parts = re.split(r" *, *| e ", match.group(1), maxsplit=3)
    keys = (parts[0], *(re.sub(r"^(?:o|a) ", "", part) for part in parts[1:]))
    if len(keys) <= 3 and len(set(keys)) == len(keys) and all(k in APPS for k in keys):
        return keys
    return ("unknown",)


def run_request(keys: tuple[str, ...], policy: Policy, folder: Path, *, confirmed: bool) -> str:
    if len(keys) == 1:
        return run(keys[0], policy, folder, confirmed=confirmed)
    if not 2 <= len(keys) <= 3 or len(set(keys)) != len(keys) or any(k not in APPS for k in keys):
        return run("unknown", policy, folder)
    if not policy.simulate or policy.level not in (1, 2):
        for key in keys:
            if not policy.permits(key):
                return "Lista bloqueada. " + run(key, policy, folder)
        if confirmed is not True:
            try:
                record(folder, "app_list", policy.level, "cancelled")
            except OSError:
                return "Lista cancelada. Falha ao registrar o resultado."
            return "Lista cancelada. Nenhum aplicativo foi iniciado."
    results = [_execute(k, policy, folder, confirmed=confirmed) for k in keys]
    if all(status in ("running", "unverified") for status, _ in results):
        count = "dois" if len(keys) == 2 else "três"
        return f"Pedi ao Windows para abrir os {count} aplicativos. Confira as janelas."
    return "\n".join(f"{APPS[k][0]} — {message}" for k, (_, message) in zip(keys, results))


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
    return _execute(key, policy, folder, confirmed=confirmed)[1]


def _execute(key: str, policy: Policy, folder: Path, *, confirmed: bool) -> tuple[str, str]:
    if key not in APPS and key not in ("clock", "until_midnight", "disk"):
        key = "unknown"

    def finish(result: str, message: str) -> tuple[str, str]:
        try:
            record(folder, key, policy.level, result)
        except OSError:
            return "audit_error", message + " Falha ao registrar o resultado."
        return result, message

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
        return "audit_error", "Ação bloqueada porque a auditoria local está indisponível."
    try:
        if key == "until_midnight":
            return finish("ok", until_midnight(datetime.now()))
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

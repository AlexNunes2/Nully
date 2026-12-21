"""Teste opcional do transporte do Codex. Não envia pedidos ao modelo."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from threading import Timer
from typing import Any, TextIO


def exchange(reader: TextIO, writer: TextIO, request: dict[str, Any]) -> dict[str, Any]:
    writer.write(json.dumps(request) + "\n")
    writer.flush()
    for _ in range(32):
        message = json.loads(reader.readline(65536))
        if not isinstance(message, dict):
            raise ValueError("Resposta inválida")
        if "id" not in message and isinstance(message.get("method"), str):
            continue
        result = message.get("result")
        if (type(message.get("id")) is not int or message["id"] != request["id"]
                or "error" in message or not isinstance(result, dict)):
            raise ValueError("Resposta incompatível")
        return result
    raise ValueError("Sem resposta")


def initialize(reader: TextIO, writer: TextIO) -> None:
    client = {"name": "nully_check", "title": "Nully", "version": "1.0.0"}
    request = {"id": 1, "method": "initialize", "params": {"clientInfo": client}}
    if not isinstance(exchange(reader, writer, request).get("userAgent"), str):
        raise ValueError("Inicialização rejeitada")
    writer.write(json.dumps({"method": "initialized", "params": {}}) + "\n")
    writer.flush()


DISABLED = ("shell_tool", "apps", "computer_use", "browser_use", "multi_agent", "hooks")


def check_restrictions(reader: TextIO, writer: TextIO, folder: str) -> None:
    config = exchange(reader, writer, {"id": 2, "method": "config/read", "params": {}}).get("config")
    if (not isinstance(config, dict) or config.get("web_search") != "disabled"
            or config.get("forced_login_method") != "chatgpt" or config.get("mcp_servers")):
        raise ValueError("Configuração inesperada")
    flags = config.get("features")
    if not isinstance(flags, dict) or any(flags.get(k) is not False for k in DISABLED):
        raise ValueError("Recursos não desativados")
    params = {"ephemeral": True, "sandbox": "read-only", "approvalPolicy": "never", "cwd": folder}
    reply = exchange(reader, writer, {"id": 3, "method": "thread/start", "params": params})
    thread, sandbox = reply.get("thread"), reply.get("sandbox")
    if (not isinstance(thread, dict) or thread.get("ephemeral") is not True
            or thread.get("turns") != [] or reply.get("instructionSources") != []
            or reply.get("approvalPolicy") != "never" or not isinstance(sandbox, dict)
            or sandbox.get("type") != "readOnly" or sandbox.get("networkAccess") is not False):
        raise ValueError("Restrições não confirmadas")


def probe(executable: Path, restrictions: bool = False) -> None:
    temp = tempfile.TemporaryDirectory()
    folder = temp.name
    try:
        if restrictions:
            settings = 'forced_login_method = "chatgpt"\nweb_search = "disabled"\n[features]\n'
            settings += "".join(f"{k} = false\n" for k in DISABLED)
            Path(folder, "config.toml").write_text(settings, encoding="utf-8")
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "PATH") if k in os.environ}
        env.update(CODEX_HOME=folder, HOME=folder, USERPROFILE=folder, TEMP=folder, TMP=folder)
        with subprocess.Popen(
            [str(executable), "app-server", "--listen", "stdio://"],
            cwd=folder, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, encoding="utf-8", shell=False,
        ) as process:
            timeout = Timer(15, process.kill)
            timeout.start()
            try:
                assert process.stdout is not None and process.stdin is not None
                initialize(process.stdout, process.stdin)
                if restrictions:
                    check_restrictions(process.stdout, process.stdin, folder)
                process.stdin.close()
                if process.wait(timeout=4) != 0:
                    raise ValueError("Falha no encerramento")
            finally:
                timeout.cancel()
                if process.poll() is None:
                    process.kill()
    finally:
        for attempt in range(21):
            try:
                temp.cleanup()
                break
            except PermissionError:
                if attempt == 20:
                    raise
                time.sleep(0.1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--restrictions", action="store_true", help="Verifica uma sessão efêmera sem inferência")
    args = parser.parse_args(argv)
    path = shutil.which("codex.exe", path=os.environ.get("PATH", ""))
    if not path or not Path(path).is_absolute():
        print("Codex indisponível no PATH externo. A Nully continua local.")
        return 2
    try:
        executable = Path(path).resolve(strict=True)
        if executable.parent == Path.cwd().resolve():
            raise ValueError("Executável na pasta atual")
        probe(executable, args.restrictions)
    except (OSError, ValueError, subprocess.SubprocessError, RecursionError):
        print("Não foi possível concluir a verificação do App Server.")
        return 1
    print("Sessão efêmera restrita verificada." if args.restrictions else "App Server inicializado por stdio.")
    print("Conta e inferência não testadas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

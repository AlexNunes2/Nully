"""Teste opcional do transporte do Codex. Não envia pedidos ao modelo."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from threading import Timer
from typing import TextIO


def initialize(reader: TextIO, writer: TextIO) -> None:
    client = {"name": "nully_check", "title": "Nully", "version": "1.0.0"}
    request = {"id": 1, "method": "initialize", "params": {"clientInfo": client}}
    writer.write(json.dumps(request) + "\n")
    writer.flush()
    for _ in range(32):
        message = json.loads(reader.readline(65536))
        if not isinstance(message, dict):
            raise ValueError("Resposta inválida")
        if "id" not in message and isinstance(message.get("method"), str):
            continue
        result = message.get("result")
        if (type(message.get("id")) is not int or message["id"] != 1 or "error" in message
                or not isinstance(result, dict) or not isinstance(result.get("userAgent"), str)):
            raise ValueError("Inicialização rejeitada")
        writer.write(json.dumps({"method": "initialized", "params": {}}) + "\n")
        writer.flush()
        return
    raise ValueError("Sem resposta de inicialização")


def probe(executable: Path) -> None:
    with tempfile.TemporaryDirectory() as folder:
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
                process.stdin.close()
                if process.wait(timeout=4) != 0:
                    raise ValueError("Falha no encerramento")
            finally:
                timeout.cancel()
                if process.poll() is None:
                    process.kill()


def main() -> int:
    path = shutil.which("codex.exe", path=os.environ.get("PATH", ""))
    if not path or not Path(path).is_absolute():
        print("Codex indisponível no PATH externo. A Nully continua local.")
        return 2
    try:
        executable = Path(path).resolve(strict=True)
        if executable.parent == Path.cwd().resolve():
            raise ValueError("Executável na pasta atual")
        probe(executable)
    except (OSError, ValueError, subprocess.SubprocessError, RecursionError):
        print("Não foi possível confirmar a inicialização do App Server.")
        return 1
    print("App Server inicializado por stdio. Conta e inferência não testadas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

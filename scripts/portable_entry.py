"""Entrada do executável básico para Windows."""

import sys
import tempfile
from pathlib import Path
from tkinter import Tk

import Nully
from nully import ram, tools


def self_test() -> int:
    ready = False

    def inspect(window: Tk) -> None:
        nonlocal ready
        window.withdraw()
        ready = Nully.__version__ in window.title() and "Portátil básica" in window.title()
        window.destroy()

    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        with Nully.closing(Nully.banco(folder)) as db:
            Nully.guardar(db, "Teste local")
            Nully.iniciar(db, folder, portable=True, on_ready=inspect)
            if not ready or db.execute("SELECT texto FROM notas").fetchone()[0] != "Teste local":
                return 1
        keys = tools.identify_request("Quanto falta para o final do dia?")
        if keys != ("until_midnight",) or ram.measure().resident <= 0:
            return 2
        if "meia-noite" not in tools.run_request(keys, tools.Policy(), folder, confirmed=False):
            return 3
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        raise SystemExit(self_test())
    Nully.main(portable=True)

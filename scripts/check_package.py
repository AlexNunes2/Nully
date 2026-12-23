"""Constrói e valida um wheel local sem instalar no ambiente de trabalho."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import venv
import zipfile


ROOT = Path(__file__).resolve().parents[1]
MODULES = (
    "__init__", "intelligence", "memory", "memory_ui", "ram", "tools", "tools_ui",
    "tray", "voice", "voice_ui", "windows_tray",
)


def build(folder: Path) -> Path:
    source = folder / "source"
    (source / "src/nully").mkdir(parents=True)
    modules = [f"nully/{name}.py" for name in MODULES]
    for name in ["LICENSE", "Nully.py", "pyproject.toml", *("src/" + m for m in modules)]:
        shutil.copyfile(ROOT / name, source / name)
    subprocess.run(
        [sys.executable, "-m", "pip", "--disable-pip-version-check", "wheel",
         "--no-deps", "--wheel-dir", str(folder), str(source)], cwd=folder, check=True,
    )
    wheel, = folder.glob("nully_assistant-*.whl")
    with zipfile.ZipFile(wheel) as archive:
        metadata = "-".join(wheel.name.split("-")[:2]) + ".dist-info/"
        expected = {"Nully.py", *modules}
        expected.add(metadata + "licenses/LICENSE")
        expected.update(metadata + name for name in ("METADATA", "WHEEL", "RECORD", "entry_points.txt"))
        entries = archive.namelist()
        if len(entries) != len(set(entries)) or set(entries) - {metadata + "top_level.txt"} != expected:
            raise RuntimeError("Conteúdo inesperado no pacote. Revise a lista de arquivos.")
        license_text = archive.read(metadata + "licenses/LICENSE").decode("utf-8")
        if license_text.splitlines() != (ROOT / "LICENSE").read_text(encoding="utf-8").splitlines():
            raise RuntimeError("O texto de licença do pacote diverge do repositório.")
    return wheel


def check(folder: Path, wheel: Path) -> None:
    env = folder / "clean"
    venv.create(env, with_pip=True)
    scripts = env / ("Scripts" if sys.platform == "win32" else "bin")
    python = scripts / ("python.exe" if sys.platform == "win32" else "python")
    subprocess.run([str(python), "-I", "-m", "pip", "install", "--no-index", "--no-deps",
                    str(wheel)], cwd=folder, check=True)
    if not (scripts / ("nully.exe" if sys.platform == "win32" else "nully")).is_file():
        raise RuntimeError("Comando gráfico ausente")
    subprocess.run([str(python), "-I", "-c", SMOKE], cwd=folder, check=True, timeout=30)


SMOKE = """
from importlib.metadata import distribution
from pathlib import Path
from unittest.mock import patch
import sys
import Nully
import nully

dist = distribution("nully-assistant")
assert dist.metadata["License-Expression"] == "GPL-3.0-only"
assert dist.metadata["License-File"] == "LICENSE"
assert dist.version == nully.__version__ == Nully.__version__
assert Path(nully.__file__).is_relative_to(sys.prefix)
assert Path(Nully.__file__).is_relative_to(sys.prefix)
entry, = dist.entry_points.select(group="gui_scripts", name="nully")
assert entry.load() is Nully.main

def inspect(window):
    window.withdraw()
    assert dist.version in window.title()
    window.destroy()

with patch.dict(Nully.os.environ, LOCALAPPDATA=str(Path.cwd())), patch.object(
    Nully.tk.Tk, "mainloop", inspect
):
    entry.load()()
assert Path("AlexAssistente/notas.sqlite").is_file()
print("OK: Nully", dist.version, "Tk + SQLite")
"""


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        check(directory, build(directory))

"""Gera um ZIP interno de teste em ambiente de compilação isolado."""

import hashlib
from importlib import metadata
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

from check_package import MODULES, ROOT


def stage(folder: Path) -> str:
    (folder / "nully").mkdir()
    for module in MODULES:
        shutil.copyfile(ROOT / f"src/nully/{module}.py", folder / f"nully/{module}.py")
    for name in ("Nully.py", "scripts/portable_entry.py"):
        shutil.copy(ROOT / name, folder)
    import tomllib
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def notices(app: Path) -> None:
    shutil.copy(ROOT / "LICENSE", app)
    shutil.copy(ROOT / "docs/portable.txt", app / "LEIA-ME.txt")
    folder = app / "licenses"
    folder.mkdir()
    python = Path(sys.base_prefix)
    shutil.copy(python / "LICENSE.txt", folder / "Python.txt")
    shutil.copy(python / "tcl/tk8.6/license.terms", folder / "Tk.txt")
    dist = metadata.distribution("pyinstaller")
    copying, = [p for p in dist.files or [] if p.name == "COPYING.txt"]
    shutil.copy(dist.locate_file(copying), folder / "PyInstaller.txt")


def validate(app: Path) -> None:
    forbidden = {".db", ".sqlite", ".jsonl", ".log", ".wav", ".env", ".mp3", ".onnx"}
    for item in app.rglob("*"):
        if item.suffix.lower() in forbidden or item.name.lower().startswith((".env", "ferramentas.json")):
            raise RuntimeError("Arquivo não permitido na distribuição")
    with tempfile.TemporaryDirectory() as temp:
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "COMSPEC")}
        env.update(PATH=str(Path(env["SYSTEMROOT"]) / "System32"), TEMP=temp, TMP=temp,
                   USERPROFILE=temp, APPDATA=temp, LOCALAPPDATA=temp)
        subprocess.run([str(app / "Nully.exe"), "--self-test"], cwd=temp, env=env,
                       timeout=40, check=True)


def main() -> None:
    if sys.platform != "win32" or sys.maxsize <= 2**32 or sys.version_info[:2] != (3, 13):
        raise SystemExit("Use Python 3.13 de 64 bits para Windows.")
    for line in (ROOT / "requirements-build.txt").read_text().splitlines():
        name, version = line.split("==")
        if metadata.version(name) != version:
            raise SystemExit(f"Confira a versão de {name}.")
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        version = stage(work)
        subprocess.run([
            sys.executable, "-I", "-m", "PyInstaller", "--onedir", "--windowed", "--noupx",
            "--name", "Nully", "--log-level", "WARN", "--paths", str(work),
            "--exclude-module", "numpy", "--exclude-module", "sounddevice",
            "--exclude-module", "faster_whisper", "--exclude-module", "huggingface_hub",
            "portable_entry.py",
        ], cwd=work, check=True)
        app = work / "dist/Nully"
        notices(app)
        validate(app)
        name = f"Nully-{version}-basica-win64"
        archive = Path(shutil.make_archive(str(work / name), "zip", app.parent, app.name))
        with zipfile.ZipFile(archive) as package:
            if package.testzip():
                raise RuntimeError("ZIP inválido")
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        target = ROOT / "dist" / f"{name}-{digest[:10]}"
        target.mkdir(parents=True)
        shutil.copy(archive, target)
        (target / "SHA256.txt").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
        print(target / archive.name)


if __name__ == "__main__":
    main()

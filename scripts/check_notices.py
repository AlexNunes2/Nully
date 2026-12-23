"""Triagem de avisos e componentes nativos das dependências fixadas de voz."""

from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path


def main() -> int:
    lock = Path(__file__).resolve().parents[1] / "requirements-voice-lock.txt"
    errors = 0
    print("Pacote | Versão | Licença declarada | Avisos encontrados | DLL/PYD")
    for line in lock.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, expected = line.strip().split("==")
        try:
            package = distribution(name)
        except PackageNotFoundError:
            print(f"{name} ausente")
            errors += 1
            continue
        if package.version != expected:
            print(f"{name} diverge da versão fixada {expected}")
            errors += 1
        metadata = package.metadata
        classifiers = [entry.split(" :: ")[-1] for entry in metadata.get_all("Classifier", [])
                       if entry.startswith("License ::")]
        declared = (metadata.get("License-Expression") or metadata.get("License")
                    or ", ".join(classifiers) or "não informada")
        files = package.files or []
        notices = sum(f.name.lower().startswith(("license", "copying", "notice", "copyright"))
                      for f in files)
        native = sum(f.suffix.lower() in {".dll", ".pyd"} for f in files)
        print(f"{name} | {package.version} | {declared.splitlines()[0][:100]} | {notices} | {native}")
    return int(errors > 0)


if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
ENV_EXAMPLE = ROOT / ".env.example"
ENV_FILE = ROOT / ".env"
INSTALL_MARKER = VENV / ".emotia-installed"


def run(command: list[str]) -> None:
    print("$", " ".join(command), flush=True)
    try:
        subprocess.run(command, cwd=ROOT, check=True)
    except OSError as exc:
        if os.name == "nt" and getattr(exc, "winerror", None) == 32:
            raise RuntimeError(
                "Windows bloqueó un archivo de .venv. Cierra el servidor de EMOTIA, "
                "las terminales Python y cualquier depurador de VS Code; elimina la "
                "carpeta .venv y vuelve a ejecutar esta tarea."
            ) from exc
        raise


def venv_python() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def main() -> None:
    print("Preparando EMOTIA para desarrollo local...", flush=True)
    if not VENV.exists():
        run([sys.executable, "-m", "venv", str(VENV)])
    python = venv_python()
    if not INSTALL_MARKER.exists():
        run([str(python), "-m", "pip", "install", "--upgrade", "pip"])
        run([str(python), "-m", "pip", "install", "-r", "requirements.txt"])
        INSTALL_MARKER.write_text("dependencies-installed\n", encoding="utf-8")
    else:
        print("Dependencias ya instaladas; se omite la reinstalación para evitar bloqueos de Windows.")
    if not ENV_FILE.exists():
        shutil.copyfile(ENV_EXAMPLE, ENV_FILE)
        print("Creado .env desde .env.example. Pega tu clave en GROQ_API_KEY si quieres activar el asistente.")
    run([str(python), "-c", "from app.database import init_db; init_db(); print('Base de datos inicializada con Alembic')"])
    print("Listo. En VS Code ejecuta la tarea 'EMOTIA: iniciar servidor' o usa:")
    print(f"  {python} main.py")


if __name__ == "__main__":
    main()

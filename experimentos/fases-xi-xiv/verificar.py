"""Verificaciones locales sobre una copia desechable. Requiere Linux y Python 3.14."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

if not __debug__:
    sys.exit("Se requieren las comprobaciones de Python. Quitá -O.")
if sys.version_info[:2] != (3, 14):
    sys.exit("Usá Python 3.14 para replicar las firmas y el muestreo del laboratorio.")
if len(sys.argv) > 1 and sys.argv[1:] != ["--sin-xiv"]:
    sys.exit("Uso: python3 -B verificar.py [--sin-xiv]")


def correr(*args):
    print(carpeta.name, *args, flush=True)
    subprocess.run([sys.executable, "-B", *args], cwd=carpeta, check=True)


with tempfile.TemporaryDirectory() as tmp:
    raiz = Path(tmp) / "laboratorio"
    shutil.copytree(Path(__file__).resolve().parent, raiz)
    carpeta = raiz / "arandu-xi"
    correr("test_fase.py")
    carpeta = raiz / "arandu-xii"
    correr("analisis/repetir.py")
    correr("analisis/verificar.py")
    carpeta = raiz / "arandu-xiii"
    correr("analisis/test_matriz.py")
    if "--sin-xiv" not in sys.argv:
        carpeta = raiz / "arandu-xiv"
        correr("-c", "from casos import ROOT; from matrices import build; "
               "d=ROOT/'replica-perfil'; d.mkdir(); build(d)")
        correr("decidir.py", "sellado", "qwen", "replica-perfil")
        correr("auditar.py", "sellado", "replica-perfil", "replica-eval")
        correr("pruebas.py")
        correr("diagnostico.py", "replica-diagnostico")
        for f in (carpeta / "diagnostico").glob("*.csv"):
            assert f.read_bytes() == (carpeta / "replica-diagnostico" / f.name).read_bytes(), f

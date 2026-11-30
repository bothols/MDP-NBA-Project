"""Kernel Jupyter confinato nella cartella del progetto, aggiornabile dopo uno spostamento."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def configure_kernel():
    target = ROOT / ".jupyter/kernels/progetto-pmp"
    target.mkdir(parents=True, exist_ok=True)
    content = {"argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
               "display_name": "Python (Progetto-PMP)", "language": "python",
               "env": {"PYTHONUTF8": "1", "MPLCONFIGDIR": str(ROOT / ".mplconfig"),
                       "IPYTHONDIR": str(ROOT / ".jupyter/ipython")}}
    (target / "kernel.json").write_text(json.dumps(content, indent=2), encoding="utf-8")
    return target


if __name__ == "__main__":
    print(configure_kernel())

"""Esecuzione completa del notebook principale in un kernel locale pulito."""
from pathlib import Path
import os
ROOT = Path(__file__).resolve().parents[1]
for key, value in {"JUPYTER_CONFIG_DIR": ".jupyter/config", "JUPYTER_RUNTIME_DIR": ".jupyter/runtime",
                   "IPYTHONDIR": ".jupyter/ipython", "MPLCONFIGDIR": ".mplconfig"}.items():
    os.environ[key] = str(ROOT / value)
os.environ["PYTHONUTF8"] = "1"
import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager
from configure_kernel import configure_kernel

if __name__ == "__main__":
    configure_kernel()
    runtime = ROOT / ".jupyter/runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    km = KernelManager(kernel_name="progetto-pmp", kernel_spec_manager=KernelSpecManager(
         kernel_dirs=[str(ROOT / ".jupyter/kernels")]), connection_file=str(runtime / "notebook.json"))
    path = ROOT / "NBA_notebook_progetto_PMP.ipynb"
    nb = nbformat.read(path, as_version=4)
    try:
        NotebookClient(nb, km=km, timeout=900, allow_errors=False,
                       resources={"metadata": {"path": str(ROOT)}}).execute()
    finally:
        if km.has_kernel:
            km.shutdown_kernel(now=True)
    nbformat.write(nb, path)
    html, _ = HTMLExporter().from_notebook_node(nb)
    (ROOT / "docs/Notebook_NBA.html").write_text(html, encoding="utf-8")
    print("Notebook principale eseguito senza errori e copia HTML salvata.")

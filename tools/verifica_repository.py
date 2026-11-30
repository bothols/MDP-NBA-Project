"""Verifica output scientifici, anteprime GitHub e notebook eseguito."""
from pathlib import Path
import hashlib
import json
import re
import nbformat
from PIL import Image
from verify_outputs import verify as verify_analysis
from verify_presentation import verify as verify_presentation

ROOT = Path(__file__).resolve().parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    verify_analysis()
    verify_presentation(ROOT)
    records = json.loads((ROOT / "images/index.json").read_text(encoding="utf-8"))
    assert len(records) == 23
    for item in records:
        assert sha(ROOT / item["source"]) == item["source_sha256"]
        assert sha(ROOT / "images" / item["file"]) == item["sha256"]
        with Image.open(ROOT / "images" / item["file"]) as image:
            assert image.size == (1600, 900)
    nb = nbformat.read(ROOT / "NBA_notebook_progetto_PMP.ipynb", as_version=4)
    nbf_cells = [cell for cell in nb.cells if cell.cell_type == "code"]
    assert all(cell.execution_count is not None for cell in nbf_cells)
    assert not any(out.output_type == "error" for cell in nbf_cells for out in cell.outputs)
    for name in ["README.md", "docs/COME_PUBBLICARE.md", "docs/RIPRODUCIBILITA.md", "images/README.md"]:
        for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', (ROOT / name).read_text(encoding="utf-8")):
            if target.startswith(("http:", "https:", "#")):
                continue
            assert (ROOT / name).parent.joinpath(target.split("#")[0]).exists(), (name, target)
    files = [p for p in ROOT.rglob("*") if p.is_file() and not any(
        part in {".git", ".venv", "__pycache__", ".pytest_cache", ".jupyter", ".mplconfig"} for part in p.relative_to(ROOT).parts)]
    assert not any(p.stat().st_size >= 25 * 1024**2 for p in files)
    print(f"Repository verificato: {len(nbf_cells)} celle eseguite, 23 anteprime coerenti, collegamenti validi.")

if __name__ == "__main__":
    verify()

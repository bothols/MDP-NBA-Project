"""Anteprime leggere per GitHub, derivate dagli originali scientifici."""
from pathlib import Path
import hashlib
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def export():
    dest = ROOT / "images"
    dest.mkdir(exist_ok=True)
    index = json.loads((ROOT / "presentazione/figure_index.json").read_text(encoding="utf-8"))
    records = []
    for item in index:
        source = ROOT / "presentazione/figures" / (item["name"] + ".png")
        target = dest / source.name
        with Image.open(source) as image:
            image.thumbnail((1600, 900), Image.Resampling.LANCZOS)
            image.save(target, optimize=True)
        records.append({**item, "file": target.name,
                        "source": source.relative_to(ROOT).as_posix(),
                        "source_sha256": sha(source), "sha256": sha(target)})
    (dest / "index.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Galleria dei grafici", "", "Anteprime per il repository. Originali PNG a 300 dpi e SVG in [presentazione/figures](../presentazione/figures).", ""]
    for item in records:
        lines += ["## " + item["title"], "", item["message"], "", "![" + item["title"] + "](" + item["file"] + ")", ""]
    (dest / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Esportate {len(records)} anteprime per GitHub.")

if __name__ == "__main__":
    export()

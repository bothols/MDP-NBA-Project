"""Crea un'anteprima locale della pagina iniziale, accanto alla cartella GitHub."""
from pathlib import Path
from html import escape
import json
import mistune

ROOT = Path(__file__).resolve().parents[1]


def build():
    markdown = mistune.create_markdown(plugins=["table", "strikethrough"])
    content = markdown((ROOT / "README.md").read_text(encoding="utf-8"))
    rows = []
    for path in sorted(ROOT.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if path.name.startswith("."):
            continue
        label = path.name + ("/" if path.is_dir() else "")
        if path.suffix == ".ipynb":
            target = "docs/Notebook_NBA.html"
        elif path.name == "images":
            target = "presentazione/inizia_da_qui.html"
        elif path.name == "README.md":
            target = "../anteprima_github.html#readme"
        else:
            target = path.name + ("/" if path.is_dir() else "")
        rows.append(f"<div class='row'><span>{'▣' if path.is_dir() else '·'}</span><a href='{escape(target)}'>{escape(label)}</a></div>")
    page = """<!doctype html><html lang="it"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <base href="__BASE__/">
    <title>Anteprima repository NBA</title>
    <style>
    *{box-sizing:border-box}body{margin:0;color:#1f2328;background:#fff;font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
    header{background:#f6f8fa;border-bottom:1px solid #d1d9e0;padding:24px max(24px,calc((100vw - 1060px)/2))}
    header p{margin:5px 0;color:#59636e;font-size:14px}header strong{font-size:23px}
    main{max-width:1060px;padding:24px;margin:auto}.notice{border:1px solid #9ec7f5;border-radius:6px;padding:16px;background:#f0f7ff;margin-bottom:24px}
    a{color:#0969da;text-decoration:none}a:hover{text-decoration:underline}.tree,article{border:1px solid #d1d9e0;border-radius:7px;overflow:hidden;margin-bottom:24px}
    .row{display:flex;gap:15px;align-items:center;padding:7px 18px;border-bottom:1px solid #eff1f3}.row:last-child{border:0}.row span{color:#59636e;width:18px}
    article{padding:34px 42px}h1{font-size:32px;line-height:1.3}h2{font-size:24px}h1,h2{padding-bottom:.3em;border-bottom:1px solid #d1d9e0;margin-top:24px}
    h1:first-child{margin-top:0}img{max-width:100%;height:auto;border-radius:6px}table{border-collapse:collapse;display:block;max-width:100%;overflow-x:auto;margin:20px 0}
    td,th{border:1px solid #d1d9e0;padding:8px 13px}tr:nth-child(even){background:#f6f8fa}th{font-weight:600}pre{background:#f6f8fa;padding:18px;overflow:auto;border-radius:6px}
    code{font:13px/1.5 Consolas,monospace}p code{background:#f0f1f3;padding:3px 5px;border-radius:4px}footer{color:#59636e;font-size:14px;margin:24px 0}
    @media(max-width:700px){main{padding:15px}article{padding:22px}h1{font-size:27px}}
    </style></head><body><header><strong>MDP-NBA-Project</strong><p>Anteprima locale della struttura e del README</p></header>
    <main><div class="notice"><strong>Progetto NBA.</strong> <a href="https://github.com/bothols/MDP-NBA-Project">Apri il repository GitHub</a>.<br>
    <a href="docs/Notebook_NBA.html">Leggi il notebook completo</a> · <a href="presentazione/inizia_da_qui.html">Apri i grafici</a> · <a href="docs/COME_PUBBLICARE.md">Istruzioni per pubblicare</a></div>
    <div class="tree">__TREE__</div><article id="readme">__README__</article>
    <footer>Anteprima costruita dal README effettivo: su GitHub verranno mostrati gli stessi contenuti, con lo stile del servizio.</footer></main></body></html>"""
    page = page.replace("__BASE__", escape(ROOT.name)).replace("__TREE__", "\n".join(rows)).replace("__README__", content)
    path = ROOT.parent / "anteprima_github.html"
    path.write_text(page, encoding="utf-8")
    print(f"Anteprima creata: {path}")


if __name__ == "__main__":
    build()

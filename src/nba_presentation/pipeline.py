"""Rigenera soltanto il materiale descrittivo, senza addestrare K-means."""
from __future__ import annotations

from datetime import datetime
from importlib.metadata import version
from pathlib import Path
import shutil
from zoneinfo import ZoneInfo
from .data import sha,load_json,dump_json,load_bundle,export_tables


def build_presentation_material(root,dest=None,config_path=None,assets_path=None):
    root=Path(root).resolve()
    dest=Path(dest or root/"presentazione").resolve()
    config_path=Path(config_path or root/"presentation_config.json")
    assets_path=Path(assets_path or dest/"assets").resolve()
    cfg=load_json(config_path)
    bundle=load_bundle(root,cfg)
    print("Risultati originali verificati; nessuna ristima del clustering.",flush=True)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"tables").mkdir(exist_ok=True)
    if assets_path != (dest/"assets").resolve():
        (dest/"assets").mkdir(exist_ok=True)
        for path in assets_path.iterdir():
            if path.is_file():shutil.copy2(path,dest/"assets"/path.name)
    assets=load_json(dest/"assets/sources.json")
    for record in assets["images"]:
        if sha(dest/"assets"/record["file"]) != record["sha256"]:
            raise ValueError(f"Foto locale diversa dal manifest: {record['file']}")
    manifest={"complete":False,"started_at":datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
              "analysis_data_sha256":bundle["source_state"]["data_sha256"],
              "analysis_manifest_sha256":sha(root/"output/run_manifest.json"),
              "analysis_inputs_sha256":bundle["inputs"],"config_sha256":sha(config_path),
              "versions":{p:version(p) for p in ["numpy","pandas","matplotlib","Pillow"]},
              "code_sha256":{p.name:sha(p) for p in Path(__file__).parent.glob("*.py")},
              "original_k_star":bundle["summary"]["k_star"],"detail_k":5,
              "selection_note":cfg["selection_note"],"radar_note":cfg["radar_note"]}
    manifest["profile_display_transform"]="100 * media del profilo per 36 minuti / media dei 377 eleggibili. Solo visualizzazione; clustering originale in z-score invariato."
    dump_json(dest/"manifest.json",manifest)
    export_tables(bundle,cfg,dest/"tables")
    print("Esportazione dei grafici con esempi noti e cinque ruoli...",flush=True)
    from .graphics import export_figures
    index=export_figures(bundle,cfg,dest)
    dump_json(dest/"figure_index.json",index)
    from .report import write_report
    plan=write_report(bundle,cfg,index,dest)
    # La generazione non può alterare gli input che sta raccontando.
    if sha(root/"output/run_manifest.json") != manifest["analysis_manifest_sha256"]:
        raise RuntimeError("Manifest originale cambiato durante la generazione")
    for name,digest in manifest["analysis_inputs_sha256"].items():
        if sha(root/"output"/name) != digest:raise RuntimeError(f"Input originale cambiato: {name}")
    manifest.update(complete=True,finished_at=datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
                    figures=len(index),main_slides=int(plan.section.eq("principale").sum()),
                    appendix_slides=int(plan.section.eq("appendice").sum()),
                    output_files_sha256={p.relative_to(dest).as_posix():sha(p) for p in dest.rglob("*") if p.is_file() and p.name!="manifest.json"})
    dump_json(dest/"manifest.json",manifest)
    print(f"Pronto: {len(index)} grafici, {manifest['main_slides']} slide principali e {manifest['appendix_slides']} di appendice nella scaletta.",flush=True)
    return manifest

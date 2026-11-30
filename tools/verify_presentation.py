"""Verifica finale di figure, confronti, foto e integrità degli output originali."""
from pathlib import Path
from html.parser import HTMLParser
import argparse
import sys
from urllib.parse import unquote
import numpy as np
import pandas as pd
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from nba_presentation.data import sha,load_json,load_bundle,ROLES


def verify(root):
    root=Path(root);dest=root/"presentazione"
    manifest=load_json(dest/"manifest.json")
    assert manifest["complete"]
    assert sha(root/"presentation_config.json")==manifest["config_sha256"]
    assert sha(root/"output/run_manifest.json")==manifest["analysis_manifest_sha256"]
    for name,digest in manifest["code_sha256"].items():
        assert sha(root/"src/nba_presentation"/name)==digest,name
    for name,digest in manifest["output_files_sha256"].items():
        assert sha(dest/name)==digest,name
    for name,digest in manifest["analysis_inputs_sha256"].items():
        assert sha(root/"output"/name)==digest,name
    cfg=load_json(root/"presentation_config.json")
    bundle=load_bundle(root,cfg)
    evidence=pd.read_csv(dest/"tables/profile_evidence.csv")
    assert len(evidence)==40
    for row in evidence.itertuples():
        mean=bundle["centers"].loc[row.cluster,row.feature]
        assert np.isclose(row.mean_per36,mean,atol=1e-8)
        assert np.isclose(row.index_vs_sample_mean,100*mean/bundle["players"][row.feature].mean(),atol=1e-8)
    percentiles=pd.read_csv(dest/"tables/radar_percentiles.csv",index_col=0)
    assert list(percentiles.columns)==list(bundle["percentiles"].columns)
    assert list(percentiles.index)==list(bundle["percentiles"].index)
    assert np.allclose(percentiles,bundle["percentiles"],atol=1e-8)
    index=load_json(dest/"figure_index.json")
    assert len(index)==23
    for item in index:
        with Image.open(dest/"figures"/f"{item['name']}.png") as im:
            assert im.size==(4800,2700),item["name"]
            assert im.info["dpi"][0] >= 299,item["name"]
        assert (dest/"figures"/f"{item['name']}.svg").is_file()
    examples=pd.read_csv(dest/"tables/known_profile_examples.csv")
    assert set(examples.cluster)==set(range(5))
    assert len(examples)==5
    role_examples=pd.read_csv(dest/"tables/known_role_examples.csv")
    assert set(role_examples.position)==set(ROLES)
    comparisons=pd.read_csv(dest/"tables/comparison_cases.csv")
    assert len(comparisons)==3
    values=pd.read_csv(dest/"tables/comparison_values.csv")
    assert len(values)==30
    for row in values.itertuples():
        assert np.isclose(row.per36,bundle["players"].loc[row.player_id,row.feature],atol=1e-8)
        assert np.isclose(row.percentile,bundle["percentiles"].loc[row.player_id,row.feature],atol=1e-8)
    nearest=pd.read_csv(dest/"tables/nearest_centroid_examples.csv")
    assert nearest.groupby("cluster").size().eq(3).all()
    plan=pd.read_csv(dest/"tables/slide_plan.csv")
    assert plan.section.eq("principale").sum()==25
    assert plan.section.eq("appendice").sum()==4
    class Links(HTMLParser):
        def __init__(self):super().__init__();self.local=[]
        def handle_starttag(self,tag,attrs):
            attrs=dict(attrs)
            for key in ["href","src"]:
                value=attrs.get(key,"")
                if value and not value.startswith(("http:","https:","#","data:")):
                    self.local.append(value)
    for filename in ["inizia_da_qui.html","note_orali.html"]:
        parser=Links();parser.feed((dest/filename).read_text(encoding="utf-8"))
        for link in parser.local:assert (dest/unquote(link)).resolve().is_file(),link
    print("Verifica superata: 23 figure 16:9, 300 dpi e SVG; cinque esempi per profilo, cinque ruoli, tre confronti e 29 voci nella scaletta.")
    print("Valori e percentili coerenti; foto tracciate; output del clustering originale invariati.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root",type=Path,default=ROOT)
    verify(parser.parse_args().project_root)

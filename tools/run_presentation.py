"""Crea figure e scaletta della presentazione dai risultati già verificati."""
from pathlib import Path
import argparse
import os
import sys

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR",str(ROOT/".mplconfig"))
sys.path.insert(0,str(ROOT/"src"))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root",type=Path,default=ROOT)
    parser.add_argument("--destination",type=Path)
    parser.add_argument("--config",type=Path)
    parser.add_argument("--assets",type=Path)
    args=parser.parse_args()
    from nba_presentation.pipeline import build_presentation_material
    build_presentation_material(args.project_root,args.destination,args.config,args.assets)

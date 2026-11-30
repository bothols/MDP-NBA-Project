"""Eseguire dalla cartella del progetto; i percorsi non dipendono dalla directory corrente."""
from pathlib import Path
import argparse
import sys
import os

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplconfig"))
sys.path.insert(0, str(ROOT / "src"))


def main():
    parser = argparse.ArgumentParser(description="Profili NBA: pipeline descrittiva e verifiche complete.")
    parser.add_argument("--quick", action="store_true", help="5 repliche e n_init=10, output_quick separato; solo prova tecnica")
    parser.add_argument("--force", action="store_true", help="Ricalcola anche con cache compatibile")
    parser.add_argument("--figures-only", action="store_true", help="Rigenera figure/relazione da risultati completi verificati")
    args = parser.parse_args()
    if args.force and args.figures_only:
        parser.error("--force e --figures-only sono alternativi")
    from nba_profiles.pipeline import run_project
    run_project(ROOT, quick=args.quick, force=args.force, figures_only=args.figures_only,
                progress=lambda msg: print(msg, flush=True))


if __name__ == "__main__":
    main()

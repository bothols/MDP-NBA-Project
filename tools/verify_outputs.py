"""Controlli di integrazione sui risultati completi, senza rifare i modelli."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import numpy as np
import pandas as pd
from nba_profiles.data import ID, sha256


def verify():
    out = ROOT / "output"
    state = json.loads((out / "run_manifest.json").read_text(encoding="utf-8"))
    assert state["complete"] and not state["quick"], "Esecuzione completa assente"
    assert sha256(ROOT / "data/raw/players_2025_26_totals.csv") == state["data_sha256"]
    for name, digest in state["cached_files"].items():
        assert sha256(out / name) == digest, name
    for name, digest in state["processed_files"].items():
        assert sha256(ROOT / name) == digest, name
    s = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert (s["n_raw"], s["n_season"], s["n_eligible"]) == (734, 582, 377)
    tables = out / "tables"
    a = pd.read_csv(ROOT / "data/processed/features_A.csv", index_col=ID)
    b = pd.read_csv(ROOT / "data/processed/features_B.csv", index_col=ID)
    assert a.index.is_unique and a.index.equals(b.index)
    assert a.shape == (377, 8) and b.shape == (377, 6)
    assert np.isfinite(a).all().all() and np.isfinite(b).all().all()
    assert b["3PAr"].between(0, 1).all()
    seed_pairs = pd.read_csv(tables / "seed_pair_ari.csv")
    assert seed_pairs.groupby("k").size().eq(45).all()
    subs = pd.read_csv(tables / "subsample_stability.csv")
    assert subs.groupby("representation").size().eq(100).all()
    assert subs.groupby("replicate").shared_ids_sha256.nunique().eq(1).all()
    perms = pd.read_csv(tables / "permutation_scores.csv")
    assert len(perms) == 900 and perms.groupby("replicate").k.nunique().eq(9).all()
    assert perms.marginal_values_preserved.all()
    for rep in ["A", "B"]:
        for k in set([s["k_star"], 5]):
            counts = pd.read_csv(tables / f"cluster_position_counts_{rep}_k{k}.csv", index_col=0)
            assert counts.to_numpy().sum() == 377
            centers = pd.read_csv(tables / f"centroids_z_{rep}_k{k}.csv", index_col=0)
            assert centers.n.sum() == 377
            row_shares = pd.read_csv(tables / f"cluster_position_shares_by_cluster_{rep}_k{k}.csv", index_col=0)
            col_shares = pd.read_csv(tables / f"cluster_position_shares_by_position_{rep}_k{k}.csv", index_col=0)
            assert np.allclose(row_shares.sum(axis=1), 1)
            assert np.allclose(col_shares.sum(axis=0), 1)
    for fig in json.loads((out / "figures/index.json").read_text(encoding="utf-8")):
        for ext in ["png", "svg"]:
            path = out / "figures" / f"{fig['name']}.{ext}"
            assert path.exists() and path.stat().st_size > 1000
    assert (out / "relazione.html").stat().st_size > 1000
    print("Verifica completa superata: hash, campione, centroidi, ruoli, 100 sottocampioni A/B, 900 modelli rimescolati, figure.")


if __name__ == "__main__":
    verify()

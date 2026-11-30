"""Sottocampioni abbinati, sensibilità e riferimento con marginali preservate."""
from __future__ import annotations

import hashlib
import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

from .model import fit_scaler, fit_kmeans, metrics, align_labels
from .data import filter_players, make_features


def permute_columns(z, rng):
    result = np.column_stack([rng.permutation(z[:, j]) for j in range(z.shape[1])])
    if not np.array_equal(np.sort(z, axis=0), np.sort(result, axis=0)):
        raise RuntimeError("La permutazione non conserva i valori marginali")
    return result


def check_stability(features, references, k, cfg, progress=print):
    rng = np.random.default_rng(cfg["subsample_seed"])
    n = len(features["A"])
    size = int(n*cfg["subsample_fraction"])
    records, memberships = [], []
    for rep in range(cfg["subsample_repeats"]):
        ix = np.sort(rng.choice(n, size=size, replace=False))
        ids = features["A"].index[ix]
        digest = hashlib.sha256("\n".join(ids).encode()).hexdigest()
        memberships.extend({"replicate": rep, "player_id": pid} for pid in ids)
        for name, x in features.items():
            _, z = fit_scaler(x.iloc[ix])  # Ristima interna al sottocampione.
            km = fit_kmeans(z, k, cfg)
            records.append({"replicate": rep, "representation": name, "k": k,
                            "subsample_seed": cfg["subsample_seed"], "model_seed": cfg["model_seed"],
                            "n_common": size, "shared_ids_sha256": digest,
                            "ari": adjusted_rand_score(references[name][ix], km.labels_),
                            "silhouette": metrics(km, z)[0]["silhouette"]})
        if (rep+1) % 10 == 0:
            progress(f"Sottocampioni: {rep+1}/{cfg['subsample_repeats']}")
    return pd.DataFrame(records), pd.DataFrame(memberships)


def permutation_reference(z, cfg, progress=print):
    rng = np.random.default_rng(cfg["permutation_seed"])
    records, maxima = [], []
    for rep in range(cfg["permutation_repeats"]):
        shuffled = permute_columns(z, rng)
        scores = []
        for k in cfg["k_values"]:
            km = fit_kmeans(shuffled, k, cfg)
            row, _ = metrics(km, shuffled)
            records.append(dict(row, replicate=rep, representation="A",
                                permutation_seed=cfg["permutation_seed"], model_seed=cfg["model_seed"],
                                marginal_values_preserved=True))
            scores.append(row["silhouette"])
        maxima.append({"replicate": rep, "max_silhouette": max(scores),
                       "best_k": cfg["k_values"][int(np.argmax(scores))]})
        if (rep+1) % 10 == 0:
            progress(f"Permutazioni (griglia completa K=2..10): {rep+1}/{cfg['permutation_repeats']}")
    return pd.DataFrame(records), pd.DataFrame(maxima)


def sensitivity(players, eligible, features, references, k, cfg):
    rows, details = [], []
    for threshold in cfg["sensitivity_minutes"]:
        sample, _ = filter_players(players, cfg["min_games"], threshold)
        common = eligible.index.intersection(sample.index, sort=False)
        for rep in ["A", "B"]:
            x = make_features(sample, rep)
            _, z = fit_scaler(x)
            km = fit_kmeans(z, k, cfg)
            lab = pd.Series(km.labels_, index=sample.index)
            ref = pd.Series(references[rep], index=eligible.index).loc[common]
            other = lab.loc[common]
            aligned, _ = align_labels(ref, other)
            rows.append({"check": "minutes", "representation": rep, "value": threshold,
                         "k": k, "n": len(sample), "n_common": len(common),
                         "ari": adjusted_rand_score(ref, other), "changed_after_alignment": int((ref != aligned).sum())})
            details.extend({"check": f"minutes_{threshold}", "representation": rep, "player_id": pid,
                            "reference_cluster": int(a), "alternative_cluster": int(b),
                            "alternative_aligned": int(c), "changed": bool(a != c)}
                           for pid, a, b, c in zip(common, ref, other, aligned))
    for kind in ["robust", "none"]:
        _, z = fit_scaler(features["A"], kind)
        km = fit_kmeans(z, k, cfg)
        aligned, _ = align_labels(references["A"], km.labels_)
        rows.append({"check": "scale", "representation": "A", "value": kind,
                     "k": k, "n": len(eligible), "n_common": len(eligible),
                     "ari": adjusted_rand_score(references["A"], km.labels_),
                     "changed_after_alignment": int((references["A"] != aligned).sum()),
                     "silhouette_in_own_geometry": metrics(km, z)[0]["silhouette"]})
        details.extend({"check": kind, "representation": "A", "player_id": pid,
                        "reference_cluster": int(a), "alternative_cluster": int(b),
                        "alternative_aligned": int(c), "changed": bool(a != c)}
                       for pid, a, b, c in zip(eligible.index, references["A"], km.labels_, aligned))
    return pd.DataFrame(rows), pd.DataFrame(details)

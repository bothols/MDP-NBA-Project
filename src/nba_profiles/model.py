"""Modelli che ricevono soltanto matrici numeriche, senza nomi e ruoli."""
from __future__ import annotations

import warnings
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import adjusted_rand_score, silhouette_samples, pairwise_distances
from sklearn.preprocessing import StandardScaler, RobustScaler


def fit_scaler(x, kind="standard"):
    if (np.nanstd(x, axis=0) == 0).any():
        raise ValueError("Caratteristica costante: rivedere la rappresentazione")
    if kind == "none":
        return None, np.asarray(x, dtype=float)
    scaler = {"standard": StandardScaler, "robust": RobustScaler}[kind]()
    z = scaler.fit_transform(x)
    if not np.isfinite(z).all():
        raise ValueError("Matrice trasformata non finita")
    return scaler, z


def fit_kmeans(z, k, cfg, seed=None):
    km = KMeans(n_clusters=int(k), init="k-means++", n_init=cfg["n_init"],
                max_iter=cfg["max_iter"], tol=cfg["tol"],
                random_state=cfg["model_seed"] if seed is None else int(seed), algorithm="lloyd")
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        km.fit(z)
    if km.n_iter_ >= cfg["max_iter"]:
        raise RuntimeError("Raggiunto max_iter: verificare la convergenza")
    if len(np.unique(km.labels_)) != k:
        raise RuntimeError("Numero di cluster effettivi diverso da K")
    return km


def metrics(km, z):
    sil = silhouette_samples(z, km.labels_)
    counts = np.bincount(km.labels_, minlength=km.n_clusters)
    return {"k": km.n_clusters, "inertia": float(km.inertia_), "silhouette": float(sil.mean()),
            "negative_silhouettes": int((sil < 0).sum()), "min_cluster_size": int(counts.min()),
            "max_cluster_size": int(counts.max()), "cluster_sizes": ";".join(map(str, counts)),
            "iterations": int(km.n_iter_)}, sil


def evaluate_k(z, cfg):
    models, rows, individuals = {}, [], []
    for k in cfg["k_values"]:
        km = fit_kmeans(z, k, cfg)
        row, sil = metrics(km, z)
        models[k] = km
        rows.append(dict(row, model_seed=cfg["model_seed"], representation="A"))
        individuals.append(sil)
    return models, pd.DataFrame(rows), np.asarray(individuals).T


def choose_k(z, by_k, cfg):
    """Regola dichiarata: rosa interna, stabilità seed, parsimonia entro 0.02 silhouette."""
    ranked = by_k.sort_values(["silhouette", "k"], ascending=[False, True])
    best = int(ranked.iloc[0].k)
    neighbors = [k for k in cfg["k_values"] if abs(k-best) == 1]
    neighbor = int(by_k.set_index("k").loc[neighbors].silhouette.idxmax())
    shortlist = sorted(set([best, neighbor, 5]))
    seed_rows, pair_rows = [], []
    for k in shortlist:
        labels = {}
        for seed in cfg["seed_checks"]:
            km = fit_kmeans(z, k, cfg, seed)
            row, _ = metrics(km, z)
            seed_rows.append(dict(row, model_seed=seed, representation="A"))
            labels[seed] = km.labels_
        for a, b in combinations(cfg["seed_checks"], 2):
            pair_rows.append({"k": k, "seed_a": a, "seed_b": b,
                              "ari": adjusted_rand_score(labels[a], labels[b])})
    seed_df, pairs = pd.DataFrame(seed_rows), pd.DataFrame(pair_rows)
    stable = pairs.groupby("k").ari.median()
    plausible = [k for k in shortlist if
        float(by_k.set_index("k").loc[k, "silhouette"]) >= float(ranked.iloc[0].silhouette)-cfg["selection_silhouette_tolerance"]
        and stable[k] >= cfg["selection_seed_ari_min"]
        and int(seed_df.loc[seed_df.k.eq(k), "min_cluster_size"].min()) >= cfg["small_cluster_size"]]
    chosen = min(plausible) if plausible else best
    decision = {"selected_k": chosen, "best_silhouette_k": best, "shortlist": shortlist,
                "eligible_by_rule": plausible, "seed_pair_median_ari": {str(k): float(stable[k]) for k in shortlist},
                "rule": "Tra migliore silhouette, miglior vicino e K=5: K minimo entro 0.02 dal massimo, "
                        "ARI mediano fra seed >=0.90 e tutti i gruppi >=10. In assenza: massimo silhouette, "
                        "con limiti espliciti. Pos non viene consultata.",
                "fallback_used": not bool(plausible)}
    return chosen, seed_df, pairs, decision


def align_labels(reference, other):
    """Allineamento ungherese solo descrittivo; ARI usa sempre le etichette originali."""
    ref, alt = np.asarray(reference), np.asarray(other)
    left, right = np.unique(ref), np.unique(alt)
    counts = np.array([[((ref == a) & (alt == b)).sum() for b in right] for a in left])
    i, j = linear_sum_assignment(-counts)
    mapping = {int(right[b]): int(left[a]) for a, b in zip(i, j)}
    return np.array([mapping[int(label)] for label in alt]), mapping


def membership_table(x, z, km, players, rep, scaler):
    row, sil = metrics(km, z)
    distances = pairwise_distances(z, km.cluster_centers_)
    order = np.argsort(distances, axis=1)
    labels = km.labels_
    table = players[["Player", "Pos", "Team", "G", "MP"]].join(x)
    table["representation"] = rep
    table["k"] = km.n_clusters
    table["cluster"] = labels
    table["distance_to_centroid"] = distances[np.arange(len(x)), labels]
    table["second_cluster"] = order[:, 1]
    table["second_distance"] = np.take_along_axis(distances, order[:, 1:2], axis=1).ravel()
    table["distance_margin"] = table.second_distance - table.distance_to_centroid
    table["silhouette"] = sil
    original = scaler.inverse_transform(km.cluster_centers_)
    means = x.groupby(labels).mean().reindex(range(km.n_clusters)).to_numpy()
    if not np.allclose(original, means, atol=1e-8):
        raise RuntimeError("I centroidi invertiti non corrispondono alle medie dei membri")
    cz = pd.DataFrame(km.cluster_centers_, columns=x.columns).rename_axis("cluster")
    co = pd.DataFrame(original, columns=x.columns).rename_axis("cluster")
    for frame in (cz, co):
        frame["n"] = np.bincount(labels, minlength=km.n_clusters)
    return table, cz, co, row

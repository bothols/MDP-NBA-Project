"""Controlli sui risultati congelati, nomi motivati e selezione trasparente dei casi."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

ID = "Player-additional"
FEATURES = ["PTS36", "AST36", "ORB36", "DRB36", "STL36", "BLK36", "TOV36", "3PA36"]
LABELS = {"PTS36": "Punti", "AST36": "Assist", "ORB36": "Rimbalzi offensivi", "DRB36": "Rimbalzi difensivi",
          "STL36": "Recuperi", "BLK36": "Stoppate", "TOV36": "Palle perse", "3PA36": "Tentativi da tre", "REB36": "Rimbalzi totali"}
ROLES = {"PG": "Playmaker", "SG": "Guardia", "SF": "Ala piccola", "PF": "Ala grande", "C": "Centro"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")


def empirical_percentiles(frame):
    """Stessa popolazione di riferimento per tutte le persone e tutti i confronti."""
    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError("Percentili con input mancanti o infiniti")
    return frame.rank(method="average", pct=True)*100


def check_relation(left, right, relation):
    same_role, same_cluster = left.Pos == right.Pos, left.cluster == right.cluster
    valid = {"same_role_different_profile": same_role and not same_cluster,
             "different_role_same_profile": not same_role and same_cluster,
             "same_role_same_profile": same_role and same_cluster}
    if relation not in valid or not valid[relation]:
        raise ValueError(f"Il confronto dichiarato non corrisponde ai dati: {relation}")


def check_profile_names(z, cfg):
    if set(z.index) != {p["cluster"] for p in cfg["profiles"]}:
        raise ValueError("Profili non corrispondenti alle etichette del modello")
    for profile in cfg["profiles"]:
        row = z.loc[profile["cluster"]]
        if row[profile["anchor"]] < profile["min_anchor_z"]:
            raise ValueError(f"Nome non sostenuto dal centroide: {profile['name']}")
        if "max_feature" in profile and row[profile["max_feature"]] > profile["max_z"]:
            raise ValueError(f"Descrizione non sostenuta dal centroide: {profile['name']}")
        for feature,limit in profile.get("support_min_z",{}).items():
            if row[feature] < limit:
                raise ValueError(f"Descrizione non sostenuta dalla caratteristica {feature}: {profile['name']}")
        for feature,limit in profile.get("support_max_z",{}).items():
            if row[feature] > limit:
                raise ValueError(f"Descrizione non sostenuta dalla caratteristica {feature}: {profile['name']}")


def load_bundle(root, cfg):
    root = Path(root)
    output = root / "output"
    state = load_json(output / "run_manifest.json")
    if not state["complete"] or state["quick"]:
        raise ValueError("Occorre l'esecuzione completa prima dei grafici della presentazione")
    inputs = {}
    for filename, digest in state["cached_files"].items():
        if sha(output / filename) != digest:
            raise ValueError(f"Output originale modificato: {filename}")
    for filename, digest in state["processed_files"].items():
        if sha(root / filename) != digest:
            raise ValueError(f"Dati elaborati modificati: {filename}")
    if sha(root / "data/raw/players_2025_26_totals.csv") != state["data_sha256"]:
        raise ValueError("Il dataset non coincide con la copia verificata")

    def read(name, index_col=None):
        inputs[name] = sha(output / name)
        return pd.read_csv(output / name, index_col=index_col)

    players = read("tables/players_A_k5.csv", ID)
    two = read("tables/players_A_k2.csv", ID)
    centers = read("tables/centroids_original_units_A_k5.csv", "cluster")
    zcenters = read("tables/centroids_z_A_k5.csv", "cluster")
    counts = read("tables/cluster_position_counts_A_k5.csv", "cluster")
    pca = read("tables/pca_A_k5.csv", ID)
    k_metrics = read("tables/metrics_by_k.csv")
    representatives = read("tables/representative_players.csv")
    permutation = read("tables/permutation_maxima.csv")
    summary = load_json(output / "summary.json")
    inputs["summary.json"] = sha(output / "summary.json")
    inputs["scaler_A.json"] = sha(output / "scaler_A.json")
    scaler = load_json(output / "scaler_A.json")
    if not players.index.is_unique or not players.index.equals(two.index) or not players.index.equals(pca.index):
        raise ValueError("ID non unici o non allineati")
    if len(players) != summary["n_eligible"] or cfg["detail_k"] != 5 or cfg["representation"] != "A":
        raise ValueError("Configurazione descrittiva incompatibile con gli output")
    if not np.isfinite(players[FEATURES].to_numpy()).all():
        raise ValueError("Caratteristiche non finite")
    means = players.groupby("cluster")[FEATURES].mean().reindex(centers.index)
    if not np.allclose(means, centers[FEATURES], atol=1e-8):
        raise ValueError("Centroidi originali diversi dalle medie dei membri")
    if not np.array_equal(players.groupby("cluster").size().reindex(centers.index), centers.n):
        raise ValueError("Numerosità dei profili incoerente")
    actual_counts = pd.crosstab(players.cluster, players.Pos).reindex(index=counts.index, columns=counts.columns, fill_value=0)
    if not np.array_equal(actual_counts, counts):
        raise ValueError("Conteggi dei ruoli diversi dalle assegnazioni")
    if not np.allclose((means-np.array(scaler["mean"]))/np.array(scaler["scale"]), zcenters[FEATURES], atol=1e-8):
        raise ValueError("Z-score dei centroidi non coerenti con lo scaler originale")
    check_profile_names(zcenters, cfg)
    players["REB36"] = players.ORB36 + players.DRB36
    normalized = (players[FEATURES]-np.array(scaler["mean"]))/np.array(scaler["scale"])
    display_features=list(dict.fromkeys(cfg["radar_features"]+cfg.get("role_features",[])))
    percentiles = empirical_percentiles(players[display_features])
    names = {p["cluster"]: p["name"] for p in cfg["profiles"]}
    players["profile_name"] = players.cluster.map(names)
    examples = []
    for profile in cfg["profiles"]:
        player = players.loc[profile["example_id"]]
        if player.cluster != profile["cluster"]:
            raise ValueError(f"Esempio assegnato a un altro profilo: {player.Player}")
        examples.append(dict(player_id=player.name, Player=player.Player, position=player.Pos,
                             cluster=int(player.cluster), profile_name=profile["name"],
                             silhouette=float(player.silhouette), distance_margin=float(player.distance_margin),
                             selection="caso_noto_illustrativo"))
    for role, pid in cfg["role_examples"].items():
        if players.loc[pid, "Pos"] != role:
            raise ValueError(f"Ruolo dichiarato non coerente per {pid}")
    for comparison in cfg["comparisons"]:
        a, b = players.loc[comparison["left"]], players.loc[comparison["right"]]
        check_relation(a, b, comparison["relation"])
        if min(a.MP, b.MP) < 500 or min(a.G, b.G) < 20:
            raise ValueError("Confronto con un giocatore non eleggibile")
    reps = representatives.loc[representatives.representation.eq("A") & representatives.k.eq(5)].copy()
    expected_reps = (players.sort_values(["cluster", "distance_to_centroid", "Player"])
                     .groupby("cluster").head(3).index)
    if set(reps[ID]) != set(expected_reps):
        raise ValueError("Rappresentanti originali non corrispondenti ai tre più vicini ai centri")
    return {"players": players, "two": two, "centers": centers, "zcenters": zcenters,
            "counts": counts, "pca": pca, "k_metrics": k_metrics, "representatives": reps,
            "permutation": permutation, "summary": summary, "normalized": normalized,
            "percentiles": percentiles, "examples": pd.DataFrame(examples), "inputs": inputs,
            "source_state": state}


def export_tables(bundle, cfg, dest):
    dest = Path(dest);dest.mkdir(parents=True, exist_ok=True)
    def csv(frame, name, index=False):
        frame.to_csv(dest/name, index=index, encoding="utf-8-sig", float_format="%.12g")
    evidence = []
    for profile in cfg["profiles"]:
        cluster = profile["cluster"]
        for feature in FEATURES:
            evidence.append({"cluster": cluster, "profile_name": profile["name"], "n": int(bundle["centers"].loc[cluster,"n"]),
                             "feature": feature, "feature_label": LABELS[feature],
                             "mean_per36": float(bundle["centers"].loc[cluster,feature]),
                             "index_vs_sample_mean": float(bundle["centers"].loc[cluster,feature]/bundle["players"][feature].mean()*100),
                             "z_score": float(bundle["zcenters"].loc[cluster,feature]),
                             "is_naming_anchor": feature == profile["anchor"]})
    csv(pd.DataFrame(evidence), "profile_evidence.csv")
    csv(bundle["examples"], "known_profile_examples.csv")
    csv(bundle["representatives"], "nearest_centroid_examples.csv")
    csv(bundle["percentiles"], "radar_percentiles.csv", True)
    csv(bundle["players"], "players_with_named_profiles.csv", True)
    cases, values = [], []
    for item in cfg["comparisons"]:
        a, b = bundle["players"].loc[item["left"]], bundle["players"].loc[item["right"]]
        distance = float(np.linalg.norm(bundle["normalized"].loc[a.name]-bundle["normalized"].loc[b.name]))
        cases.append({"comparison": item["key"], "left_id": a.name, "right_id": b.name,
                      "left_name": a.Player, "right_name": b.Player,
                      "left_position": a.Pos, "right_position": b.Pos,
                      "left_cluster": int(a.cluster), "right_cluster": int(b.cluster),
                      "relation": item["relation"], "distance_in_original_8d_space": distance})
        for pid in [a.name,b.name]:
            for feature in cfg["radar_features"]:
                values.append({"comparison": item["key"], "player_id": pid, "player": bundle["players"].loc[pid,"Player"],
                               "feature": feature, "per36": float(bundle["players"].loc[pid,feature]),
                               "percentile": float(bundle["percentiles"].loc[pid,feature])})
    csv(pd.DataFrame(cases), "comparison_cases.csv")
    csv(pd.DataFrame(values), "comparison_values.csv")
    role_rows = [dict(position=role, player_id=pid, player=bundle["players"].loc[pid,"Player"],
                      profile=bundle["players"].loc[pid,"profile_name"]) for role,pid in cfg["role_examples"].items()]
    csv(pd.DataFrame(role_rows), "known_role_examples.csv")

"""Pipeline completa; la cache viene accettata solo per dati, codice e ambiente identici."""
from __future__ import annotations

from datetime import datetime
from importlib.metadata import version
import hashlib
import json
import platform
from pathlib import Path
import time
from zoneinfo import ZoneInfo

import joblib
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

from .data import (ID, ROLES, sha256, write_json, validate_raw, select_season_totals,
                   filter_players, make_features, describe_features)
from .model import (fit_scaler, fit_kmeans, evaluate_k, choose_k, membership_table, align_labels)
from .validation import check_stability, sensitivity, permutation_reference


def save_csv(frame, path, index=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=index, encoding="utf-8-sig", float_format="%.12g")


def fingerprint(root, cfg, source_hash, versions):
    code = "".join(sha256(Path(__file__).parent / f) for f in
                   ["data.py", "model.py", "validation.py", "pipeline.py"])
    return hashlib.sha256((json.dumps(cfg, sort_keys=True) + source_hash + code +
                           json.dumps(versions, sort_keys=True)).encode()).hexdigest()


def compare_positions(table):
    counts = pd.crosstab(table.cluster, table.Pos).reindex(columns=ROLES, fill_value=0)
    rows = counts.div(counts.sum(axis=1), axis=0)
    cols = counts.div(counts.sum(axis=0), axis=1)
    concentration = pd.DataFrame({"n": counts.sum(axis=0), "most_frequent_cluster": counts.idxmax(axis=0),
                                  "largest_cluster_share": cols.max(axis=0)})
    concentration.index.name = "position"
    return counts, rows, cols, concentration


def run_project(root: Path, quick=False, force=False, figures_only=False, progress=print):
    root = Path(root).resolve()
    cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
    if quick:
        cfg.update(subsample_repeats=5, permutation_repeats=5, n_init=10, seed_checks=[0, 1, 2])
    out = root / ("output_quick" if quick else "output")
    out.mkdir(parents=True, exist_ok=True)
    tables, processed = out / "tables", root / ("data/processed_quick" if quick else "data/processed")
    tables.mkdir(exist_ok=True)
    processed.mkdir(parents=True, exist_ok=True)
    raw_path = root / "data/raw/players_2025_26_totals.csv"
    source = json.loads((root / "data/raw/source_manifest.json").read_text(encoding="utf-8"))
    data_hash = sha256(raw_path)
    if data_hash != source["sha256"]:
        raise ValueError("SHA-256 del CSV diverso dal manifest. Ripristinare la copia congelata; non aggiornare il manifest alla cieca.")
    packages = ["numpy", "pandas", "scikit-learn", "scipy", "matplotlib", "seaborn", "joblib", "threadpoolctl"]
    versions = {p: version(p) for p in packages}
    versions["python"] = platform.python_version()
    token = fingerprint(root, cfg, data_hash, versions)
    state_path = out / "run_manifest.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    cache_ok = (state.get("fingerprint") == token and state.get("complete", False) and
                all((out / p).is_file() and sha256(out / p) == digest
                    for p, digest in state.get("cached_files", {}).items()) and bool(state.get("cached_files")) and
                all((root / p).is_file() and sha256(root / p) == digest
                    for p, digest in state.get("processed_files", {}).items()) and bool(state.get("processed_files")))
    if figures_only and not cache_ok:
        raise ValueError("Risultati completi compatibili assenti: eseguire prima l'analisi completa.")
    if cache_ok and not force:
        progress("Risultati numerici verificati: riuso della cache, rigenerazione di figure e relazione.")
        from .figures import export_figures
        from .report import write_report
        export_figures(root, out)
        write_report(root, out)
        state["rendered_at"] = datetime.now(ZoneInfo("Europe/Rome")).isoformat()
        state["render_code_sha256"] = {name: sha256(Path(__file__).parent / name)
                                      for name in ["figures.py", "report.py"]}
        write_json(state_path, state)
        return json.loads((out / "summary.json").read_text(encoding="utf-8"))

    started = time.perf_counter()
    state = {"fingerprint": token, "complete": False, "quick": quick,
             "started_at": datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
             "data_sha256": data_hash, "source": source, "config": cfg, "versions": versions,
             "code_sha256": {f.name: sha256(f) for f in (root / "src/nba_profiles").glob("*.py")},
             "metadata_scope": "Parametri, seed, hash e versioni si applicano a tutti i file di questo output; "
                               "rappresentazione e K sono indicati nei nomi o nelle colonne."}
    write_json(state_path, state)
    progress("1/7 - Audit del CSV congelato e campione")
    raw = pd.read_csv(raw_path)
    d, audit = validate_raw(raw)
    audit["data_sha256"] = data_hash
    write_json(out / "audit.json", audit)
    if not audit["valid"]:
        raise ValueError("Audit fallito. Dettagli e righe anomale in output/audit.json; il clustering è interrotto.")
    try:
        players, stints = select_season_totals(d)
    except ValueError as exc:
        audit.update(valid=False, deduplication_error=str(exc))
        write_json(out / "audit.json", audit)
        raise
    eligible, excluded = filter_players(players, cfg["min_games"], cfg["min_minutes"])
    audit.update(unique_players=len(players), eligible_players=len(eligible),
                 team_stint_rows_removed=len(stints), multi_team_players=int(players.Team.str.fullmatch(r"(?:\d+TM|TOT)").sum()),
                 roles_filtered={r: int(eligible.Pos.eq(r).sum()) for r in ROLES})
    write_json(out / "audit.json", audit)
    save_csv(players, processed / "players_season.csv")
    save_csv(eligible, processed / "players_eligible.csv")
    save_csv(excluded, processed / "players_excluded.csv")
    save_csv(stints, processed / "team_stints_removed.csv", index=False)
    features = {rep: make_features(eligible, rep) for rep in ["A", "B"]}
    if not features["A"].index.equals(features["B"].index):
        raise RuntimeError("ID/ordine non identici nelle due rappresentazioni")
    scalers, spaces = {}, {}
    for rep, x in features.items():
        save_csv(x, processed / f"features_{rep}.csv")
        save_csv(describe_features(x), tables / f"descriptive_{rep}.csv")
        before = make_features(players, rep, allow_undefined=True)
        save_csv(describe_features(before), tables / f"descriptive_before_filter_{rep}.csv")
        save_csv(before, processed / f"features_before_filter_{rep}.csv")
        save_csv(x.corr(), tables / f"correlations_{rep}.csv")
        scalers[rep], spaces[rep] = fit_scaler(x)
        write_json(out / f"scaler_{rep}.json", {"features": x.columns.tolist(),
                   "mean": scalers[rep].mean_.tolist(), "scale": scalers[rep].scale_.tolist(),
                   "n": len(x), "ddof": 0})

    with threadpool_limits(limits=cfg["threads"]):
        progress("2/7 - Griglia K e scelta interna, senza Pos")
        models_a, by_k, individual_grid = evaluate_k(spaces["A"], cfg)
        save_csv(by_k, tables / "metrics_by_k.csv", index=False)
        save_csv(pd.DataFrame(individual_grid, index=eligible.index,
                             columns=[f"K{k}" for k in cfg["k_values"]]), tables / "silhouettes_by_k.csv")
        kstar, seeds, pairs, decision = choose_k(spaces["A"], by_k, cfg)
        save_csv(seeds, tables / "metrics_by_seed.csv", index=False)
        save_csv(pairs, tables / "seed_pair_ari.csv", index=False)
        write_json(out / "k_selection.json", decision)
        progress(f"K* = {kstar}; motivazione salvata in k_selection.json")

        progress("3/7 - Modelli A/B, confronto con ruoli, centroidi ed esempi")
        models = {("A", k): models_a[k] for k in sorted(set([kstar, 5]))}
        models.update({("B", k): fit_kmeans(spaces["B"], k, cfg) for k in sorted(set([kstar, 5]))})
        summary_models, comparisons, representatives, boundaries, names = [], [], [], [], []
        main_tables = {}
        for (rep, k), km in models.items():
            tag = f"{rep}_k{k}"
            table, cz, co, row = membership_table(features[rep], spaces[rep], km, eligible, rep, scalers[rep])
            save_csv(table, tables / f"players_{tag}.csv")
            save_csv(cz, tables / f"centroids_z_{tag}.csv")
            save_csv(co, tables / f"centroids_original_units_{tag}.csv")
            counts, rows, cols, concentration = compare_positions(table)
            if counts.to_numpy().sum() != len(eligible):
                raise RuntimeError("Totale tabella ruoli non coerente")
            for label, frame in [("counts", counts), ("shares_by_cluster", rows), ("shares_by_position", cols),
                                  ("concentration", concentration)]:
                save_csv(frame, tables / f"cluster_position_{label}_{tag}.csv")
            summary_models.append(dict(row, representation=rep, model_seed=cfg["model_seed"],
                                       ari_positions=adjusted_rand_score(table.Pos, table.cluster)))
            reps = table.sort_values(["cluster", "distance_to_centroid", "Player"]).groupby("cluster", sort=True).head(3)
            representatives.append(reps.reset_index())
            boundaries.append(table.nsmallest(10, "distance_margin").reset_index())
            for cluster in cz.index:
                values = cz.loc[cluster, features[rep].columns]
                high = values.sort_values(ascending=False).head(2)
                low = values.sort_values().head(1)
                # Etichetta fattuale, senza categorie tattiche imposte prima dei risultati.
                label = " / ".join(f"{f} {v:+.2f}z" for f, v in high.items()) + "; " + \
                        " / ".join(f"{f} {v:+.2f}z" for f, v in low.items())
                names.append({"representation": rep, "k": k, "cluster": int(cluster), "n": int(cz.loc[cluster, "n"]),
                              "data_based_description": label})
            pca = PCA(n_components=2, svd_solver="full")
            xy = pca.fit_transform(spaces[rep])
            coordinates = pd.DataFrame(xy, columns=["PC1", "PC2"], index=eligible.index)
            coordinates["cluster"] = table.cluster
            coordinates["position"] = table.Pos
            save_csv(coordinates, tables / f"pca_{tag}.csv")
            write_json(out / f"pca_{tag}.json", {"explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
                       "use": "Solo visualizzazione; K-means stimato nello spazio completo."})
            joblib.dump({"features": features[rep].columns.tolist(), "scaler": scalers[rep], "model": km,
                         "representation": rep, "data_sha256": data_hash, "config": cfg}, out / f"model_{tag}.joblib")
            if k == kstar:
                main_tables[rep] = table
        save_csv(pd.DataFrame(summary_models), tables / "model_summary.csv", index=False)
        save_csv(pd.DataFrame(names), tables / "profile_descriptions.csv", index=False)
        save_csv(pd.concat(representatives, ignore_index=True), tables / "representative_players.csv", index=False)
        save_csv(pd.concat(boundaries, ignore_index=True), tables / "boundary_players.csv", index=False)

        final = eligible[["Player", "Pos", "Team", "G", "MP"]].join(features["A"])
        final["3PAr"] = features["B"]["3PAr"]
        for k in sorted(set([kstar, 5])):
            a, b = models[("A", k)].labels_, models[("B", k)].labels_
            aligned, mapping = align_labels(a, b)
            ari = adjusted_rand_score(a, b)
            comparisons.append({"k": k, "ari_A_B": ari, "changed_after_alignment": int((a != aligned).sum()),
                                "n": len(a), "fraction_changed_after_alignment": float((a != aligned).mean())})
            transition = pd.crosstab(pd.Series(a, name="cluster_A"), pd.Series(b, name="cluster_B"))
            save_csv(transition, tables / f"transition_A_B_k{k}.csv")
            write_json(out / f"label_alignment_k{k}.json", {"B_to_A": {str(key): val for key, val in mapping.items()},
                       "purpose": "Solo descrivere chi cambia, senza modificare modelli o ARI."})
            final[f"cluster_A_k{k}"] = a
            final[f"cluster_B_k{k}"] = b
            final[f"cluster_B_aligned_k{k}"] = aligned
            final[f"changed_A_B_k{k}"] = a != aligned
        for rep in ["A", "B"]:
            for field in ["distance_to_centroid", "second_cluster", "second_distance", "distance_margin", "silhouette"]:
                final[f"{rep}_{field}"] = main_tables[rep][field]
        save_csv(final, tables / "players_with_clusters.csv")
        save_csv(pd.DataFrame(comparisons), tables / "representation_comparison.csv", index=False)

        # Approfondimenti mirati: le modifiche sono separate, a K e campione fissi.
        targeted_ks = [row["k"] for row in comparisons if row["ari_A_B"] < cfg["ablation_ari_trigger"]]
        if targeted_ks:
            ablations = []
            a = features["A"]
            variants = {"drop_PTS_TOV_only": a.drop(columns=["PTS36", "TOV36"]),
                        "replace_3PA36_only": a.drop(columns="3PA36").assign(**{"3PAr": features["B"]["3PAr"]})}
            for target_k in targeted_ks:
                for name, x in variants.items():
                    _, z = fit_scaler(x)
                    km = fit_kmeans(z, target_k, cfg)
                    ablations.append({"variant": name, "k": target_k, "n": len(x),
                                      "ari_vs_A": adjusted_rand_score(models[("A", target_k)].labels_, km.labels_),
                                      "ari_vs_B": adjusted_rand_score(models[("B", target_k)].labels_, km.labels_)})
                    save_csv(pd.DataFrame({"cluster": km.labels_}, index=x.index), tables / f"ablation_labels_{name}_k{target_k}.csv")
            save_csv(pd.DataFrame(ablations), tables / "ablation_comparison.csv", index=False)

        references = {rep: models[(rep, kstar)].labels_ for rep in ["A", "B"]}
        progress("4/7 - Cento sottocampioni abbinati A/B, scaler ristimati")
        stability, inclusion = check_stability(features, references, kstar, cfg, progress)
        save_csv(stability, tables / "subsample_stability.csv", index=False)
        save_csv(inclusion, tables / "subsample_membership.csv", index=False)
        progress("5/7 - Soglie 300/750 minuti e scale alternative")
        sensitivities, details = sensitivity(players, eligible, features, references, kstar, cfg)
        save_csv(sensitivities, tables / "sensitivity.csv", index=False)
        save_csv(details, tables / "sensitivity_players.csv", index=False)
        progress("6/7 - Cento repliche rimescolate, nove K per replica")
        perm, maxima = permutation_reference(spaces["A"], cfg, progress)
        save_csv(perm, tables / "permutation_scores.csv", index=False)
        save_csv(maxima, tables / "permutation_maxima.csv", index=False)

    t_real = float(by_k.silhouette.max())
    distribution = maxima.max_silhouette.to_numpy()
    summary = {"quick": quick, "n_raw": len(raw), "n_season": len(players), "n_eligible": len(eligible),
               "k_star": kstar, "models": summary_models, "representation_comparison": comparisons,
               "stability": {rep: {"median": float(group.ari.median()), "p10": float(group.ari.quantile(.1)),
                                    "p90": float(group.ari.quantile(.9)), "repeats": len(group)}
                             for rep, group in stability.groupby("representation")},
               "permutation": {"T_real": t_real, "T_shuffled_median": float(np.median(distribution)),
                               "T_shuffled_p10": float(np.quantile(distribution, .1)),
                               "T_shuffled_p90": float(np.quantile(distribution, .9)),
                               "fraction_ge_real": float((distribution >= t_real).mean()),
                               "n_ge_real": int((distribution >= t_real).sum()),
                               "repeats": len(distribution),
                               "note": "Quota diagnostica empirica, non probabilità di esistenza di categorie naturali."},
               "elapsed_numeric_seconds": round(time.perf_counter()-started, 3)}
    write_json(out / "summary.json", summary)
    progress("7/7 - Figure SVG/PNG a 300 dpi e relazione leggibile")
    from .figures import export_figures
    from .report import write_report
    export_figures(root, out)
    write_report(root, out)
    state.update(complete=True, finished_at=datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
                 elapsed_total_seconds=round(time.perf_counter()-started, 3))
    state["cached_files"] = {p.relative_to(out).as_posix(): sha256(p) for p in out.rglob("*") if p.is_file()
                             and p != state_path and not ("figures" in p.parts) and p.name not in ["relazione.html", "risultati.md"]}
    state["processed_files"] = {p.relative_to(root).as_posix(): sha256(p) for p in processed.glob("*.csv")}
    write_json(state_path, state)
    progress(f"Completato in {state['elapsed_total_seconds']:.1f} s. Relazione: {out / 'relazione.html'}")
    return summary

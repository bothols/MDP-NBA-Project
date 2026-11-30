"""Figure scientifiche statiche; nessuna stima numerica viene ripetuta qui."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
import seaborn as sns

from .data import ID, ROLES

COLORS = sns.color_palette("colorblind", 10)


def export_figures(root: Path, out: Path):
    tables, dest = out / "tables", out / "figures"
    dest.mkdir(exist_ok=True)
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
    kstar = summary["k_star"]
    processed = root / ("data/processed_quick" if summary["quick"] else "data/processed")
    eligible = pd.read_csv(processed / "players_eligible.csv", index_col=ID)
    players = pd.read_csv(processed / "players_season.csv", index_col=ID)
    sns.set_theme(style="whitegrid", context="notebook", palette="colorblind",
                  rc={"font.family": "DejaVu Sans", "axes.titleweight": "bold", "axes.labelcolor": "#243c50",
                      "text.color": "#163047", "axes.edgecolor": "#c9d4dc", "grid.color": "#e5ebef",
                      "figure.facecolor": "white", "axes.spines.top": False, "axes.spines.right": False,
                      "svg.fonttype": "none"})
    index = []

    def read(name, **kwargs):
        return pd.read_csv(tables / name, **kwargs)

    def save(fig, name, title, note=""):
        fig.suptitle(title, fontsize=17, fontweight="bold", x=.02, ha="left")
        if note:
            fig.text(.02, -.035, textwrap.fill(note, 145), fontsize=9, color="#526777", va="top")
        fig.savefig(dest / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
        fig.savefig(dest / f"{name}.svg", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        index.append({"name": name, "title": title, "note": note})

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), layout="constrained")
    sizes = [summary["n_raw"], summary["n_season"], summary["n_eligible"]]
    axes[0].barh(["Righe sorgente", "Giocatori unici", "Campione principale"], sizes, color=["#b7c9d4", "#528ba1", "#087f8c"])
    axes[0].invert_yaxis()
    axes[0].set(xlim=(0, max(sizes)*1.15), xlabel="Numero di righe / giocatori")
    for i, value in enumerate(sizes):
        axes[0].text(value+8, i, str(value), va="center", fontweight="bold")
    role_counts = eligible.Pos.value_counts().reindex(ROLES)
    axes[1].bar(ROLES, role_counts, color=COLORS[:5])
    axes[1].bar_label(axes[1].containers[0], padding=4)
    axes[1].set(ylabel="Giocatori eleggibili", ylim=(0, role_counts.max()*1.18))
    save(fig, "01_campione", "Dal CSV al campione di analisi", "Soglia principale: almeno 20 partite e 500 minuti. I totali stagionali sostituiscono gli stint di squadra.")

    example = np.array([[10, 1], [12, 9], [28, 1], [30, 9]], dtype=float)
    standard = (example-example.mean(axis=0))/example.std(axis=0)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
    for ax, points, title in zip(axes, [example, standard], ["Tassi originali", "Standardizzazione (ddof = 0)"]):
        ax.scatter(*points.T, s=90, c=[COLORS[0]]*4)
        for label, point in zip("ABCD", points):
            ax.annotate(label, point, xytext=(6, 5), textcoords="offset points", fontweight="bold")
        ax.plot(points[[0, 1], 0], points[[0, 1], 1], color=COLORS[1], label=f"A-B: {np.linalg.norm(points[0]-points[1]):.2f}")
        ax.plot(points[[0, 2], 0], points[[0, 2], 1], color=COLORS[2], label=f"A-C: {np.linalg.norm(points[0]-points[2]):.2f}")
        ax.set(title=title, xlabel="PTS36" if ax is axes[0] else "z(PTS36)", ylabel="AST36" if ax is axes[0] else "z(AST36)")
        ax.set_aspect("equal", adjustable="datalim")
        ax.margins(.25)
        ax.legend(loc="best", fontsize=9)
    save(fig, "02a_esempio_scala", "La scala può cambiare il vicino più prossimo", "Quattro giocatori inventati. Le distanze sono euclidee; ogni pannello mantiene la stessa unità sui propri due assi.")

    for rep in ["A", "B"]:
        x = pd.read_csv(processed / f"features_{rep}.csv", index_col=ID)
        before = pd.read_csv(processed / f"features_before_filter_{rep}.csv", index_col=ID)
        ncols = 4 if rep == "A" else 3
        fig, axes = plt.subplots(2, ncols, figsize=(13, 6), layout="constrained")
        for ax, feature in zip(axes.flat, x.columns):
            values = [before[feature].dropna(), x[feature]]
            ax.boxplot(values, tick_labels=["Prima", "Dopo"], patch_artist=True,
                       boxprops={"facecolor": "#acd2d8"}, medianprops={"color": "#a45224"},
                       flierprops={"markersize": 2, "alpha": .45})
            ax.set(title=feature, ylabel="Quota" if feature == "3PAr" else "Tasso per 36 minuti")
        save(fig, f"02b_distribuzioni_{rep}", f"Rappresentazione {rep}: distribuzioni prima e dopo il filtro",
             "Nessun outlier eliminato. Le scatole indicano quartili e mediana; i punti esterni ai baffi restano nell'analisi.")
        corr = read(f"correlations_{rep}.csv", index_col=0)
        fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
        sns.heatmap(corr, vmin=-1, vmax=1, center=0, cmap="vlag", annot=True, fmt=".2f", square=True,
                    cbar_kws={"label": "Correlazione di Pearson"}, ax=ax)
        save(fig, f"03_correlazioni_{rep}", f"Rappresentazione {rep}: relazioni tra le caratteristiche")

    fig, axes = plt.subplots(1, 3, figsize=(14, 4), layout="constrained")
    axes[0].scatter(players.MP, players.PTS, s=14, alpha=.6, color=COLORS[0])
    axes[0].set(xlabel="Minuti stagionali", ylabel="PTS (totale)", title="Punti e partecipazione")
    axes[1].scatter(players.MP, 36*players.PTS/players.MP, s=14, alpha=.6, color=COLORS[0])
    axes[1].set(xlabel="Minuti stagionali", ylabel="PTS36", title="Conversione per 36 minuti")
    axes[2].scatter(eligible.FGA, eligible["3PA"]/eligible.FGA, s=18, alpha=.6, color=COLORS[2])
    axes[2].yaxis.set_major_formatter(PercentFormatter(1))
    axes[2].set(xlabel="Tentativi dal campo (FGA)", ylabel="Quota di tentativi da tre (3PAr)", title="Quota e denominatore")
    save(fig, "02c_minuti_tentativi", "Totali, frequenze e quantità di osservazioni", "Primi due pannelli: tutti i giocatori stagionali; terzo: campione principale. Il per-36 non controlla ritmo o possessi.")

    by_k = read("metrics_by_k.csv")
    fig, axes = plt.subplots(1, 3, figsize=(14, 4), layout="constrained")
    for ax, metric, label in zip(axes, ["inertia", "silhouette", "min_cluster_size"],
                               ["Somma distanze al quadrato", "Silhouette media", "Membri del gruppo più piccolo"]):
        ax.plot(by_k.k, by_k[metric], "o-", color=COLORS[0])
        ax.axvline(kstar, color=COLORS[1], linestyle="--", label=f"K* = {kstar}")
        ax.set(xlabel="K", ylabel=label, xticks=by_k.k)
        ax.legend()
    save(fig, "04_scelta_k", "Scelta interna di K: separazione, compattezza e numerosità", "La scelta non usa Pos. Le dimensioni complete dei cluster per ogni K sono in metrics_by_k.csv.")

    # Scala cromatica unica fra tutte le heatmap dei centroidi.
    centroid_frames = [read(f"centroids_z_{rep}_k{k}.csv", index_col=0).drop(columns="n")
                       for rep in ["A", "B"] for k in sorted(set([kstar, 5]))]
    limit = max(float(np.abs(frame.to_numpy()).max()) for frame in centroid_frames)
    for rep in ["A", "B"]:
        for k in sorted(set([kstar, 5])):
            tag = f"{rep}_k{k}"
            centers = read(f"centroids_z_{tag}.csv", index_col=0)
            values = centers.drop(columns="n")
            labels = [f"C{i} · n={int(n)}" for i, n in centers.n.items()]
            fig, ax = plt.subplots(figsize=(11, max(3.2, .65*k+1.2)), layout="constrained")
            sns.heatmap(values, cmap="vlag", vmin=-limit, vmax=limit, center=0, annot=True, fmt=".2f",
                        yticklabels=labels, ax=ax, cbar_kws={"label": "z-score del centroide"})
            ax.set(ylabel="Cluster", xlabel="Caratteristica")
            save(fig, f"05_centroidi_{tag}", f"Profili {rep}, K={k}: caratteristiche dei centroidi",
                 "Scala cromatica identica fra tutti i confronti. Positivo = sopra la media della caratteristica; non indica un giocatore migliore.")

            coords = read(f"pca_{tag}.csv", index_col=ID)
            var = json.loads((out / f"pca_{tag}.json").read_text(encoding="utf-8"))["explained_variance_ratio"]
            fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharex=True, sharey=True, layout="constrained")
            for label in range(k):
                points = coords.loc[coords.cluster.eq(label)]
                axes[0].scatter(points.PC1, points.PC2, s=24, alpha=.75, color=COLORS[label], label=f"C{label} (n={len(points)})")
            for label, color in zip(ROLES, COLORS):
                points = coords.loc[coords.position.eq(label)]
                axes[1].scatter(points.PC1, points.PC2, s=24, alpha=.75, color=color, label=f"{label} (n={len(points)})")
            for ax, title in zip(axes, ["Colori: cluster", "Colori: ruoli della fonte"]):
                ax.set(xlabel=f"PC1 ({var[0]:.1%})", ylabel=f"PC2 ({var[1]:.1%})", title=title)
                ax.legend(fontsize=8, loc="best")
            save(fig, f"06_pca_{tag}", f"PCA di {rep}, K={k}: una proiezione, due letture",
                 f"Varianza spiegata totale: {sum(var):.1%}. Identiche coordinate nei due pannelli; clustering nello spazio completo. Gli assi A/B sono diversi.")

            row_share = read(f"cluster_position_shares_by_cluster_{tag}.csv", index_col=0)
            col_share = read(f"cluster_position_shares_by_position_{tag}.csv", index_col=0)
            counts = read(f"cluster_position_counts_{tag}.csv", index_col=0)
            fig, axes = plt.subplots(1, 2, figsize=(13, max(3.5, .55*k+1.5)), layout="constrained")
            for ax, frame, title in zip(axes, [row_share, col_share], ["Quali ruoli compongono il cluster?", "Come si distribuisce ogni ruolo?"]):
                sns.heatmap(frame*100, cmap="Blues", vmin=0, vmax=100, annot=True, fmt=".0f", ax=ax,
                            yticklabels=[f"C{i} (n={int(n)})" for i, n in counts.sum(axis=1).items()],
                            cbar_kws={"label": "%"})
                ax.set(title=title, xlabel="Ruolo", ylabel="Cluster")
            save(fig, f"07_cluster_ruoli_{tag}", f"Profili {rep}, K={k}: composizione e dispersione dei ruoli",
                 "Sinistra: ogni riga somma al 100%. Destra: ogni colonna somma al 100%. Conteggi assoluti disponibili nelle tabelle CSV.")

    stability = read("subsample_stability.csv")
    seed_pairs = read("seed_pair_ari.csv")
    transition = read(f"transition_A_B_k{kstar}.csv", index_col=0)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), layout="constrained")
    axes[0].boxplot([seed_pairs.loc[seed_pairs.k.eq(k), "ari"] for k in sorted(seed_pairs.k.unique())],
                    tick_labels=[str(k) for k in sorted(seed_pairs.k.unique())])
    axes[0].set(title=f"{int(seed_pairs.groupby('k').size().iloc[0])} coppie di seed per K", xlabel="K nella rosa", ylabel="ARI fra inizializzazioni", ylim=(-.05, 1.05))
    axes[1].boxplot([stability.loc[stability.representation.eq(rep), "ari"] for rep in ["A", "B"]], tick_labels=["A", "B"])
    axes[1].set(title=f"Sottocampioni dell'80% · K={kstar}", ylabel="ARI rispetto al proprio riferimento", ylim=(-.05, 1.05))
    sns.heatmap(transition, annot=True, fmt="d", cmap="Blues", ax=axes[2], cbar_kws={"label": "Giocatori"})
    axes[2].set(title=f"Passaggi A/B · K={kstar}", xlabel="Cluster B (ID originali)", ylabel="Cluster A")
    save(fig, "08_robustezza_AB", "Ripetibilità del modello e sensibilità alla rappresentazione",
         "I percentili descrivono le repliche, non intervalli di confidenza. I numeri dei cluster sono arbitrari; l'ARI non richiede di allinearli.")

    perm, maxima = read("permutation_scores.csv"), read("permutation_maxima.csv")
    q = perm.groupby("k").silhouette.quantile([.1, .5, .9]).unstack()
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5), layout="constrained")
    axes[0].fill_between(q.index, q[.1], q[.9], color=COLORS[0], alpha=.18, label="Rimescolati: percentili 10-90")
    axes[0].plot(q.index, q[.5], "o--", color=COLORS[0], label="Rimescolati: mediana")
    axes[0].plot(by_k.k, by_k.silhouette, "o-", color=COLORS[1], label="A osservata")
    axes[0].set(xlabel="K", ylabel="Silhouette nello spazio standardizzato", xticks=by_k.k)
    axes[0].legend(fontsize=9)
    axes[1].hist(maxima.max_silhouette, bins=15, color=COLORS[0], alpha=.8, label="Massimi rimescolati")
    axes[1].axvline(summary["permutation"]["T_real"], color=COLORS[1], linewidth=2, label="Massimo reale")
    axes[1].set(xlabel="T = massimo della silhouette su K=2,...,10", ylabel="Repliche")
    axes[1].legend(fontsize=9)
    save(fig, "09_riferimento_rimescolato", "Separazione osservata e riferimento a marginali preservate",
         f"{summary['permutation']['repeats']} repliche; stessa griglia e stessi parametri K-means. Il controllo non dimostra l'esistenza di categorie naturali.")

    reps = read("representative_players.csv")
    reps = reps.loc[reps.representation.eq("A") & reps.k.eq(kstar)]
    fig, axes = plt.subplots(1, kstar, figsize=(max(11, kstar*3.4), 4.5), squeeze=False, layout="constrained")
    for cluster, ax in enumerate(axes.flat):
        subset = reps.loc[reps.cluster.eq(cluster)]
        text = "\n\n".join(f"{row.Player}\n{row.Pos} · distanza {row.distance_to_centroid:.2f}\n"
                            f"PTS36 {row.PTS36:.1f} · AST36 {row.AST36:.1f}\n"
                            f"ORB36 {row.ORB36:.1f} · DRB36 {row.DRB36:.1f}"
                            for row in subset.itertuples())
        ax.text(.03, .98, text, transform=ax.transAxes, va="top", fontsize=10, linespacing=1.35)
        ax.set_title(f"Cluster {cluster}", color=COLORS[cluster])
        ax.axis("off")
    save(fig, "10_giocatori_rappresentativi", f"Tre giocatori vicini a ogni centroide · A, K={kstar}",
         "Selezione per distanza nello spazio completo standardizzato. Le distanze non sono probabilità; nomi, ruoli e altre caratteristiche sono nelle tabelle.")
    (dest / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")

"""Relazione locale con risultati effettivi e collegamenti ai dati esportati."""
from html import escape
import json
import pandas as pd


def write_report(root, out):
    s = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    decision = json.loads((out / "k_selection.json").read_text(encoding="utf-8"))
    cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
    k = s["k_star"]
    main = next(m for m in s["models"] if m["representation"] == "A" and m["k"] == k)
    perm = s["permutation"]
    ab = next(m for m in s["representation_comparison"] if m["k"] == k)
    stability = s["stability"]
    reference_text = ("Il massimo reale supera tutti i massimi rimescolati osservati."
                      if perm["n_ge_real"] == 0 else
                      f"{perm['n_ge_real']} repliche eguagliano o superano il massimo reale.")
    intro = (f"Il campione comprende {s['n_eligible']} giocatori su {s['n_season']} giocatori stagionali. "
             f"Nella rappresentazione A, K*={k}, silhouette media {main['silhouette']:.3f} e "
             f"ARI rispetto ai ruoli {main['ari_positions']:.3f}. "
             "La partizione descrive somiglianze statistiche nelle caratteristiche scelte; "
             "non identifica categorie naturali né misura direttamente la percezione umana.")
    paragraphs = [intro,
        f"K è scelto senza Pos. {decision['rule']} Rosa esaminata: {decision['shortlist']}. "
        f"Candidati ammissibili: {decision['eligible_by_rule']}. Fallback: {decision['fallback_used']}.",
        f"Riferimento rimescolato: T reale={perm['T_real']:.3f}; mediana dei massimi "
        f"rimescolati={perm['T_shuffled_median']:.3f}; percentili 10-90="
        f"[{perm['T_shuffled_p10']:.3f}, {perm['T_shuffled_p90']:.3f}]. {reference_text} "
        f"Quota empirica >= reale: {perm['n_ge_real']}/{perm['repeats']}. "
        "Le associazioni continue possono produrre questo risultato anche senza gruppi discreti.",
        f"Confronto A/B a K*={k}: ARI={ab['ari_A_B']:.3f}. Dopo allineamento ungherese descrittivo "
        f"cambiano gruppo {ab['changed_after_alignment']}/{ab['n']} giocatori "
        f"({ab['fraction_changed_after_alignment']:.1%}). I modelli e l'ARI conservano le etichette originali.",
        "Stabilità su sottocampioni dell'80%: " + "; ".join(
            f"{rep}: mediana ARI {v['median']:.3f}, percentili 10-90 [{v['p10']:.3f}, {v['p90']:.3f}], "
            f"{v['repeats']} repliche" for rep, v in stability.items()) + ". "
        "Gli stessi ID sono campionati in A/B e lo scaler è ristimato in ogni sottocampione. "
        "Questi percentili non sono intervalli di confidenza.",
        f"La silhouette media {main['silhouette']:.3f}, le {main['negative_silhouettes']} silhouette negative "
        "e i margini dai centroidi vanno letti insieme: K-means assegna comunque tutti i giocatori a un gruppo. "
        "Il confronto a K=5 offre una lettura più dettagliata, distinta dal modello principale."]
    limits = ("Una sola stagione e una selezione per minuti/partite. Il per-36 non controlla ritmo, possessi, "
              "utilizzo, compagni o tattica. STL e BLK non esauriscono la difesa. Pos è un'etichetta della fonte. "
              "K-means favorisce gruppi compatti ed è sensibile a scala ed estremi. Le silhouette di geometrie "
              "diverse non sono direttamente in competizione. B non ha un proprio controllo rimescolato: "
              "il risultato di A non si estende automaticamente a B. Nessuna conclusione causale o predittiva.")
    tables = out / "tables"

    def read(name):
        return pd.read_csv(tables / name)

    sections = [
        ("Modelli principali e confronto a cinque gruppi", read("model_summary.csv")[[
            "representation", "k", "silhouette", "ari_positions", "min_cluster_size", "negative_silhouettes"]]),
        ("Descrizioni basate sui centroidi", read("profile_descriptions.csv")),
        ("Sensibilità a partecipazione e scala", read("sensitivity.csv")),
        ("Eterogeneità dei ruoli nel modello principale A", read(f"cluster_position_concentration_A_k{k}.csv")),
        ("Rappresentazione A/B", read("representation_comparison.csv")),
    ]
    if (tables / "ablation_comparison.csv").exists() and any(
            row["ari_A_B"] < cfg["ablation_ari_trigger"] for row in s["representation_comparison"]):
        sections.append(("Approfondimento: modifiche alle caratteristiche applicate separatamente", read("ablation_comparison.csv")))
    representative = read("representative_players.csv")
    representative = representative.loc[representative.representation.eq("A") & representative.k.eq(k)]
    sections.append(("Tre esempi per cluster, scelti per vicinanza al centroide", representative[[
        "Player", "Pos", "cluster", "distance_to_centroid", "PTS36", "AST36", "ORB36", "DRB36"]]))
    boundary = read("boundary_players.csv")
    boundary = boundary.loc[boundary.representation.eq("A") & boundary.k.eq(k)].head(5)
    sections.append(("Casi di confine: un margine piccolo non è una probabilità", boundary[[
        "Player", "Pos", "cluster", "distance_to_centroid", "second_cluster", "second_distance", "distance_margin"]]))
    processed = root / ("data/processed_quick" if s["quick"] else "data/processed")
    final = read("players_with_clusters.csv")
    switched = final.loc[final[f"changed_A_B_k{k}"]].copy()
    switched = switched.sort_values("A_distance_margin").head(12)
    sections.append(("Esempi sensibili alla rappresentazione (ordinati per margine A)", switched[[
        "Player", "Pos", f"cluster_A_k{k}", f"cluster_B_k{k}", f"cluster_B_aligned_k{k}", "PTS36", "TOV36", "3PAr"]]))
    figure_index = json.loads((out / "figures/index.json").read_text(encoding="utf-8"))
    css = """body{font-family:Segoe UI,Arial,sans-serif;margin:0;color:#173348;background:#eef3f6;line-height:1.65}
    main{max-width:1160px;margin:auto;background:white;padding:48px}h1{font-size:42px;line-height:1.15;margin:12px 0 20px}
    h2{margin-top:46px;color:#126e78;font-size:25px}p{max-width:1000px}.eyebrow{letter-spacing:.12em;font-size:12px;font-weight:700}
    .lead{font-size:20px}.cards{display:flex;gap:16px;flex-wrap:wrap;margin:30px 0}.card{padding:20px;background:#edf6f7;flex:1;min-width:130px}
    .number{font-size:32px;font-weight:700}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px}
    th,td{padding:10px;text-align:left;border-bottom:1px solid #dbe5eb}th{background:#eaf2f6}figure{margin:36px 0}
    img{width:100%;height:auto}figcaption{font-size:13px;color:#506575}.muted{color:#526b79}a{color:#076e82}
    .notice{padding:16px;border-left:4px solid #bd642a;background:#fff5e9}code{background:#edf3f6;padding:2px 5px}
    @media print{body{background:white}main{padding:0}figure,table{break-inside:avoid}h2{break-after:avoid}}
    """
    html = ["<!doctype html><html lang='it'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
            "<title>Oltre i ruoli — Risultati Python</title>", f"<style>{css}</style><main>",
            "<div class='eyebrow'>PRINCIPI E MODELLI DELLA PERCEZIONE · NBA 2025/26</div>",
            "<h1>Oltre i ruoli:<br>i profili dei giocatori NBA</h1>"]
    if s["quick"]:
        html.append("<p class='notice'>PROVA TECNICA RIDOTTA: non sostituisce l'esecuzione completa del protocollo.</p>")
    html.append(f"<p class='lead'>{escape(paragraphs[0])}</p>")
    html.append("<div class='cards'>" + "".join(f"<div class='card'><div class='number'>{escape(str(v))}</div>{escape(label)}</div>"
        for v, label in [(s["n_eligible"], "Giocatori"), (k, "K principale"), (f"{main['silhouette']:.3f}", "Silhouette A"),
                         (f"{main['ari_positions']:.3f}", "ARI con i ruoli")]) + "</div>")
    html.append("<h2>Che cosa emerge e come leggerlo</h2>")
    html.extend(f"<p>{escape(p)}</p>" for p in paragraphs[1:])
    for title, frame in sections:
        html.append(f"<h2>{escape(title)}</h2><div class='scroll'>" +
                    frame.to_html(index=False, border=0, float_format=lambda x: f"{x:.3f}", escape=True) + "</div>")
    html.append("<h2>Figure per la presentazione</h2><p>PNG a 300 dpi e SVG vettoriali. Tutti i valori provengono dai CSV esportati.</p>")
    for f in figure_index:
        name = f["name"]
        html.append(f"<figure><a href='figures/{name}.svg'><img loading='lazy' src='figures/{name}.png' alt='{escape(f['title'], quote=True)}'></a>"
                    f"<figcaption><strong>{escape(f['title'])}.</strong> {escape(f['note'])} "
                    f"<a href='figures/{name}.svg'>SVG</a> · <a href='figures/{name}.png'>PNG</a></figcaption></figure>")
    html.append(f"<h2>Limiti</h2><p>{escape(limits)}</p>")
    html.append("<h2>Riproducibilità e fonti</h2><p>Dati, configurazione, versioni effettive, seed, hash e tempi: "
                "<a href='run_manifest.json'>run_manifest.json</a>. Controlli: <a href='audit.json'>audit.json</a>. "
                "Assegnazioni: <a href='tables/players_with_clusters.csv'>players_with_clusters.csv</a>. "
                "Scelta K: <a href='k_selection.json'>k_selection.json</a>.</p>"
                "<p><a href='https://www.basketball-reference.com/leagues/NBA_2026_totals.html'>Basketball-Reference, totals_stats 2025/26</a>; "
                "copia locale del 30 novembre 2026. Metodi e parametri: "
                "<a href='https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html'>KMeans</a>, "
                "<a href='https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html'>ARI</a>, "
                "<a href='https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.RobustScaler.html'>RobustScaler</a>.</p>"
                "<p class='muted'>Supporto dell'AI: progettazione, implementazione e verifica tecnica del codice. "
                "Prima della discussione, il gruppo deve comprendere formule, controlli e limiti e dichiarare il supporto ricevuto.</p></main></html>")
    (out / "relazione.html").write_text("\n".join(html), encoding="utf-8")
    md = ["# Oltre i ruoli: risultati dell'analisi Python", "", *[p+"\n" for p in paragraphs],
          "## Limiti", "", limits, "", "Le tabelle e tutte le figure sono nella relazione HTML locale.",
          "", "## Uso dell'AI", "", "Supporto alla progettazione, alla scrittura e alla verifica tecnica del codice. "
          "Il gruppo deve verificare e comprendere risultati e interpretazioni prima della consegna."]
    (out / "risultati.md").write_text("\n".join(md), encoding="utf-8")

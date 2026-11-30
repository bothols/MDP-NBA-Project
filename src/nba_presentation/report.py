"""Percorso di lettura breve e scaletta distribuita su più slide."""
from __future__ import annotations

from html import escape
from pathlib import Path
import pandas as pd
from .data import ROLES


def write_report(bundle,cfg,index,dest):
    dest=Path(dest)
    by_name={f["name"]:f for f in index}
    players=bundle["players"]
    main=[]
    def slide(title,message,figure="",notes="",section="principale"):
        main.append({"slide":len(main)+1,"section":section,"title":title,"message":message,
                     "figure":f"figures/{figure}.svg" if figure else "", "speaker_notes":notes or message})
    slide("Oltre i ruoli","Quanto il ruolo descrive il profilo statistico di un giocatore NBA?",notes="Il progetto confronta i cinque ruoli classici con gruppi ricavati dalle statistiche della regular season 2025/26. Ogni giocatore è una sola osservazione stagionale.")
    slide("Stesso ruolo e comportamenti diversi","Jokić e Gobert sono entrambi centri nella fonte. Il loro ruolo suggerisce subito una domanda sulle differenze statistiche.",notes="Introduco i due giocatori e chiedo se l'etichetta C sia sufficiente a descriverli. Il confronto numerico arriverà dopo la lettura dei profili.")
    slide("I giocatori e le statistiche","377 giocatori con almeno 20 partite e 500 minuti; conteggi convertiti per 36 minuti.",notes="Il CSV ha 734 righe, che diventano 582 giocatori stagionali. Il filtro conserva 377 persone. La formula è 36 per conteggio diviso minuti totali; non è una previsione di cosa accadrebbe giocando davvero 36 minuti.")
    slide("La definizione di somiglianza","Otto caratteristiche standardizzate definiscono lo spazio in cui raggruppiamo i giocatori.",notes="Le coordinate sono punti, assist, rimbalzi offensivi e difensivi, recuperi, stoppate, palle perse e tentativi da tre, tutti per 36 minuti. La standardizzazione cambia il peso delle differenze. Il ruolo non entra nel modello.")
    slide("La scelta di K","Il protocollo interno seleziona K=2. K=5 rimane un approfondimento distinto.","02_scelta_k",notes="La silhouette è massima a due gruppi: circa 0,292. A cinque è circa 0,178. La rosa 2, 3 e 5 è stata verificata anche fra seed. Non scegliamo K in base all'accordo con i ruoli.")
    slide("La divisione principale","Il contrasto dominante riguarda attività interna e frequenza del tiro da tre.","01_due_gruppi",notes="Il gruppo di 84 giocatori ha più rimbalzi e stoppate, con meno tentativi da tre. L'altro gruppo comprende 293 persone ed è più vario. Sono profili ampi con una zona di passaggio.")
    slide("Cinque profili descrittivi","Cinque gruppi aiutano a descrivere le differenze interne al campione.","03_cinque_profili",notes="Presento le numerosità e introduco i nomi ricavati dai centroidi. I cinque nomi riassumono medie statistiche e non equivalgono ai cinque ruoli. Seguono cinque slide separate, una per profilo.")
    for profile in cfg["profiles"]:
        pid=profile["example_id"]
        slide(profile["name"],profile["message"],f"04_profilo_c{profile['cluster']}",
              notes=f"La linea a 100 rappresenta la media del campione per ciascuna caratteristica. Una barra che arriva a 150 indica una frequenza pari a una volta e mezza la media. I numeri sono le medie per 36 minuti. Questa scala serve soltanto a leggere il grafico; il clustering conserva la standardizzazione originale. {players.loc[pid,'Player']} è un esempio noto, mentre i membri più vicini al centroide sono elencati separatamente. {profile['message']}")
    slide("Ruoli e profili si sovrappongono","Una stessa colonna di ruolo contiene più colori di profilo.","05_ruoli_e_profili",notes="Ogni barra raccoglie tutti i giocatori di un ruolo e somma al 100 per cento. Le diverse porzioni colorate mostrano dove si distribuisce quel ruolo. Il modello non ha usato queste etichette per costruire i gruppi.")
    for role,pid in cfg["role_examples"].items():
        player=players.loc[pid]
        slide(f"{ROLES[role]} con {player.Player}",f"{role} è il ruolo della fonte; {player.profile_name} è il profilo stimato.",f"06_ruolo_{role.lower()}",
              notes="Dedico una slide a un solo giocatore. La foto aiuta a riconoscerlo; ruoli e statistiche provengono dal CSV congelato. Le barre mostrano percentili rispetto agli stessi 377 giocatori e i numeri indicano i tassi per 36 minuti. Un percentile alto significa una frequenza più alta, non un voto complessivo.")
    for comparison in cfg["comparisons"]:
        slide(comparison["title"],comparison["message"],f"07_{comparison['key']}_barre",
              notes=f"Il primo giocatore è sempre arancione e il secondo azzurro. Leggo prima assist e rimbalzi, poi frequenza del tiro da tre. Ogni pannello ha la propria scala; confronto le due barre soltanto dentro lo stesso pannello. {comparison['message']} Il raggruppamento usa tutte le otto caratteristiche, mentre qui ne mostro cinque per rendere leggibile il confronto.")
    slide("Una mappa per orientarsi","Le regioni dei profili si sovrappongono nella proiezione.","08_mappa_profili",notes="La PCA mostra il 61,3 per cento della varianza e serve soltanto a visualizzare. Le etichette evidenziano sei casi noti. Le distanze effettive del clustering sono calcolate nello spazio completo a otto dimensioni.")
    slide("Quanto cambiano le assegnazioni","A e B differiscono soprattutto nel dettaglio a cinque gruppi.","09_sensibilita_ab",notes="Dopo l'allineamento descrittivo delle etichette cambiano 14 giocatori a K=2 e 65 a K=5. Nei cento sottocampioni A ha ARI mediano 0,913 ma percentili 10-90 da 0,633 a 1: la variabilità merita attenzione. I percentili non sono intervalli di confidenza.")
    slide("Che cosa conclude il progetto","Ruoli e profili statistici coincidono solo in parte. Le categorie dipendono anche dalla definizione di somiglianza.",notes="I dati sostengono una distinzione ampia e differenze più specifiche, ma non categorie naturali certe. I risultati riguardano una sola stagione e un campione filtrato; il per-36 non corregge ritmo e tattica. Non abbiamo misurato giudizi percettivi umani.")
    slide("Fonti e uso dell'AI","Statistiche Basketball-Reference; foto NBA.com. Il gruppo verifica formule, interpretazioni e limiti.",notes="Le foto servono a riconoscere i casi e possono riflettere una stagione successiva. Le statistiche e i ruoli restano quelli della copia 2025/26. Codex ha supportato progettazione, codice e verifica tecnica. I risultati numerici e le fonti sono esportati nel progetto.")
    for comparison in cfg["comparisons"]:
        slide(f"Radar di {players.loc[comparison['left'],'Player']} e {players.loc[comparison['right'],'Player']}",
              "La forma confronta percentili sulla stessa popolazione di riferimento.",f"07_{comparison['key']}_radar",section="appendice",
              notes=cfg["radar_note"]+" Le aree del radar non sono una misura di valore o talento. Le scale sono fisse fra i confronti e i valori assoluti restano visibili nella tabella.")
    slide("Un riferimento rimescolato","Il massimo reale supera tutti i cento massimi rimescolati osservati.","10_riferimento",section="appendice",
          notes="Ogni colonna conserva esattamente i suoi valori, mentre le associazioni fra colonne cambiano. Anche le repliche cercano il K con silhouette massima sulla stessa griglia. Il confronto riguarda A e non dimostra l'esistenza di categorie naturali.")
    plan=pd.DataFrame(main)
    plan.to_csv(dest/"tables/slide_plan.csv",index=False,encoding="utf-8-sig")

    css="""*{box-sizing:border-box}body{margin:0;background:#111824;color:#eef3f8;font:19px/1.65 'Segoe UI',Arial,sans-serif}
    main{max-width:1180px;margin:auto;padding:45px 35px}h1{font-size:44px;line-height:1.15;max-width:950px}h2{font-size:30px;line-height:1.2}
    h3{font-size:24px;line-height:1.3}p{max-width:1000px}a{color:#7ed7ee}section{padding:42px 0;border-top:1px solid #344154}
    .eyebrow{font-size:13px;font-weight:650;letter-spacing:.1em;color:#ffad55}.intro{font-size:22px;color:#c9d5e4}
    figure{margin:26px 0}figure img{display:block;width:100%;height:auto}figcaption{font-size:14px;color:#b5c2d3}
    details{margin:22px 0;padding:16px 0;border-top:1px solid #344154}summary{cursor:pointer;font-size:21px;font-weight:650}
    .explain{color:#c9d5e4}.photo-list{display:flex;flex-wrap:wrap;gap:25px}.photo-list article{width:180px}.photo-list img{width:180px;height:135px;object-fit:contain}
    .photo-list p{font-size:15px;line-height:1.4;margin:0}.scroll{overflow-x:auto}table{border-collapse:collapse;font-size:15px;width:100%}td,th{padding:12px;border-bottom:1px solid #344154;text-align:left}
    nav{display:flex;gap:20px;flex-wrap:wrap;margin:30px 0;font-size:16px}button{background:#ffad55;color:#111824;border:0;padding:12px 18px;font:inherit;cursor:pointer}
    .sources{font-size:14px;color:#b5c2d3}li{margin-bottom:8px}@media(max-width:700px){main{padding:25px 18px}h1{font-size:33px}h2{font-size:27px}}
    @media print{body{background:white;color:black}main{padding:0}section{break-before:page}details{display:block}button,nav{display:none}}
    """
    html=["<!doctype html><html lang='it'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
          f"<title>NBA · I profili spiegati con i giocatori</title><style>{css}</style></head><body><main>",
          "<div class='eyebrow'>PROGETTO PMP · NBA 2025/26 · PERCORSO PER LA PRESENTAZIONE</div>",
          "<h1>Jokić e Gobert sono entrambi centri.<br>Le statistiche raccontano profili diversi.</h1>",
          "<p class='intro'>Partiamo da giocatori conosciuti. Ogni immagine racconta una sola idea; i dettagli tecnici e i radar si aprono separatamente.</p>",
          "<nav><a href='#confronti'>Confronti</a><a href='#profili'>Cinque profili</a><a href='#ruoli'>PG SG SF PF C</a><a href='#metodo'>Metodo e limiti</a><a href='#scaletta'>Scaletta delle slide</a></nav>"]

    def figure(name,explanation=""):
        item=by_name[name]
        return (f"<figure><a href='figures/{name}.png'><img loading='lazy' src='figures/{name}.png' alt='{escape(item['title'],quote=True)}'></a>"
                f"<figcaption><a href='figures/{name}.svg'>SVG per le slide</a> · <a href='figures/{name}.png'>PNG 300 dpi</a></figcaption></figure>"
                f"<p><strong>{escape(item['message'])}</strong></p>"+(f"<p class='explain'>{escape(explanation)}</p>" if explanation else ""))

    html.append("<section id='confronti'><h2>Tre confronti concreti</h2><p>Le foto e i colori aiutano a riconoscere i giocatori. I numeri sono i tassi stagionali per 36 minuti, uguali a quelli usati negli output originali.</p>")
    for comparison in cfg["comparisons"]:
        html.append(f"<h3>{escape(comparison['title'])}</h3>")
        html.append(figure(f"07_{comparison['key']}_barre","Arancione: primo giocatore. Azzurro: secondo giocatore. Leggi i due valori all'interno di ciascuna statistica; le scale dei pannelli sono diverse."))
        html.append("<details><summary>Lo stesso confronto in un radar</summary><p>Ogni asse usa un percentile fra 0 e 100 sullo stesso campione di 377 persone. Un valore alto indica maggiore frequenza. I percentili non sono voti e non sono percentuali realizzative.</p>")
        html.append(figure(f"07_{comparison['key']}_radar",cfg["radar_note"])+"</details>")
    html.append("</section><section id='profili'><h2>Un giocatore noto per ciascuno dei cinque profili</h2><p>Questa è la lettura dettagliata a K=5. Il modello principale scelto dal protocollo usa due gruppi, come spiegato più avanti.</p>")
    html.append(figure("03_cinque_profili"))
    for profile in cfg["profiles"]:
        html.append(f"<details><summary>{escape(profile['name'])} · {escape(players.loc[profile['example_id'],'Player'])}</summary>")
        html.append(figure(f"04_profilo_c{profile['cluster']}","La linea a 100 rappresenta la media del campione per ciascuna statistica. Una barra a 150 significa una volta e mezza la frequenza media; una barra a 50 significa metà della media. I numeri in fondo alle barre sono i tassi per 36 minuti. Questo indice facilita la lettura: il clustering mantiene gli z-score originali e non viene ricalcolato."))
        html.append("</details>")
    reps=bundle["representatives"][["Player","Pos","cluster","distance_to_centroid"]].copy()
    html.append("<details><summary>Chi è più vicino al centroide, oltre ai nomi noti?</summary><p>I giocatori noti sono casi illustrativi scelti per la discussione. La selezione statistica conserva i tre membri più vicini a ogni centroide, qui sotto.</p><div class='scroll'>"+
                reps.to_html(index=False,border=0,float_format=lambda x:f"{x:.2f}")+"</div></details></section>")
    html.append("<section id='ruoli'><h2>Anche un esempio per ogni ruolo classico</h2><p>Ruolo nella fonte e profilo statistico sono due etichette diverse. Nelle barre seguenti la linea a 50 è il riferimento centrale dei percentili; i numeri in fondo alle barre sono valori per 36 minuti.</p>")
    for role,pid in cfg["role_examples"].items():
        html.append(f"<details><summary>{role} · {ROLES[role]} · {escape(players.loc[pid,'Player'])}</summary>"+figure(f"06_ruolo_{role.lower()}")+"</details>")
    html.append(figure("05_ruoli_e_profili","Ogni barra rappresenta un ruolo e somma al 100%. I colori indicano in quali profili si distribuiscono i giocatori di quel ruolo. Le quote sono descrittive, con denominatori diversi per ruolo."))
    html.append("</section><section id='metodo'><h2>Il risultato principale e i suoi limiti</h2>")
    html.append(figure("01_due_gruppi","Il gruppo di 84 giocatori registra più rimbalzi e stoppate e meno tentativi da tre. Quello di 293 giocatori è più ampio e vario. La silhouette media è circa 0,292; i gruppi non hanno confini perfetti."))
    html.append(figure("08_mappa_profili","Ogni punto è un giocatore. Il 61,3% della varianza compare nei due assi; le etichette evidenziano soltanto sei casi noti. La PCA non è il modello che assegna i gruppi."))
    html.append(figure("09_sensibilita_ab","Le categorie dipendono dalla scelta delle caratteristiche. A e B usano le stesse persone; le etichette sono allineate solo per descrivere i cambiamenti. Gli ARI originali restano 0,841 a K=2 e 0,623 a K=5."))
    html.append("<details><summary>Perché K=2 e che cosa controllano i dati rimescolati?</summary>"+figure("02_scelta_k")+figure("10_riferimento")+"</details>")
    html.append("<p>Nei cento sottocampioni A ha ARI mediano 0,913, con percentili 10-90 da 0,633 a 1,000. La variabilità resta rilevante. I percentili delle repliche non sono intervalli di confidenza. Il per-36 non corregge ritmo, possessi o tattica; una sola stagione non descrive tutta la carriera.</p></section>")
    html.append("<section id='scaletta'><h2>Una scaletta più ampia, con una sola idea per slide</h2><p>25 slide principali e 4 di appendice. Sono materiali e note pronti per comporre la presentazione: questa pagina non è un file PowerPoint. La durata assegnata potrà guidare quali esempi tenere nel percorso orale.</p><p><a href='tables/slide_plan.csv'>Scarica scaletta e note</a> · <a href='note_orali.html'>Apri le note per la discussione</a></p><div class='scroll'>")
    html.append(plan[["slide","section","title","message"]].to_html(index=False,border=0,escape=True))
    html.append("</div></section><section><h2>Fonti e controlli</h2><p>Statistiche e ruoli: copia Basketball-Reference 2025/26. Le pagine NBA.com sono state usate soltanto per identificare e acquisire foto ufficiali. Le immagini latest possono riflettere una squadra o una stagione successiva; non aggiornano i dati del modello.</p><p><a href='manifest.json'>Tracciabilità</a> · <a href='assets/sources.json'>Fonti delle foto</a> · <a href='tables/profile_evidence.csv'>Evidenze per i nomi dei profili</a> · <a href='tables/comparison_values.csv'>Valori dei confronti</a> · <a href='../output/relazione.html'>Analisi completa originale</a></p>")
    html.append("<div class='photo-list'>")
    import json
    assets=json.loads((dest/"assets/sources.json").read_text(encoding="utf-8"))
    for photo in assets["images"]:
        html.append(f"<article><img loading='lazy' src='assets/{photo['file']}' alt='{escape(photo['player_name'],quote=True)}'><p>{escape(photo['player_name'])}<br><a href='{photo['verification_page']}'>Fonte NBA.com</a></p></article>")
    html.append("</div><p class='sources'>Supporto dell'AI alla progettazione, al codice e alla verifica tecnica. I nomi dei profili sono letture descrittive dei centroidi. Le otto variabili e tutte le assegnazioni originali rimangono quelle dell'analisi verificata.</p></section></main></body></html>")
    (dest/"inizia_da_qui.html").write_text("\n".join(html),encoding="utf-8")
    notes=[f"<!doctype html><html lang='it'><meta charset='utf-8'><title>Note per la discussione NBA</title><style>{css}</style><main><h1>Note per la discussione</h1><p>Una slide per idea. I radar sono in appendice e usano percentili fissi.</p>"]
    for row in main:
        notes.append(f"<section><div class='eyebrow'>SLIDE {row['slide']:02d} · {escape(row['section'])}</div><h2>{escape(row['title'])}</h2><p><strong>{escape(row['message'])}</strong></p><p>{escape(row['speaker_notes'])}</p>")
        if row["figure"]:notes.append(f"<p><a href='{row['figure']}'>Apri il grafico SVG</a></p>")
        notes.append("</section>")
    notes.append("</main></html>")
    (dest/"note_orali.html").write_text("\n".join(notes),encoding="utf-8")
    return plan

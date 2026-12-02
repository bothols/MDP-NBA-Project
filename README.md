# Quanto conta il ruolo in NBA?

**Alberto Bottelli e Tommaso Colombo · Principi e modelli della percezione · NBA 2025/26**

Quanto il ruolo di un giocatore descrive il suo profilo statistico?
Usiamo Python e K-means per confrontare i ruoli classici con gruppi ricavati
da punti, assist, rimbalzi, recuperi, stoppate, palle perse e tentativi da tre.

**[Apri il notebook del progetto](NBA_notebook_progetto_PMP.ipynb)**

```text
NBA_notebook_progetto_PMP.ipynb   analisi, spiegazioni e grafici
data/                           dataset e profili ottenuti
images/                         grafici e tabelle della presentazione
images/approfondimenti/         figure per l’analisi aggiuntiva
```

I grafici principali sono estratti dalle slide 3 e 6–21 di *Quanto conta il ruolo
in NBA?*. Nel notebook seguono lo stesso ordine della presentazione. I grafici
aggiuntivi sono in [Approfondimenti](images/approfondimenti).

## Risultati

Il campione comprende **377 giocatori** con almeno 20 partite e 500 minuti.
K-means usa otto statistiche espresse per 36 minuti e poi standardizzate.
**K=2** ha la silhouette più alta nella griglia da 2 a 10. **K=5** permette un
confronto più dettagliato con le cinque posizioni riportate nella fonte. I centri
sono 42 su 51 nel profilo «Rimbalzi e stoppate».

I confronti mostrano Jokić–Gobert (stesso ruolo), Dončić–LeBron (stesso profilo),
Curry–Thompson (profili diversi e volume di tiro da tre simile) e il caso
Wembanyama, primo per tentativi da tre nel suo profilo.

![Stephen Curry e Klay Thompson, frequenze per 36 minuti](images/confronto_curry_thompson.png)

Con i dati reali, la silhouette supera quella di tutti i 100 rimescolamenti
allo stesso K. Il confronto con il miglior rimescolamento dà **0,292 contro
0,162 a K=2** e **0,178 contro 0,140 a K=5**.

## Dati

| File | Contenuto |
| --- | --- |
| [`giocatori_nba_2025_26.csv`](data/giocatori_nba_2025_26.csv) | Copia dei totali originali, 734 righe prima della preparazione |
| [`profili_giocatori.csv`](data/profili_giocatori.csv) | 377 giocatori, otto tassi per 36 minuti, ruoli e profili a K=5 |
| [`permutazioni_k2_k5.csv`](data/permutazioni_k2_k5.csv) | Silhouette di ciascuna delle 100 repliche, per K=2 e K=5 |
| [`riferimento_permutazioni.csv`](data/riferimento_permutazioni.csv) | Silhouette massima su K=2–10 per ciascuna replica |
| [`stabilita_sottocampioni.csv`](data/stabilita_sottocampioni.csv) | Stabilità a K=2 sui sottocampioni |
| [`confronto_rappresentazioni.csv`](data/confronto_rappresentazioni.csv) | Sensibilità alla scelta delle variabili |

## Come usarlo

Il notebook contiene già i risultati: si può leggere direttamente su GitHub.
Per eseguirlo, usare Python 3.13 e installare le librerie dalla cartella del progetto:

```bash
python -m pip install numpy==2.5.5 pandas==3.1.1 scikit-learn==1.9.1 matplotlib==3.11.2 jupyterlab==4.6.6
```

Aprire poi il notebook con Jupyter:

```bash
python -m jupyterlab NBA_notebook_progetto_PMP.ipynb
```
Il notebook ricostruisce il campione, verifica le assegnazioni pubblicate e
riesegue K-means sulle 100 repliche a K=2 e K=5. I grafici sono già esportati.
Gli approfondimenti sulla stabilità, sulla sensibilità e sui massimi nella griglia
usano i CSV dell’esecuzione completa.

## Fonti e limiti

Statistiche: [Basketball-Reference, regular season 2025/26](https://www.basketball-reference.com/leagues/NBA_2026_totals.html),
copia del 30 novembre 2026. Le statistiche descrivono le frequenze di gioco
in una stagione. Efficacia, contesto tattico e altre componenti della difesa
restano fuori dall’analisi.

Supporto di Codex alla scrittura e alla verifica del codice. Il gruppo mantiene
la responsabilità di comprendere e discutere scelte e risultati.

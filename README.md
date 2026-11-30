# Oltre i ruoli · I profili dei giocatori NBA

**Principi e modelli della percezione · NBA 2025/26 · Python e clustering**

[Repository: bothols/MDP-NBA-Project](https://github.com/bothols/MDP-NBA-Project)

Due centri possono giocare in modo molto diverso. Un playmaker e un'ala possono
invece avere un profilo statistico simile. Questo progetto studia quanto le
somiglianze nelle statistiche coincidano con i cinque ruoli classici del basket.

[**Apri il notebook principale**](NBA_notebook_progetto_PMP.ipynb) ·
[**Esplora i grafici**](images/README.md) ·
[**Leggi i risultati**](output/risultati.md) ·
[**Metodo e controlli**](docs/METODOLOGIA.md)

![Jokić e Gobert: stesso ruolo, profili diversi](images/07_jokic_gobert_barre.png)

## La domanda

**PG, SG, SF, PF e C bastano a descrivere il comportamento statistico dei giocatori?**

Il ruolo viene tenuto fuori dal modello e confrontato con i gruppi soltanto dopo
il clustering. I gruppi descrivono frequenze statistiche, non classifiche di bravura.

## Dati e metodo

| Elemento | Scelta del progetto |
|---|---|
| Fonte | Basketball-Reference, regular season 2025/26 |
| Campione | 377 giocatori con almeno 20 partite e 500 minuti |
| Unità | Una riga per giocatore, totale della stagione |
| Caratteristiche principali | Punti, assist, rimbalzi offensivi e difensivi, recuperi, stoppate, palle perse, tentativi da tre |
| Confrontabilità | Conteggi per 36 minuti, poi standardizzazione |
| Metodo | K-means; K esplorato da 2 a 10 senza usare il ruolo |
| Controlli | Seed, 100 sottocampioni, sensibilità alle caratteristiche e 100 rimescolamenti |

La copia del dataset è congelata e verificata con SHA-256. Formule, selezione del
campione e criteri per scegliere K sono documentati nel notebook e nella metodologia.

## Che cosa emerge

Il protocollo seleziona **due gruppi principali**, con silhouette media **0,292**.
Il contrasto dominante riguarda rimbalzi e stoppate rispetto alla frequenza del
tiro da tre. La lettura a **cinque profili** aggiunge dettagli, con separazione
inferiore (silhouette **0,178**); viene presentata come approfondimento.

| Profilo descrittivo a K=5 | Giocatori | Caso noto |
|---|---:|---|
| Recuperi e punti contenuti | 66 | Alex Caruso |
| Creazione offensiva | 76 | Luka Dončić |
| Rimbalzi e stoppate | 51 | Rudy Gobert |
| Frequenza del tiro da tre | 113 | Klay Thompson |
| Rimbalzo difensivo | 71 | Karl-Anthony Towns |

Gli esempi noti aiutano a leggere i profili. I tre giocatori più vicini a ciascun
centroide restano una selezione statistica distinta, consultabile nelle tabelle.

![Composizione dei cinque ruoli nei profili statistici](images/05_ruoli_e_profili.png)

Il notebook include anche un esempio per ogni ruolo della fonte: **Curry (PG),
Caruso (SG), LeBron (SF), Giannis (PF) e Jokić (C)**. I confronti dedicati sono
**Jokić–Gobert**, **Dončić–LeBron** e **Curry–Brunson**.

Il messaggio è circoscritto: ruolo e profilo statistico non coincidono perfettamente.
Le categorie dipendono da caratteristiche, scala e campione; una sola stagione e
i tassi per 36 minuti non descrivono tutta la carriera o il contesto tattico.

## Come è organizzato

```text
NBA_notebook_progetto_PMP.ipynb   percorso principale: domanda, codice e grafici
data/                           dataset originale e tabelle preparate
images/                         23 anteprime e galleria leggibile su GitHub
src/                            funzioni Python per analisi e visualizzazioni
output/                         modelli, risultati, controlli e grafici tecnici
presentazione/                  figure originali in PNG/SVG e note per le slide
docs/                           metodo, relazione guidata e istruzioni
tools/                          comandi per rigenerare e verificare
tests/                          test sui dati e sui calcoli
config.json                     parametri dell'analisi
presentation_config.json        nomi dei profili e casi illustrativi
requirements.txt                dipendenze
```

Per iniziare basta il notebook: contiene già risultati e immagini.
Le pagine HTML sono consultabili dopo aver scaricato il progetto; su GitHub
il percorso di lettura è il notebook insieme alla galleria in Markdown.

## Eseguire il progetto

Ambiente verificato: **Python 3.13 a 64 bit**. Da terminale, nella cartella del repository:

```bash
git clone https://github.com/bothols/MDP-NBA-Project.git
cd MDP-NBA-Project
python -m venv .venv
```

Attivare l'ambiente (`.venv\Scripts\activate` su Windows oppure
`source .venv/bin/activate` su macOS/Linux), quindi:

```bash
python -m pip install -r requirements.txt
python tools/verifica_repository.py
python -m jupyterlab NBA_notebook_progetto_PMP.ipynb
```

Scegliere in Jupyter il kernel dell'ambiente appena creato. Il notebook, per
impostazione iniziale, verifica e legge i risultati inclusi. Per ricalcolare
tutta l'analisi e rigenerare le figure, vedere [riproducibilità](docs/RIPRODUCIBILITA.md).

## Fonti e supporto dell'AI

Statistiche e ruoli: [Basketball-Reference](https://www.basketball-reference.com/leagues/NBA_2026_totals.html),
copia del 30 novembre 2026. Foto illustrative: NBA.com; gli URL e gli hash sono nel
[manifest delle immagini](presentazione/assets/sources.json). Le foto latest possono
mostrare maglie successive alla stagione dei dati. Dati e foto mantengono le proprie
attribuzioni e condizioni d'uso; non viene dichiarata una licenza su contenuti di terzi.

Codex ha supportato progettazione, codice e verifica tecnica. Il gruppo deve
comprendere, verificare e discutere le scelte e i limiti dell'analisi.

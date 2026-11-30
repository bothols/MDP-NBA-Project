# Oltre i ruoli: i profili dei giocatori NBA

**Progetto di Principi e modelli della percezione · NBA 2025/26**

Quanto il ruolo di un giocatore descrive il suo profilo statistico?
Usiamo Python e K-means per confrontare i ruoli classici con gruppi ricavati
da punti, assist, rimbalzi, recuperi, stoppate, palle perse e tentativi da tre.

**[Apri il notebook del progetto](NBA_notebook_progetto_PMP.ipynb)**

```text
NBA_notebook_progetto_PMP.ipynb   analisi, spiegazioni e grafici
data/                           dataset e profili ottenuti
images/                         grafici con i giocatori
```

## Cosa si vede

Il campione comprende **377 giocatori**. Il risultato principale distingue
**due gruppi ampi**; una lettura a **cinque profili** mostra più dettagli.
I profili non coincidono perfettamente con i cinque ruoli del basket.

Il notebook mostra prima i grafici generali: composizione per ruolo, distribuzioni
delle otto statistiche e confronto complessivo dei cinque profili.

![Jokić e Gobert: stesso ruolo, profili diversi](images/confronto_jokic_gobert.png)

Nel notebook trovi un esempio per ogni profilo e per ogni ruolo: Curry,
Caruso, LeBron, Giannis e Jokić. I confronti dedicati sono Jokić–Gobert,
Dončić–LeBron e Curry–Brunson.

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
L'analisi è scritta direttamente nel notebook; le immagini sono già esportate.
Le verifiche di stabilità, sensibilità alle variabili e confronto con dati permutati
sono lette dai CSV dell’esecuzione completa; il notebook non ripete le relative repliche.

## Fonti e limiti

Statistiche: [Basketball-Reference, regular season 2025/26](https://www.basketball-reference.com/leagues/NBA_2026_totals.html),
copia del 30 novembre 2026. I gruppi descrivono frequenze,
non classifiche di bravura; una sola stagione non rappresenta tutta la carriera.

Supporto di Codex alla scrittura e alla verifica del codice. Il gruppo mantiene
la responsabilità di comprendere e discutere scelte e risultati.

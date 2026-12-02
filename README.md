# Quanto conta il ruolo in NBA?

**Alberto Bottelli e Tommaso Colombo · Principi e modelli della percezione**

Il progetto confronta i ruoli NBA con gruppi ottenuti tramite K-means su otto
statistiche per 36 minuti di **377 giocatori** della stagione 2025/26. La soluzione
con due gruppi ha la silhouette più alta. Con cinque profili emergono somiglianze
tra giocatori di ruoli diversi.

**[Apri il notebook](NBA_notebook_progetto_PMP.ipynb)** · [Dati](data/) · [Grafici](images/)

## Esecuzione

Usa Python 3.13 ed esegui questi comandi dalla cartella del repository.

```bash
python -m pip install numpy==2.5.5 pandas==3.1.1 scikit-learn==1.9.1 matplotlib==3.11.2 jupyterlab==4.6.6
python -m jupyterlab NBA_notebook_progetto_PMP.ipynb
```

Esegui tutte le celle per ricalcolare i risultati e rigenerare i PNG in `images/`.

Dati della regular season, copia del 30 novembre 2026. [Basketball-Reference](https://www.basketball-reference.com/leagues/NBA_2026_totals.html)

Codex ha supportato la scrittura e la verifica del codice.

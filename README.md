# Quanto conta il ruolo in NBA?

**Alberto Bottelli e Tommaso Colombo · Principi e modelli della percezione**

Il progetto confronta i ruoli NBA con gruppi ottenuti tramite K-means su otto
statistiche per 36 minuti di **377 giocatori** della stagione 2025/26.

- **K = 2** raggiunge la silhouette più alta da K = 2 a K = 10. Nel confronto
  con 100 campioni simulati con le correlazioni osservate, la silhouette reale
  è circa **0,292** e il massimo simulato è circa **0,232**.
- **K = 5** è una scelta descrittiva per confrontare i profili con i cinque
  ruoli. La silhouette reale (circa **0,178**) è vicina al massimo simulato
  (circa **0,174**). L’Adjusted Rand Index tra ruoli e profili è **0,213**.
  Con Ward, a parità di K, cambiano gruppo circa quattro giocatori su dieci.

I massimi simulati riportati usano il **seme 0** e variano con il seme.

**[Apri il notebook](NBA_notebook_progetto_PMP.ipynb)** · [Dati](data/) · [Grafici](images/) · [Confronto con le simulazioni](images/riferimento_simulazioni.png)

## Esecuzione

Usa Python 3.13 ed esegui questi comandi dalla cartella del repository.

```bash
python -m pip install numpy==2.5.5 pandas==3.1.1 scikit-learn==1.9.1 matplotlib==3.11.2 jupyterlab==4.6.6
python -m jupyterlab NBA_notebook_progetto_PMP.ipynb
```

Esegui tutte le celle per ricalcolare i risultati e rigenerare i PNG in `images/`.

Dati della regular season, copia del 30 novembre 2026. [Basketball-Reference](https://www.basketball-reference.com/leagues/NBA_2026_totals.html)

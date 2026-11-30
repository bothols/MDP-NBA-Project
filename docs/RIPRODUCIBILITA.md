# Riprodurre l'analisi

Eseguire i comandi dalla cartella che contiene il notebook principale,
dopo aver installato le dipendenze in un ambiente Python 3.13.

## Leggere e verificare i risultati inclusi

```bash
python tools/verifica_repository.py
python -m pytest -q tests
python tools/esegui_notebook.py
```

L'ultimo comando esegue tutte le celle in un kernel pulito e salva anche
`docs/Notebook_NBA.html`. Il notebook legge i risultati verificati senza
ristimare i modelli, salvo attivazione esplicita dell'opzione di ricalcolo.

## Rigenerare

```bash
python tools/run_analysis.py --force
python tools/run_presentation.py
python tools/esporta_immagini.py
python tools/esegui_notebook.py
python tools/verifica_repository.py
python -m pytest -q tests
```

L'ordine conta: l'analisi aggiorna il proprio manifest; la presentazione deve
leggerne la nuova versione prima di ricreare anteprime e notebook.
La prima riga ricalcola anche i controlli e può richiedere diversi minuti.
Senza `--force`, la pipeline riusa i risultati numerici soltanto quando
configurazione, codice, dataset e versioni sono compatibili e gli hash tornano.

`images/` contiene anteprime da 1600×900 pixel per GitHub; gli originali
della presentazione restano in `presentazione/figures/`, a 300 dpi e in SVG.
La galleria locale è `presentazione/inizia_da_qui.html`; le note orali e la
scaletta di 25 slide più 4 appendici sono nella stessa cartella.
Il PowerPoint definitivo è un artefatto successivo e non è incluso.

Le versioni dirette sono fissate in [requirements.txt](../requirements.txt).
[requirements-lock-windows.txt](requirements-lock-windows.txt) registra
l'ambiente Windows originale come riferimento; non è il comando di
installazione per altri sistemi. Le verifiche sono state eseguite su Windows.
La rigenerazione su altri sistemi non è stata provata.

`.gitattributes` disattiva la conversione automatica dei fine riga per conservare
i byte controllati dagli hash anche quando si usa Git su Windows.

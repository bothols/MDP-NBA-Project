# Repository e aggiornamenti

Il repository del progetto è [bothols/MDP-NBA-Project](https://github.com/bothols/MDP-NBA-Project).
Questa cartella contiene la sua struttura: notebook principale, dati, anteprime,
codice e risultati verificati. La cartella locale di lavoro completa Progetto-PMP
contiene anche l'ambiente Python e rimane separata.

## Scaricare e leggere

Usare Code → Download ZIP oppure:

```bash
git clone https://github.com/bothols/MDP-NBA-Project.git
cd MDP-NBA-Project
```

Partire dal [README](../README.md) e dal
[notebook principale](../NBA_notebook_progetto_PMP.ipynb), già eseguito.
Le istruzioni per rigenerare sono in [RIPRODUCIBILITA.md](RIPRODUCIBILITA.md).

## Aggiornare dal proprio computer

Dalla copia locale collegata al repository:

```bash
git pull --ff-only origin main
python tools/verifica_repository.py
python -m pytest -q tests
git status
```

Dopo aver revisionato le modifiche, aggiungere i file desiderati con `git add`,
creare un commit descrittivo e pubblicarlo con `git push origin main`.
Usare il proprio account e la propria identità Git. Se si modifica la parte
numerica, seguire l'ordine di rigenerazione documentato prima di pubblicare.
La cartella GitHub locale non si sincronizza automaticamente con l'altra
versione di lavoro in Progetto-PMP.

Il caricamento dal browser è un'alternativa: Add file → Upload files. GitHub
consente fino a 100 file per caricamento e 25 MiB per file da browser; per
questa consegna servirebbero caricamenti separati. Non caricare uno ZIP come
unico file del repository e non includere `.venv` o cache locali.

Istruzioni ufficiali: [aggiungere file](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository).

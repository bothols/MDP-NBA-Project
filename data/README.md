# Dati

`raw/players_2025_26_totals.csv` è la copia congelata della tabella dei totali
NBA 2025/26 di Basketball-Reference. `raw/source_manifest.json` registra fonte,
data di acquisizione e SHA-256. Il CSV non è stato modificato per questa consegna.

`processed/` contiene giocatori stagionali, eleggibili, esclusi, stint rimossi
e matrici delle caratteristiche A e B. Una persona è una sola osservazione.
Gli aggregati dei giocatori trasferiti prevalgono sugli stint di squadra;
non si sommano righe senza controllarne la natura.

I 734 record iniziali diventano 582 giocatori stagionali e 377 eleggibili
con almeno 20 partite e 500 minuti. Gli otto conteggi di A vengono espressi
per 36 minuti prima della standardizzazione. Pos resta esclusa dal clustering.

Fonte: [Basketball-Reference, totali 2025/26](https://www.basketball-reference.com/leagues/NBA_2026_totals.html).

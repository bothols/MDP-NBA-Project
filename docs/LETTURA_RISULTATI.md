# Come leggere i risultati consegnati

Queste note commentano la copia congelata del 30 novembre 2026 con la configurazione predefinita.
Se si cambiano dati o configurazione, usare la relazione e i CSV rigenerati per verificare ogni numero.
Le descrizioni tattiche sotto sono interpretazioni dei centroidi, non etichette usate per stimare il modello.

## La risposta alla domanda

Le statistiche distinguono soprattutto un profilo con più rimbalzi e stoppate e meno tentativi da tre,
rispetto a un insieme più ampio ed eterogeneo. I cinque ruoli non si ricostruiscono come cinque gruppi
nettamente separati. Questo non rende inutili i ruoli: mostra che la similarità statistica definita
dalle caratteristiche e dalla scala non coincide completamente con la classificazione della fonte.

## Il risultato principale è K=2

La scelta interna seleziona due gruppi: silhouette **0,292**, ARI con Pos **0,145**.
Il controllo a K=5 resta disponibile: silhouette **0,178**, ARI con Pos **0,213**.
Il fatto che K=5 abbia maggiore ARI non viene usato per sostituire la scelta principale.

- **Cluster 0, 293 giocatori:** più tentativi da tre (6,27 per 36 minuti), meno rimbalzi offensivi
  (1,22), difensivi (4,14) e stoppate (0,52) rispetto all'altro gruppo. Contiene tutti i 69 PG,
  100 SG, 62 SF, 53 PF e 9 C. È un gruppo ampio: non è una categoria tattica uniforme.
- **Cluster 1, 84 giocatori:** più rimbalzi offensivi (3,58), difensivi (7,09) e stoppate (1,51),
  meno tentativi da tre (2,60). Comprende 58 C, 20 PF, 5 SF e 1 SG. È interpretabile come profilo
  di attività interna e a rimbalzo, senza misurare tutta la difesa o la posizione effettiva sul campo.

Il cluster 1 raccoglie circa l'86,6% dei C. PF si distribuisce fra i due gruppi più di PG e SG.
Queste concentrazioni dipendono dalla granularità della partizione: a K=5 il cluster più frequente
contiene solo il 40,3% degli SF e il 46,6% dei PF. Non confrontare l'eterogeneità fra K diversi
come se la scala della misura fosse invariata.

## La lettura descrittiva a K=5

I nomi seguenti sono proposte motivate dalle caratteristiche standardizzate, da accompagnare ai numeri:

| Cluster A | N | Lettura descrittiva | Evidenza nei centroidi |
|---|---:|---|---|
| 0 | 66 | Recuperi frequenti e produzione offensiva contenuta | STL36 +1,31z, PTS36 -0,78z, TOV36 -0,50z |
| 1 | 76 | Creazione e carico offensivo elevati | AST36 +1,47z, TOV36 +1,39z, PTS36 +0,87z |
| 2 | 51 | Rimbalzi e stoppate, poco tiro da tre | ORB36 +1,94z, BLK36 +1,67z, DRB36 +1,38z, 3PA36 -1,56z |
| 3 | 113 | Frequenza del tiro da tre e minore attività interna | 3PA36 +0,63z, DRB36 -0,70z, ORB36 -0,61z |
| 4 | 71 | Rimbalzo difensivo e produzione di punti moderata | DRB36 +0,69z, PTS36 +0,27z, STL36 -0,54z |

Non chiamare il cluster 0 “migliori difensori”: i recuperi sono soltanto uno degli eventi registrati.
Non chiamare il cluster 3 “tiratori precisi”: 3PA36 misura frequenza, non percentuale realizzativa.
TOV36 alto nel cluster 1 descrive anche il carico di gestione della palla e non implica scarso valore.

## Quanto è robusta la lettura?

- Fra 100 sottocampioni, A ha ARI mediano **0,913**, ma percentili 10-90 **0,633-1,000**:
  la variabilità non è trascurabile. B ha mediana **0,942** e percentili **0,884-1,000**.
- Le soglie 300 e 750 minuti danno ARI con il riferimento A **0,898** e **0,874** sugli ID comuni.
- RobustScaler produce ARI **0,835** con A standardizzata.
- Senza standardizzazione l'ARI è **-0,034**: il peso delle scale cambia profondamente i gruppi.
  La silhouette maggiore nel diverso spazio non costituisce una vittoria del modello non standardizzato.
- I 100 massimi rimescolati hanno mediana **0,136** contro **0,292** reale; nessuna delle 100 repliche
  raggiunge il massimo reale. Questo sostiene un contributo delle associazioni fra caratteristiche
  alla separazione, senza dimostrare categorie naturali.

## Che cosa cambia fra A e B?

A K=2, ARI **0,841**, con **14/377** cambiamenti dopo allineamento descrittivo delle etichette.
A K=5, ARI **0,623**, con **65/377** cambiamenti. La struttura grossolana resiste meglio dei dettagli.
Gli approfondimenti a K=5 sono in `output/tables/ablation_comparison.csv`: entrambe le modifiche
alla rappresentazione incidono. Non è possibile attribuire tutta la differenza a una sola coordinata.

## La mappa è una proiezione

Le prime due componenti di A spiegano circa **61,3%** della varianza standardizzata.
La parte restante non è visibile nella mappa, ma contribuisce al clustering e alla scelta dei rappresentanti.
Evitare di giudicare la separazione soltanto dalla PCA.

## Per la discussione orale

Una formulazione sostenibile è: “Con queste caratteristiche, il raggruppamento statistico distingue
soprattutto un profilo di rimbalzi e stoppate da un insieme più ampio con maggiore frequenza del tiro
da tre. Le categorie statistiche si sovrappongono solo in parte ai cinque ruoli; i dettagli cambiano
con rappresentazione e scala. Il progetto mostra come la definizione di similarità costruisca le categorie”.

Le evidenze sono descrittive, limitate a una stagione e al campione selezionato. Non sono una classifica
dei giocatori e non misurano direttamente i giudizi percettivi di partecipanti umani.

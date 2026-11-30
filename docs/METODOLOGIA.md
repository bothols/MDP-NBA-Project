# Scelte metodologiche e orientamento nel codice

## Domanda e spazio delle caratteristiche

Ogni punto è un giocatore durante la regular season. La distanza euclidea riguarda tassi statistici,
non la posizione sul campo. Per definire un tasso si usa `36 * conteggio / minuti_stagionali`.
La standardizzazione successiva sottrae la media e divide per la deviazione standard con divisore n.
Si tratta di due trasformazioni diverse: esposizione e scala.

Le otto coordinate di A non danno peso uguale a tutti i concetti: il rimbalzo ha due coordinate,
l'attività offensiva ne ha più di una. B serve a controllare quanto la rappresentazione orienti
il raggruppamento, senza dichiarare una rappresentazione più vera dell'altra.

## Scelta di K e confronto esterno

Il piano lascia il compromesso finale a un giudizio documentato. Per rendere la pipeline autonoma
è stata introdotta la regola di parsimonia riportata nel README e in `config.json`.
La regola viene applicata prima di calcolare ARI e tabelle con Pos; le funzioni di scelta ricevono
soltanto matrici numeriche e metriche interne. K=5 rimane un'analisi dedicata anche quando K* è diverso.
Le descrizioni dei cluster sono basate sulle caratteristiche dei centroidi, con z-score espliciti:
non vengono assegnati automaticamente nomi tattici difficili da giustificare.

## Che cosa controllano le verifiche

- I seed verificano la ripetibilità dell'ottimizzazione.
- I sottocampioni verificano la sensibilità al campione e alla ristima dello scaler.
- Le soglie di partecipazione cambiano le persone ammesse; gli ARI usano soltanto gli ID comuni.
- Le scale alternative cambiano la geometria, mantenendo lo stesso campione e K.
- Il riferimento rimescolato conserva ogni colonna e distrugge le associazioni fra colonne.
  Il massimo è calcolato sulla stessa griglia anche per le repliche, per includere la ricerca di K.
- Il confronto con Pos descrive l'accordo con una classificazione esterna dichiarata.

Nessuna singola verifica dimostra l'esistenza di categorie naturali. Non è previsto un test d'ipotesi
sulle differenze delle stesse variabili usate per costruire i cluster: tali differenze sono descrittive.

## Allineamento delle etichette

Due modelli possono assegnare numeri diversi agli stessi gruppi. L'ARI gestisce già questa proprietà.
Per elencare giocatori che cambiano gruppo, si trova una corrispondenza fra numeri con l'algoritmo
ungherese che massimizza la sovrapposizione. Le etichette originali rimangono nei CSV;
quelle allineate sono colonne aggiuntive. La quota dei cambiamenti dipende da questo allineamento
e non equivale a un errore di classificazione.

## Figure, esempi e confini

Le heatmap dei centroidi condividono una scala divergente centrata su zero. Le PCA dei cluster
e dei ruoli di una stessa rappresentazione usano le stesse coordinate. Le PCA A e B hanno assi diversi.
I rappresentanti sono i tre membri più vicini al proprio centroide nello spazio completo.
La distanza dal secondo centroide e il margine mostrano assegnazioni meno nette; non sono probabilità.

## Fonti metodologiche primarie

- [KMeans](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html)
- [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html)
- [RobustScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.RobustScaler.html)
- [Silhouette](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.silhouette_score.html)
- [Adjusted Rand Index](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html)
- [PCA](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html)
- [Generator.permutation](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html)
- [Allineamento ungherese](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html)

Il piano originale è incluso come `docs/piano_originale.pdf`, mantenuto senza modifiche.

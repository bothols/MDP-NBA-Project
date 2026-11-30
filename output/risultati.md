# Oltre i ruoli: risultati dell'analisi Python

Il campione comprende 377 giocatori su 582 giocatori stagionali. Nella rappresentazione A, K*=2, silhouette media 0.292 e ARI rispetto ai ruoli 0.145. La partizione descrive somiglianze statistiche nelle caratteristiche scelte; non identifica categorie naturali né misura direttamente la percezione umana.

K è scelto senza Pos. Tra migliore silhouette, miglior vicino e K=5: K minimo entro 0.02 dal massimo, ARI mediano fra seed >=0.90 e tutti i gruppi >=10. In assenza: massimo silhouette, con limiti espliciti. Pos non viene consultata. Rosa esaminata: [2, 3, 5]. Candidati ammissibili: [2]. Fallback: False.

Riferimento rimescolato: T reale=0.292; mediana dei massimi rimescolati=0.136; percentili 10-90=[0.128, 0.145]. Il massimo reale supera tutti i massimi rimescolati osservati. Quota empirica >= reale: 0/100. Le associazioni continue possono produrre questo risultato anche senza gruppi discreti.

Confronto A/B a K*=2: ARI=0.841. Dopo allineamento ungherese descrittivo cambiano gruppo 14/377 giocatori (3.7%). I modelli e l'ARI conservano le etichette originali.

Stabilità su sottocampioni dell'80%: A: mediana ARI 0.913, percentili 10-90 [0.633, 1.000], 100 repliche; B: mediana ARI 0.942, percentili 10-90 [0.884, 1.000], 100 repliche. Gli stessi ID sono campionati in A/B e lo scaler è ristimato in ogni sottocampione. Questi percentili non sono intervalli di confidenza.

La silhouette media 0.292, le 11 silhouette negative e i margini dai centroidi vanno letti insieme: K-means assegna comunque tutti i giocatori a un gruppo. Il confronto a K=5 offre una lettura più dettagliata, distinta dal modello principale.

## Limiti

Una sola stagione e una selezione per minuti/partite. Il per-36 non controlla ritmo, possessi, utilizzo, compagni o tattica. STL e BLK non esauriscono la difesa. Pos è un'etichetta della fonte. K-means favorisce gruppi compatti ed è sensibile a scala ed estremi. Le silhouette di geometrie diverse non sono direttamente in competizione. B non ha un proprio controllo rimescolato: il risultato di A non si estende automaticamente a B. Nessuna conclusione causale o predittiva.

Le tabelle e tutte le figure sono nella relazione HTML locale.

## Uso dell'AI

Supporto alla progettazione, alla scrittura e alla verifica tecnica del codice. Il gruppo deve verificare e comprendere risultati e interpretazioni prima della consegna.
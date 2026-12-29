# Correzione mappa, Claude v0.2.0 e glow treno — 29 dicembre 2026

Posizione acquisita in sola lettura dal gioco aperto: X 1309.171997, Y -566.434448, Z 15.272334. Provenienza della lettura: `build/live-player-position-20261229.json`.

- Ripristinati `ind_land139` e `ind_land098`, con collisioni e texture necessarie, dalla copia GTA III normale dell'utente. Sono i tasselli del tunnel/terreno attorno alla posizione effettivamente letta. Le istanze mantengono le coordinate originali.
- Vicino al Callahan, il precedente ripristino retail di `ind_land104` è stato annullato: modello e collisione tornano identici alla release beta v0.2.0, per mantenere la copertura compatibile con il terreno beta circostante. Il terminale del ponte resta quello originale GTA III.
- Claude Beta è ripristinato integralmente dalla release v0.2.0: modelli, texture e UV di player e playerp sono identici byte per byte agli archivi della release. Non restano modifiche alla testa.
- Il treno beta mantiene i vetri bianchi dalle 19:00 alle 07:00. Ogni finestrino usa ora anche una corona bianca con la texture standard degli aloni del gioco, controllo della visuale e riflesso. Quattro sorgenti bianche per vagone usano il sistema point-light dei lampioni per illuminare l'ambiente vicino. Il limite di corone passa da 56 a 256 per ospitare finestre e luci cittadine insieme.

Verifiche: codice di produzione del treno testato sui suoi 48 triangoli reali; individuate tutte le 24 finestre e le quattro sorgenti per vagone; controllati giorno, notte, metropolitana, opzione spenta e ripristino degli stati. Modelli corretti caricati, clonati e distrutti dal lettore librw nativo senza avviare il gioco. Confronti binari su Claude, tasselli e collisioni superati.

Build in cartella separata `artifacts/re3beta-win64-mappa-glow`, così il gioco attualmente aperto conserva i suoi file. Per applicare le modifiche chiudere il gioco e avviare il nuovo re3.exe. Le preferenze esistenti sono copiate nella nuova cartella. Prove in gioco lasciate all'utente.

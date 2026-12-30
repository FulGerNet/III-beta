# Beta III v0.3.0 — Beta Map & SP:RP Expansion

Beta III 0.3.0 amplia la città beta, integra nuovi contenuti SP:RP e Race’n’Chase / Open Beta e completa una serie di correzioni a missioni, personaggi, materiali, interfaccia e installazione. Questo changelog riassume le modifiche rispetto alla release 0.2.0, comprese le rifiniture finali.

## Mappa beta e ambientazioni

- Integrati campus e distretto universitario, casinò, stadio, pubblicità delle stazioni di servizio e varianti selezionate di edifici di Portland, Little Italy e Red Light dal materiale SP:RP fornito.
- Aggiunti sette gruppi selezionati da Race’n’Chase / Open Beta: **Bedford Avenue E3**, **strade di Bedford Point**, **quartier generale della polizia di Torrington**, **Shoreside Vale e aeroporto**, **lungomare ed edifici di Staunton**, **grafica della metropolitana** e **ferrovia sopraelevata E3**. L’integrazione comprende 31 modelli, 21 dizionari texture uniti, cinque file di posizionamento e 23 record di collisione.
- Aggiunte texture degli alberi delle prime versioni e ombreggiatura degli alberi del campus. Le geometrie e i posizionamenti compatibili già selezionati vengono mantenuti.
- Corretti flag mancanti nelle definizioni GTA3D, materiali condivisi e dizionari texture incompleti che causavano superfici errate o problemi di rendering.
- Sistemata la visibilità delle superfici intorno al tunnel di Darkel e conservati i ripristini del terreno e del terminal di Portland.
- Rimossa la vecchia porta accanto al tempio di Chinatown, comprese le collisioni, quando la mappa beta è attiva.
- Conservata la rimozione dei tre skybridge di Newport e risolto il conflitto tra la torre E3 e il vecchio pacchetto della scultura.
- Ripristinata l’area **Face of Liberty**: edificio, scultura principale e materiali corretti. Aggiunta la statua più piccola con texture separate e collisioni per entrambe. Corretto anche il problema che rendeva invisibile parte del complesso dopo la fusione.

## Missioni, Darkel e compatibilità dei salvataggi

- Integrata la campagna SP:RP con gli script Beta III, comprese le modifiche selezionate all’introduzione, alla progressione iniziale, al telefono di Marty Chonks, al paramedico e alle quote di attivazione del campus.
- Le **sei missioni Darkel di Maru89 già presenti restano conservate**. Si aggiungono due incarichi supplementari: **Cold Reception** e **Twenty Suits**, con scene, animazioni, camera, dialoghi e audio del materiale fornito.
- I due nuovi incarichi si sbloccano dopo **The Getaway**, insieme alla progressione Darkel esistente. Gestiti avvio, fallimento, ripetizione, pulizia degli elementi di missione e salvataggio dei progressi.
- Le nuove partite usano la campagna combinata; i vecchi salvataggi continuano a usare lo script legacy corrispondente. **È necessaria una nuova partita per tutte le modifiche della campagna SP:RP.**
- Magnum, minigun e bastone del materiale SP:RP sono integrati come oggetti di scena: non vengono introdotti nuovi slot o nuove meccaniche di armi nell’inventario.

## Claude, personaggi e introduzione

- Aggiornata la testa di Claude beta dal file finale fornito dal maintainer, usando la texture effettivamente assegnata e modificata dentro Blender. Conservati corpo, scheletro e compatibilità con le animazioni.
- Integrate le varianti selezionate dei personaggi SP:RP, mantenendo la separazione tra Claude, personaggi della storia e pedoni beta e preservando il rig facciale di Luigi.
- Nell’introduzione della rapina, Claude beta impugna il fucile e il rapinatore beta la pistola. Le armi sono associate ai modelli dedicati alla scena e non restano attaccate al personaggio durante il gameplay.
- Corretta l’identità dei modelli caricati nelle cutscene per mantenere l’associazione con gli script e le animazioni originali.
- Colorati i relitti della prima missione sul ponte: **furgone della polizia blu e bianco** e **auto verde acqua**, mantenendo scritte, vetri, ruote, geometria e collisioni. La modifica riguarda il modello statico della scena, senza cambiare i colori delle normali auto guidabili.

## Veicoli, armi e dettagli

- Integrate ruote sportive classiche e texture compatibili nel pacchetto veicoli, preservando la selezione beta già presente e i veicoli legati alle missioni.
- Corretta la griglia anteriore dello **scuolabus giallo beta**, che campionava anche la porzione di texture del faro.
- Aggiunta la **mazza da baseball beta con modello e texture GTA3D Back to the Streets**.
- Aggiunta la texture beta dell’Uzi da Open Beta. Mazza e texture delle armi appartengono all’opzione indipendente **Beta weapon textures**; le texture delle ruote continuano a seguire il pacchetto veicoli.
- Aggiunto **Train night lights** agli Extra addons, disattivato per impostazione predefinita: finestre illuminate, aloni e luci ambientali per il treno beta nelle ore notturne.
- Rimosso il veicolo concept Bug/Beetle dalla selezione corrente. I vecchi riferimenti nei salvataggi usano un ripiego compatibile senza richiedere un modello non più disponibile.
- Conservati i quattro musicisti e la separazione dei rispettivi modelli, strumenti, animazioni e audio.

## Interfaccia, caricamenti e grafica

- Completato il set di **25 schermate di caricamento blu SP:RP** e delle transizioni tra isole; lo slot sorgente 24, assente, usa l’immagine 25.
- Aggiornate le schermate iniziali con la grafica E3 in scala di grigi senza testo.
- Corretti i comandi e le etichette della mappa nei menu PS2 e riorganizzata la presentazione dei crediti.
- **MULTIPLAYER** resta in maiuscolo in tutte le lingue.
- Con **E3 HUD and mission markers**, Wasted/Busted usano il rosso beta e i marcatori cilindrici standard delle missioni diventano rossi. I colori personalizzati sono preservati.
- Corretta la scala degli sprite rispetto a rapporto d’aspetto, campo visivo e zoom.
- Le nuove impostazioni partono dallo stile Classic/PS2 con motion blur disattivato; Classic non impone più un blur forte. Le preferenze personali esplicite restano prioritarie.
- Mantenute le opzioni indipendenti di Beta experience ed Extra addons, con salvataggio delle preferenze e compatibilità degli identificatori esistenti.

## Motore e installer

- Integrati gli aggiornamenti Hezkore/re3 fino a `5f84f8d3`, con correzioni a porte e camera rispetto al frame rate, assestamento durante il caricamento, scorrimento delle statistiche e proporzioni dell’interfaccia, preservando le personalizzazioni Beta III.
- L’installer riconosce anche cartelle complete e non modificate di **re3**, senza richiedere GTA3.exe. Un eseguibile re3 da solo non contiene i dati necessari.
- Migliorata la selezione della cartella sorgente, inclusi eseguibili, sottocartelle e cartelle superiori non ambigue.
- Conservate le preferenze quando si cambia la sorgente; disponibili modalità Repair, PrepareOnly e NonInteractive.
- Le differenze compatibili nei file sorgente vengono accettate solo se tutti i risultati ricostruiti conservano dimensioni e hash esatti. I dati originali selezionati non vengono modificati.
- Il pacchetto Windows x64 include il bootstrapper PowerShell/.NET e non richiede Python, CLEO o un ASI loader.

## Installazione

1. Estrarre **tutto lo ZIP** in una cartella scrivibile, separata dai dati originali del gioco.
2. Avviare **Launch Beta III.cmd**.
3. Selezionare una cartella completa supportata di GTA III classico PC o re3, contenente `models`, `data` e `anim`.
4. Attendere la verifica e la ricostruzione delle risorse.
5. Iniziare una nuova partita per la campagna combinata; i vecchi salvataggi mantengono il proprio profilo legacy.

Le modifiche ai pacchetti di asset richiedono il riavvio del gioco. Le luci notturne del treno sono un Extra addon opzionale.

## Verifiche e ringraziamenti

Build **Windows x64 / Direct3D 9 / OpenAL**, ricostruzione verificata delle risorse, controlli nativi su modelli, materiali, opzioni e collisioni e test dell’installer. I controlli automatici non sostituiscono la verifica visiva e di gameplay; otto confronti con vecchie sorgenti di lavoro non sono ripetibili nell’ambiente finale perché quelle cartelle non sono più presenti.

Ringraziamenti a **SP:RP Team, tecvalkyrie, AlexMoreau888, rebeldavid2010, adv_enture1995, Maru89, darkcenturies, B_Smiles**, ai team GTA3D, re3/Hezkore e a tutti i contributori elencati nei crediti inclusi. I contenuti integrati sono selezioni e adattamenti dei materiali forniti, non una dichiarazione che ogni ricostruzione corrisponda a un asset beta originale recuperato.

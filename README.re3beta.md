# III Beta — note tecniche

> Le risorse integrate sono ora in `beta-assets/`. Per la procedura corrente senza pacchetti esterni, vedi [README.md](README.md). La sezione Rigenerazione descrive il percorso dei manutentori con le mod sorgenti locali.

Prima integrazione sperimentale su hez-gta-re3 `54e32e6b`.

## Avvio su Windows

Apri `re3.exe` in `artifacts/re3beta-win64-selettore`. Al primo avvio scegli la cartella principale di GTA III classico per PC. Dopo la conferma, la build scrive `re3betamod.ini` accanto all'eseguibile, nella sezione `[Game]` con la chiave `DataPath`. Il file può ospitare altre sezioni per le future impostazioni di re3beta.

Agli avvii successivi il gioco usa il percorso salvato finché trova i file richiesti. Se la cartella viene spostata o manca un file essenziale, il selettore si riapre. La conferma aggiorna solo `DataPath`. Il selettore propone `gta3pcdata` o `gta3pc` quando trova una di queste cartelle risalendo dalla posizione dell'eseguibile e segnala il primo file richiesto mancante o vuoto nella cartella scelta.

`artifacts/re3beta-win64-selettore` è l'unica build corrente. Le prime due build Windows e il pacchetto sperimentale dello School Bus si trovano in `build/artifacts-archivio`.

## Opzioni III Beta

In **Impostazioni → III Beta Options**, **Player skin** permette di scegliere **Claude Beta** (predefinito), **Claude Final** o **Claude Alpha**. L'opzione viene salvata in `re3betamod.ini` nella sezione `[Player]` con la chiave `Skin`. Se cambi la variante durante una partita, riavvia re3beta per applicarla. Claude Beta sostituisce anche il modello carcerario playerp.

La prima voce è **re3 Beta: On / Off**. Salva `[Beta] Enabled=1/0` in `re3betamod.ini`. Per applicare la scelta occorre chiudere e riaprire il gioco: lo stesso avvio deve usare un insieme coerente di missioni, definizioni dei modelli, collisioni e archivi. Off usa le risorse della cartella GTA III selezionata, disattiva Claude Alpha, School Bus, modelli beta, musicisti, gesto B/L3 e Birds' Cheat Menu. I testi dei menu di re3 restano disponibili anche con Beta Off, senza i testi delle missioni Darkel. On ripristina le risorse beta e la preferenza della skin. Le impostazioni ordinarie scelte dal giocatore, comprese le densità, restano impostazioni personali.

I salvataggi rimangono separati: `userfiles-darkel` per Beta On, `userfiles` per Beta Off. Non trasferire un salvataggio Darkel alla modalità classica: i due `main.scm` sono differenti. Off non può ripristinare risorse originali che siano già state sostituite direttamente nella cartella GTA III esterna.

**re3 Options** precede **III Beta Options**. Graphics e Display/video conservano risoluzione, proporzioni, modalità schermo, VSync, limite fotogrammi, antialiasing, luminosità, distanza visiva, sottotitoli e densità. Le estensioni del motore sono in re3 Options; quelle di rendering sono nel relativo sottomenu. Il ripristino delle impostazioni ordinarie e quello delle estensioni sono separati.

| Opzione re3 | Significato |
| --- | --- |
| PS2 alpha test | Riproduce il trattamento delle trasparenze della PS2 tramite due passaggi di disegno. Riguarda bordi e sovrapposizioni di texture trasparenti; non seleziona contenuti beta. |
| Island loading | Decide se tenere in memoria solo l'isola corrente, le collisioni delle altre isole, oppure anche gli edifici delle altre isole. Più memoria può ridurre le pause ai passaggi fra isole. |
| Colour filter | Sceglie il trattamento finale dei colori, fra resa semplice, normale e variante mobile. |
| Motion blur | Intensità delle scie e della sfocatura del filtro finale. |
| Light cubes | Attiva una diversa resa delle luci luminose del mondo. |
| Droplets | Gocce sullo schermo nello stile Xbox. |
| Vehicle pipeline | Sceglie la tecnica con cui il motore disegna i veicoli, inclusa la variante Neo quando le risorse sono disponibili. |
| Neo rim light / lightmaps / road gloss | Luce sui bordi dei modelli, mappe d'illuminazione e lucentezza delle strade. |
| Free camera / vehicle camera height | Movimento della camera più libero e altezza della camera dei veicoli. |
| Extended HUD / HUD position | Adattamento dell'HUD allo schermo e posizione nello stile PC o PS2. |
| Smooth animations | Interpolazione delle animazioni fra gli aggiornamenti della simulazione. |
| Cutscene borders | Bande nere dei filmati. |

**Info and credits** raccoglie le attribuzioni dei pacchetti e i ringraziamenti. Per i pacchetti senza un'attribuzione verificabile è indicato che l'autore è da confermare.

- Beta Bobcat di Nikey Laykov, musicisti ripristinati da Voider Dev da risorse Rockstar Games e Beta Intro di Jordan15. [Beta Bobcat](https://libertycity.net/files/gta-3/150289-gta-3-beta-bobcat-normal-and-lowered.html) · [Street Musicians from Beta Version](https://libertycity.net/files/gta-3/222554-street-musicians-from-beta-version.html) · [Beta Intro](https://pl.libertycity.net/files/gta-3/170130-beta-intro.html)
- Il readme della scultura attribuisce il lavoro al progetto di B_Smiles. Beta Timecycle è attribuito a Rockstar Games e Filipcreate nella scheda del pacchetto. [B_Smiles' Workshop](https://gtaforums.com/topic/892452-b_smiles-workshop/page/2/#comment-1070244611) · [Beta Timecycle](https://gamemodding.com/en/gta-3/others/65395-beta-timecycle.html)

## Contenuti

- Tony usa `betatonyface.png`; entrambe le varianti di Eightball usano `betaeightballface.jpg` da `beta-assets/sources/betaeightandtony`. Aggiornate anche le rispettive teste dei filmati, conservando le altre texture.
- Con Beta On e Claude Beta selezionato, anche `playerp` (Claude carcerario della prima missione) usa modello e texture di Claude beta. L'archivio della skin contiene entrambi gli slot; Beta Off conserva le risorse originali.
- I due loghi GTA del menu usano `beta-assets/sources/gta3betalogo.png`, con trasparenza e proporzioni conservate.
- Comando **Burp / dito medio**: premi **B** oppure **L3** (pressione della levetta sinistra) con Claude fermo, a piedi e disarmato. Riutilizza l'animazione `FUCKU` e il modello della mano del gioco; una pressione produce un gesto e occorre attendere che finisca per ripeterlo. L3 conserva il clacson in auto. Il comando non aggiunge suoni di rutto o nuove reazioni dei pedoni. I tasti sono fissi; B e L3 non sono rimappabili dal menu.
- HUD in partita e icone delle armi da *PS2 Mod* di Daser, inclusi radar, pager e mirini.
- Sei missioni di Darkel e i relativi cambiamenti a traffico e pedoni da *GTA 3 - Beta Cars in Action* di Maru89. La build usa l'auto blu della polizia e l'Enforcer del pacchetto, lo School Bus giallo nello slot 152, Hachura, Beamer, Panto, Luton, Dyablo e Buggys. Il pacchetto accredita X2X123 per lo School Bus, qwerty213 per Panto e Luton, Surya386 per Beamer e Hachura e il team GTA Beta Version Mod per polizia ed Enforcer.
- Bobcat, Cheetah, Infernus e taxi beta dai pacchetti dedicati.
- Novy e Xmags si aggiungono alle presenze originali delle zone: i gruppi supportano fino a sedici voci, senza eliminare gli otto inserimenti originali. Sono conservate anche le presenze aggiunte dal pacchetto Darkel.
- Luton (133) e Mr. Wongs (154) sono riconosciuti separatamente dal motore. Gli ID di Darkel e `main.scm` restano invariati. Eliminata la sovrapposizione con gli ID inutilizzati dei radiocomandati di Vice City, che faceva interpretare Mr. Wongs come un RC Baron.
- Busker gestiti da `src/extras/BetaBuskers.cpp`, come veri pedoni civili (`CCivilianPed`, modelli 85-88) con collisione, salute, danni e IA. Gli strumenti sono gia nelle mesh delle mani e del bacino originali di `musicians npcs`: non vengono creati oggetti per rappresentare i musicisti.
- Band di 2-4 persone sullo stesso marciapiede, distanziate di 1,9 metri. Lo spawn e atomico: se non c'e spazio per almeno due, il sistema riprova. Sono esclusi i passaggi pedonali attraverso la strada, terreni irregolari, ostacoli e tutte le posizioni entro 70 metri dalle tre safehouse; sono protetti anche i garage dei rifugi registrati dal copione, con un margine di 45 metri. Il controllo si applica anche al comando manuale.
- Armonica, tamburello, bonghi e sax usano cicli articolati nel motore AnimBlend, ricostruiti dalle pose del pacchetto SA e dalle gerarchie originali NPC. Non sono clip originali recuperate: i pacchetti non ne contengono. Il percussionista resta seduto con i bonghi fermi e le braccia alternate; le mani che contengono armonica e sax restano stabili. Il converter genera `data/re3buskers_pose.dat` e il relativo manifesto di qualita.
- La traccia e quella fornita in `beta-assets/sources/GTA III BUSKERS MOD/Buskers song/buskers.mp3`. Il gruppo la riproduce in loop, con provenienza locale, volume pieno entro 12 metri e attenuazione graduale fino a 65 metri, volume legato agli effetti sonori e pausa durante menu, filmati e replay. Non sono fornite tracce separate per ogni strumento. Un'aggressione interrompe l'esecuzione e la musica: i pedoni riprendono l'IA civile e fuggono dall'aggressore, mentre danni, cadute e morte restano gestiti normalmente dal gioco.
- Traffico iniziale a **3x**. Il cursore esistente in **Impostazioni → Display/video → Traffic density** resta regolabile da 0.2x a 3.4x e salva la scelta in `re3.ini`. L'aggiornamento imposta 3x una sola volta anche nelle installazioni esistenti (`[re3beta] TrafficVersion=1`); poi conserva le modifiche del giocatore. Il numero reale di veicoli dipende anche da zona, missioni, spazio e limiti delle pool.
- Restauro della scultura a Newport con la relativa collisione.
- Timecycle beta, filmati introduttivi e sette schermate promozionali di caricamento.

Per Darkel serve una nuova partita. I salvataggi di questa build su Windows sono in `userfiles-darkel` sotto la cartella dati selezionata. Le stringhe nuove del pacchetto appaiono in inglese. Il readme di Maru89 segnala possibili mancanze temporanee di strade ed edifici di Portland durante le missioni di Darkel.

## Rigenerazione

Dalla cartella `re3beta`, installa prima la build, poi applica le risorse locali. Lo script delle risorse richiede Python con Pillow e NumPy (`py -3 -m pip install Pillow numpy`).

```powershell
cmake --build build/re3beta --config Release --parallel 4
cmake --install build/re3beta --config Release --prefix artifacts/re3beta-win64-selettore
py -3 utils/prepare_beta_assets.py "beta-assets/sources" ../gta3pcdata artifacts/re3beta-win64-selettore
```

## Menu e comandi aggiornati

F5 apre e chiude il menu CLEO. Numpad 8/2 spostano la selezione, 5 conferma, 4/6 diminuiscono/aumentano i valori. Backspace torna alla pagina precedente. I numeri della fila superiore non attivano le voci.

Caps Lock e il comando guarda indietro del controller (R3) a piedi mantengono Claude in idle senza ruotare corpo o testa e gira solo la visuale. Lo spawner mantiene il veicolo davanti al giocatore anche su tetti o dove manca terreno nel punto di destinazione.

**F5 → Pedestrians → Spawn buskers** crea una band di 2-4 NPC sul marciapiede libero piu vicino fuori dalle aree delle safehouse (ricerca fino a 160 metri). Conferma con numpad 5. Il messaggio indica il numero effettivamente creato; non serve una nuova partita.

La comparsa automatica cerca gruppi a 20-95 metri. Il gruppo viene rimosso quando il giocatore e lontano e non lo vede piu; dopo un'aggressione non ricompare immediatamente nello stesso punto. I pedoni ambientali non vengono salvati. La pulizia e lo streaming generici non cancellano le istanze mentre il sistema le gestisce.

Diagnostica ordinaria in `buskers.log`, nella cartella dati selezionata. La vecchia modalita `-buskertest` per gli oggetti statici e stata rimossa: non rappresentava i nuovi NPC animati. Nessun test in gioco e stato eseguito per questo aggiornamento.

## Logo in partita

In **Impostazioni → III Beta Options → On screen logo**, On mostra `beta-assets/sources/re3beta.png` in piccolo, in basso a sinistra sotto la mappa, con trasparenza e proporzioni originali, anche quando l'HUD normale è nascosto. Off lo nasconde. La modifica è immediata e viene salvata in `re3betamod.ini`, sezione `[Beta]`, chiave `OnScreenLogo=1/0`; il valore iniziale è Off. Funziona anche con la selezione separata re3 Beta su Off. Il menu III Beta usa etichette a sinistra e valori a destra per evitare sovrapposizioni.

Le pressioni brevi di F5 e dei tasti numpad del menu CLEO sono conservate fino al successivo aggiornamento logico, senza ripetere le azioni mentre il tasto resta premuto.

## Cursore delle III Beta Options

Il controllo del mouse ora ignora le righe informative (`MENUACTION_LABEL`), come fa il disegno delle opzioni: la riga invisibile del promemoria sul riavvio non sposta piu la selezione rispetto al cursore.

Le animazioni dei busker escludono i normali idle e i movimenti automatici della testa durante la performance. I colpi delle percussioni sollevano le mani rispetto alla posa di contatto, con fasi alternate; le mani degli strumenti a fiato restano ferme. Tab conserva le normali funzioni senza attivare la visuale posteriore aggiunta.

## Audio ripristinato, HUD e musicisti

Integrato localmente **GTA 3 Audio Restoration** di **VillageIdiot**: `a3_ss.wav`, `c1_tex.wav`, `class.wav` e `police.wav`, senza ricampionamento. Include i dialoghi PS2 di Asuka e Catalina, il brano ripristinato su Double Clef FM e la variante PS2 della radio della polizia. Il sottotitolo inglese `CAT2_D` viene unito ai testi della mod; i testi Darkel, i menu e le altre traduzioni vengono conservati. Il resolver audio dà precedenza ai WAV del pacchetto anche quando la tabella PC indica un MP3 e usa gli stessi percorsi per calcolare la durata degli stream. Con Beta Off torna ai dati esterni originali. Credito nel menu e in `CREDITS.md`; fonte e readme in `beta-assets/credits/cut audio to restore/`.

Il contatore dei soldi usa rosso scuro `(180, 32, 32)` con Beta On; Beta Off conserva il colore PC.

Lo spawn automatico e quello manuale richiedono ora una parete reale dietro ciascun musicista, verificata a due altezze, e spazio libero per 2,2 metri davanti. La normale della parete determina l'orientamento; il gruppo deve guardare verso il percorso stradale più vicino. Le pareti devono essere a portata del marciapiede e non valgono auto parcheggiate, pedoni o piccoli oggetti. Se non c'è spazio per almeno due musicisti davanti allo stesso muro, la ricerca riprova senza creare una band parziale. Le esclusioni delle safehouse restano attive. `buskers.log` riporta posizione e direzione del gruppo.

L'ordine dei frame nei DFF dei busker viene adattato a quello dei pedoni originali: re3 clona le associazioni delle animazioni civili per indice di visita, e il diverso ordine assegnava movimenti alle articolazioni sbagliate durante camminata e fuga. I frame riflessi vengono convertiti in basi destre, trasferendo la riflessione nei vertici e nelle normali delle mesh senza cambiare la forma visibile a riposo: le quaternion del motore non possono rappresentare una riflessione. La ricostruzione delle gambe evita inoltre le ambiguità delle UV identiche: posa nativa per i musicisti in piedi, cosce aperte e ginocchia rilassate per il percussionista. I due bonghi originali sono componenti della mesh `Smid` e restano fra le gambe, sotto le mani. Le performance usano un ciclo da 0,8 secondi e colpi delle percussioni più ampi e alternati; restano animazioni ricostruite dai riferimenti disponibili.

La posa del percussionista recupera ora la flessione delle gambe dal riferimento seduto della mod SA: ginocchia sollevate, tibie rivolte verso terra e piedi vicini al corpo. Le UV della gamba destra nel riferimento sono diverse; la flessione viene ricostruita dalla sinistra nelle coordinate anatomiche del rig. Eliminata la precedente posa con gambe distese in avanti. Gli altri tre musicisti restano invariati.

## Nomi beta e menu aggiornati

Con Beta On, i nomi dei veicoli della lista beta sono applicati alle chiavi GXT in tutte le lingue, compresi i nomi visualizzati entrando nei veicoli. Per i nomi alternativi sono usati Cop Car, Hum Vee, Ice Creamer, PHUQ-2 e U-Jerk Truck. Beta Off conserva i nomi retail. Rimossa la riga invisibile RB_RST dalle III Beta Options, che veniva selezionata dal controller tra re3 Beta e On screen logo. Il vecchio logo re3betaedition.png è stato eliminato; gta3betalogo.png è ora il logo del menu e re3beta.png il logo sotto il radar.

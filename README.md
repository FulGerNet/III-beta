<p align="center">
  <img src="gta3betalogo.png" alt="III Beta" width="320">
</p>

# III Beta

**Liberty City, ripensata attraverso i contenuti e l'atmosfera delle prime versioni di GTA III.**

III Beta, precedentemente chiamato **re3beta / re3 Beta Edition**, è un progetto amatoriale sperimentale che integra in re3 missioni, veicoli, personaggi e dettagli visivi ispirati allo sviluppo di Grand Theft Auto III. Riunisce il lavoro di diversi modder e lo adatta al motore, con opzioni dedicate e una modalità classica separata.

Il progetto è curato da **FulGerNet** e deriva dal fork [hez-gta-re3 di Hezkore](https://github.com/Hezkore/hez-gta-re3), con base d'integrazione `54e32e6b`. Non è una beta ufficiale recuperata: comprende restauri della community, ricostruzioni e adattamenti originali. Il gioco e le risorse originali appartengono ai rispettivi titolari.

[Repository](https://github.com/FulGerNet/III-beta) · [Release](https://github.com/FulGerNet/III-beta/releases) · [Segnalazioni](https://github.com/FulGerNet/III-beta/issues) · [Crediti completi](CREDITS.md)

## Cosa include

- **Sei missioni di Darkel**, dal pacchetto *GTA 3 - Beta Cars in Action*, con modifiche a traffico, pedoni e veicoli parcheggiati.
- **Veicoli beta e ricostruiti**: School Bus, Hachura, Beamer, Panto, Luton, Dyablo, Buggys, polizia ed Enforcer, oltre a Bobcat, Cheetah, Infernus, taxi e Bug dai pacchetti dedicati.
- **Claude Beta** predefinito e **Claude Alpha**, selezionabili insieme a Claude Final. Claude Beta sostituisce anche l’abito carcerario della prima missione.
- **Musicisti di strada**: gruppi di 2–4 NPC davanti a un muro e rivolti verso la strada, con rig compatibili con le animazioni civili, pose ricostruite, musica posizionale e reazioni alle aggressioni; comparsa automatica o dal menu F5.
- **GTA 3 Audio Restoration di VillageIdiot**: dialoghi PS2 di Asuka e Catalina, brano su Double Clef FM e radio della polizia dal pacchetto fornito; sottotitolo inglese integrato nei testi esistenti.
- **HUD e icone PS2**, contatore dei soldi rosso in modalità beta, scultura di Newport con collisione, timecycle beta, intro e sette schermate promozionali di caricamento.
- **III Beta Options**, selettore Beta On/Off, logo opzionale sullo schermo e crediti nel gioco.
- **Nomi beta dei veicoli** in tutte le lingue con Beta On, volti beta di Tony e delle due varianti di Eightball, comprese le teste dei filmati.
- **Menu ispirato al Cleo Cheat Menu di Birds**, integrato nel codice, e gesto del dito medio con B/L3.
- Miglioramenti ereditati da re3 e dal fork Hezkore: supporto widescreen e controller, opzioni di rendering, animazioni interpolate e varie correzioni.

La configurazione di riferimento dell'integrazione è **Windows x64, Direct3D 9 e OpenAL**. Il motore di origine supporta altre piattaforme, ma questo non equivale a una verifica di III Beta su tutte quelle piattaforme.

## Requisiti e installazione

Serve una propria copia di **Grand Theft Auto III classico per PC**, con i dati originali completi. La Definitive Edition non è la versione prevista. Le mod usate da III Beta sono incluse nel repository in `beta-assets/`, già adattate all'integrazione. I file che contengono anche parti originali vengono ricostruiti dalla propria copia del gioco, senza pubblicare tali parti come file completi.

Se è disponibile una release di III Beta:

1. Estrai il pacchetto in una cartella scrivibile dedicata.
2. Avvia `re3.exe` e seleziona la cartella principale del tuo GTA III classico.
3. Avvia una **nuova partita** per le missioni di Darkel.

Il selettore salva il percorso in `re3betamod.ini`, accanto all'eseguibile, sotto `[Game] DataPath`. Se il percorso non è più valido, viene richiesto nuovamente. Non usare le release di Hezkore come pacchetti III Beta: sono build del progetto di origine.

Nell'ambiente di sviluppo locale, il pacchetto corrente si trova in `artifacts/re3beta-win64-selettore`; questa cartella generata non è inclusa nel repository.

## Modalità, impostazioni e salvataggi

Apri **Impostazioni → III Beta Options**:

| Opzione | Comportamento |
| --- | --- |
| re3 Beta | On abilita le risorse beta; Off usa quelle della cartella GTA III selezionata. Richiede il riavvio. |
| Player skin | Claude Beta (predefinito), Claude Alpha o Claude Final. Riavvia per applicare un cambio durante una partita. |
| On screen logo | Mostra o nasconde immediatamente il logo re3beta in piccolo sotto la mappa, in basso a sinistra; inizialmente Off. |
| Info and credits | Attribuzioni dei pacchetti e ringraziamenti. |

Le preferenze beta sono in `re3betamod.ini`; le impostazioni ordinarie del motore in `re3.ini`. **re3 Options** raccoglie le estensioni del motore, con un sottomenu per il rendering. Il traffico iniziale è impostato a 3x; il cursore Traffic density resta regolabile da 0.2x a 3.4x.

I salvataggi sono sotto la cartella dati selezionata: **`userfiles-darkel` con Beta On**, **`userfiles` con Beta Off**. I due copioni `main.scm` sono differenti: non trasferire i salvataggi fra le modalità. Beta Off non ripristina i file originali se altre mod li hanno già sovrascritti nella cartella esterna. Conserva una copia pulita dei dati.

## Comandi aggiunti

| Comando | Azione |
| --- | --- |
| F5 | Apre/chiude il menu integrato di Birds. |
| Numpad 8 / 2 | Sposta la selezione. |
| Numpad 5 | Conferma. |
| Numpad 4 / 6 | Modifica i valori. |
| Backspace | Torna indietro. |
| F5 → Pedestrians → Spawn buskers | Cerca un marciapiede libero e crea una band lontano dai rifugi. |
| B / L3 | Gesto del dito medio, fermo a piedi e disarmato. L3 conserva il clacson in auto. |
| Caps Lock / R3 a piedi | Visuale posteriore senza ruotare Claude. |

Il menu è un'integrazione nativa: non occorre installare CLEO per queste funzioni. DLL/ASI e mod che modificano l'eseguibile GTA III originale non sono automaticamente compatibili con re3.

## Compilazione da sorgenti

Clona questo repository con i sottomoduli:

```powershell
git clone --recurse-submodules https://github.com/FulGerNet/III-beta.git
cd III-beta
```

Su Windows servono Git, CMake 3.14 o successivo, Visual Studio con strumenti C++ e Windows SDK, e le dipendenze Direct3D 9 richieste da librw. Serve anche Python 3.10 o successivo per installare le risorse integrate. OpenAL e mpg123 sono nei percorsi `vendor` usati qui sotto. Seleziona un generatore Visual Studio installato; nell'esempio viene usato Visual Studio 2022:

```powershell
cmake -S . -B build/re3beta -G "Visual Studio 17 2022" -A x64 -DRE3_INSTALL=ON -DRE3_GAME_DATA_DIR="C:/percorso/GTA III" -DLIBRW_PLATFORM=D3D9 -DRE3_AUDIO=OAL -DOPENAL_INCLUDE_DIR="$PWD/vendor/openal-soft/include" -DOPENAL_LIBRARY="$PWD/vendor/openal-soft/libs/Win64/OpenAL32.lib" -Dmpg123_INCLUDE_DIR="$PWD/vendor/mpg123/include" -Dmpg123_LIBRARIES="$PWD/vendor/mpg123/lib/Win64/libmpg123-0.lib"
cmake --build build/re3beta --config Release --parallel 4
cmake --install build/re3beta --config Release --prefix artifacts/re3beta-win64-selettore
```

Con `RE3_GAME_DATA_DIR` impostato alla propria cartella GTA III, `cmake --install` installa anche le mod integrate da **[beta-assets/](beta-assets/README.md)**. Non occorre più recuperare `beta-assets/sources`, né installare Pillow o NumPy per preparare il pacchetto. Il programma di installazione verifica gli hash dei dati richiesti e ricostruisce localmente i file misti. Se i dati non corrispondono alla versione attesa, segnala il file incompatibile senza installare un overlay parziale.

In alternativa, dopo aver installato il motore senza `RE3_GAME_DATA_DIR`, esegui:

```powershell
py -3 utils/beta_bundle.py install "C:/percorso/GTA III" artifacts/re3beta-win64-selettore
```

Completa il pacchetto Windows con le librerie audio:

```powershell
Copy-Item vendor/openal-soft/dist/Win64/OpenAL32.dll artifacts/re3beta-win64-selettore/
Copy-Item vendor/mpg123/dist/Win64/libmpg123-0.dll artifacts/re3beta-win64-selettore/
```

La destinazione deve essere esterna alla cartella originale di GTA III. I file in `beta-assets/files/` sono risorse delle mod; quelli in `beta-assets/patches/` conservano le modifiche e i riferimenti necessari a ricostruire i file misti. Il manifesto elenca tutti i file e i relativi hash. I pacchetti sorgenti esterni restano necessari soltanto ai manutentori che vogliono rigenerare il bundle con `utils/beta_bundle.py export`; quel percorso usa `requirements-assets.txt` e gli script storici.

Per il dettaglio dei contenuti e delle implementazioni consulta le [note tecniche di III Beta](README.re3beta.md). La [documentazione storica di re3](docs/upstream/README.re3.md) è conservata come riferimento: istruzioni, release e politiche lì descritte appartengono al progetto di origine.

## Stato e limiti conosciuti

Il progetto è sperimentale. Le nuove stringhe delle missioni Darkel sono in inglese. Il readme del pacchetto di Maru89 segnala possibili mancanze temporanee di strade ed edifici a Portland durante quelle missioni. Le animazioni dei musicisti sono ricostruite, non clip originali recuperate; la musica fornita è una traccia di gruppo, senza strumenti separati. La diagnostica dei musicisti viene scritta in `buskers.log` nella cartella dati.

## Contribuire

Apri una [issue](https://github.com/FulGerNet/III-beta/issues) indicando versione o commit, sistema operativo, modalità Beta On/Off, passaggi per riprodurre il problema ed eventuali mod esterne. Non allegare dati del gioco o percorsi personali non necessari. Per il codice consulta [CODING_STYLE.md](CODING_STYLE.md); accompagna le modifiche con una descrizione e le verifiche realmente eseguite.

Le vecchie automazioni nightly del fork di origine sono archiviate in `docs/upstream/` e non sono attive: costruivano anche Vice City e Liberty City Stories e non preparavano i pacchetti esterni di III Beta. Non è prevista una pubblicazione automatica di release da questo repository.

## Crediti e condizioni d'uso

Il progetto si basa sul lavoro del team re3, di Hezkore e degli autori delle mod elencati in **[CREDITS.md](CREDITS.md)**. Grazie anche a chi sostiene e prova III Beta. Lo sviluppo dell'integrazione è stato assistito da ChatGPT.

Il progetto di origine non assegna una licenza generale al codice e ne indica l'uso per studio, documentazione e modding, scoraggiando pirateria e uso commerciale. Questa preparazione non introduce una nuova licenza per il codice ereditato o per le mod. Le dipendenze mantengono le rispettive licenze; i crediti non sostituiscono i permessi di ridistribuzione dei pacchetti esterni. III Beta non è affiliato a Rockstar Games o Take-Two Interactive.

# Crediti di III Beta

III Beta è curato da **FulGerNet**. L'integrazione riunisce contributi di autori diversi: il loro lavoro resta attribuito ai rispettivi creatori. Le attribuzioni seguenti provengono dai readme locali, dalle note di integrazione e dalle stringhe dei crediti in `utils/prepare_beta_assets.py`. Dove manca una conferma viene dichiarato esplicitamente.

## Motore e progetto di origine

- **Rockstar Games e i team originali di GTA III** — gioco, mondo, personaggi e risorse originali.
- **Team re3 e collaboratori** — reverse engineering e motore: fra gli autori ricordati dalla documentazione originale, aap, Fire_Head, shfil, erorcun, Nick007J e Serge. Per la storia completa si conserva il [README originale](docs/upstream/README.re3.md) e la cronologia Git.
- **Hezkore e collaboratori di [hez-gta-re3](https://github.com/Hezkore/hez-gta-re3)** — fork di partenza e miglioramenti del motore.
- **aap e collaboratori di [librw](https://github.com/aap/librw)** — implementazione del rendering.
- **Autori delle dipendenze in `vendor/`** — librerie audio, video e supporto; conservare i rispettivi avvisi e file di licenza.

## Mod integrate o usate come riferimento

| Mod / contenuto | Autori e contributi | Fonte dell'attribuzione |
| --- | --- | --- |
| GTA 3 - Beta Cars in Action | **Maru89**: missioni Darkel e pacchetto di integrazione | `GTA3 Beta Cars and missions/readme.txt` |
| Panto e Luton | **qwerty213** | Crediti del pacchetto Maru89 |
| Beamer e Hachura | **Surya386** | Crediti del pacchetto Maru89 |
| School Bus | **X2X123** | Crediti del pacchetto Maru89 |
| Beta Police ed Enforcer | **GTA Beta Version Mod team** | Crediti del pacchetto Maru89 |
| Aiuto con gli script Sanny Builder del pacchetto Darkel | **ZAZ** | Ringraziamenti del pacchetto Maru89 |
| PS2 Mod: HUD, radar, pager, mirini e icone armi | **Daser** | Pacchetto locale e crediti integrati; non viene usata l'intera mod |
| GTA 3 Audio Restoration: dialoghi di Asuka e Catalina, Double Clef FM e radio della polizia PS2 | **VillageIdiot** (account **ViIIageldiot**); audio originale **Rockstar Games** | [Pagina dell'autore](https://www.nexusmods.com/gta3/mods/233), pacchetto locale `cut audio to restore/GTA3` |
| Beta Bobcat | **Nikey Laykov** | [Pagina del pacchetto](https://libertycity.net/files/gta-3/150289-gta-3-beta-bobcat-normal-and-lowered.html), già citata nelle note di integrazione |
| Beta Taxi | **v5 voltage, SanAndreasFan1992, Nikey Laykov** | Crediti integrati nello script delle risorse |
| Beta Cheetah | **Autore da confermare** | Pacchetto locale `beta cetaah car` |
| Texture del poliziotto beta | **Autore da confermare** | `beta policeman texture/Beta-GTAIII-Characters-COP2Texture.webp`; integrata tramite patch del TXD originale |
| Beta Infernus | **Autore da confermare** | Pacchetto locale `beta infernus car` |
| Bug / maggiolino | **Autore della ricostruzione da confermare**; modello basato su *Hurby* di **boesher gta freaks** (2002) | `beta maggiolino/BUG/Readme.txt`; l'autore del modello di base non è presentato come autore del pacchetto |
| Face of Liberty: scultura di Newport | **B_Smiles** | Readme locale e [B_Smiles' Workshop](https://gtaforums.com/topic/892452-b_smiles-workshop/page/2/#comment-1070244611) |
| Street Musicians from Beta Version | **Rockstar Games**, risorse originali; **Voider Dev**, ripristino | [Pagina del pacchetto](https://libertycity.net/files/gta-3/222554-street-musicians-from-beta-version.html), già citata nelle note |
| GTA III BUSKERS MOD per San Andreas: riferimento per pose e traccia musicale | **Autore del pacchetto da confermare**; autore e diritti della traccia non verificati separatamente | Pacchetto locale, incluso `Buskers song/buskers.mp3` |
| Beta Timecycle | **Rockstar Games, Filipcreate** | [Pagina del pacchetto](https://gamemodding.com/en/gta-3/others/65395-beta-timecycle.html), già citata nelle note |
| Beta Intro | **Jordan15** | [Pagina del pacchetto](https://pl.libertycity.net/files/gta-3/170130-beta-intro.html), già citata nelle note |
| Promotion Loading Screens | **Autore da confermare** | Pacchetto locale `beta loading screens` |
| Claude Alpha | **Autore da confermare** | Pacchetto locale `alphaclaude` |
| Claude Beta | **Autore del modello fornito da confermare** | Pacchetto locale `claudebetatofix`; adattamento del rig al motore e sostituzione di player/playerp nell'integrazione |
| Volti beta di Tony ed Eightball | **Attribuzione da confermare** | Texture fornite in `betaeightandtony`; integrate anche nelle teste dei filmati |
| Cleo Cheat Menu | **Birds** | Crediti integrati e pacchetto locale `cleo`; le funzioni sono adattate al codice di re3 |
| Logo III Beta / `gta3betalogo.png` e logo in partita | **Attribuzione grafica da confermare** | Immagini fornite con i materiali locali del progetto |

Gli altri contenuti del pacchetto Darkel, inclusi Dyablo, Buggys, Novy e Xmags, sono accreditati al pacchetto come insieme: il suo readme non fornisce un'attribuzione individuale per ciascuno di essi. La presenza di un file nella raccolta locale non implica che sia integrato: l'elenco riguarda le risorse usate dallo script e documentate nelle note.

## Adattamenti di III Beta

L'integrazione comprende il selettore della cartella dati, la modalità Beta On/Off, le opzioni dedicate, la separazione dei salvataggi, l'adattamento dei pacchetti al motore e il sistema dei musicisti civili animati. Le animazioni dei musicisti sono ricostruzioni a partire dai riferimenti disponibili, non animazioni ufficiali recuperate. Sviluppo assistito da **ChatGPT**.

Grazie a tutte le persone che credono nel progetto, lo provano e contribuiscono con segnalazioni e correzioni.

## Conservazione delle attribuzioni

Il readme di Maru89 dichiara che i modelli del suo pacchetto sono usati con permesso; questa dichiarazione riguarda quel pacchetto e non costituisce un nuovo permesso generale per III Beta. Conservare i readme e le condizioni degli autori quando si prepara una distribuzione. Per correggere o completare un credito, aprire una [segnalazione](https://github.com/FulGerNet/III-beta/issues) indicando la fonte originale.

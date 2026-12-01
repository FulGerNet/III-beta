# Risorse integrate di III Beta

Questa cartella contiene le risorse delle mod usate dall'integrazione, i readme degli autori in `credits/` e un manifesto con dimensioni, provenienza tecnica e hash SHA-256.

- `files/`: risorse delle mod che non richiedono un file originale esterno.
- `patches/`: sole modifiche e riferimenti a intervalli dei file originali. Non contiene copie complete dei file originali usati come base.
- `manifest.json`: elenco completo dei file da ricostruire e degli archivi mod da assemblare.
- `sources/`: pacchetti sorgenti dei manutentori, solo locali ed esclusi da Git. Sostituisce la vecchia cartella esterna `Things to add`; non serve per compilare o installare il bundle.

Il manifesto versione 2 conserva le risorse grandi in parti da massimo 48 MiB (`.part000`, `.part001`, ecc.), adatte a GitHub. L'installer le riunisce nell'ordine indicato e verifica dimensione e SHA-256 del file completo prima dell'installazione: l'audio non viene ricampionato o ricodificato. Sono ancora supportati i manifesti versione 1.

Per rigenerare il bundle dai pacchetti sorgenti locali, dalla radice del repository:

```powershell
py -3 utils/beta_bundle.py export beta-assets/sources "C:/percorso/GTA III" build/beta-assets-export
```

I file misti (missioni, definizioni, testi, collisioni, menu, texture del poliziotto e altri sostituti di file esistenti) vengono ricostruiti dalla copia locale di GTA III. La versione dei dati deve corrispondere agli hash del manifesto; in caso contrario l'installazione si interrompe prima di copiare le risorse. Non viene modificata la cartella originale.

```powershell
py -3 utils/beta_bundle.py install "C:/percorso/GTA III" artifacts/re3beta-win64-selettore
```

L'installazione del bundle usa solo la libreria standard di Python 3.10 o successivo: non richiede Pillow, NumPy o i pacchetti esterni. Questi ultimi servono soltanto ai manutentori che rigenerano il bundle con il comando `export`.

Il bundle comprende le risorse prodotte dall'attuale integrazione; non comprende pacchetti inutilizzati, alternative non selezionate, salvataggi, impostazioni personali o l'archivio originale `gta3.img`. Non è un gioco autonomo. Crediti in [CREDITS.md](../CREDITS.md).

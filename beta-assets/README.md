# Risorse integrate di III Beta

Questa cartella contiene le risorse delle mod usate dall'integrazione, i readme degli autori in `credits/` e un manifesto con dimensioni, provenienza tecnica e hash SHA-256.

- `files/`: risorse delle mod che non richiedono un file originale esterno.
- `patches/`: sole modifiche e riferimenti a intervalli dei file originali. Non contiene copie complete dei file originali usati come base.
- `manifest.json`: elenco completo dei file da ricostruire e degli archivi mod da assemblare.

I file misti (missioni, definizioni, testi, collisioni, menu, texture del poliziotto e altri sostituti di file esistenti) vengono ricostruiti dalla copia locale di GTA III. La versione dei dati deve corrispondere agli hash del manifesto; in caso contrario l'installazione si interrompe prima di copiare le risorse. Non viene modificata la cartella originale.

```powershell
py -3 utils/beta_bundle.py install "C:/percorso/GTA III" artifacts/re3beta-win64-selettore
```

L'installazione del bundle usa solo la libreria standard di Python 3.10 o successivo: non richiede Pillow, NumPy o i pacchetti esterni. Questi ultimi servono soltanto ai manutentori che rigenerano il bundle con il comando `export`.

Il bundle comprende le risorse prodotte dall'attuale integrazione; non comprende pacchetti inutilizzati, alternative non selezionate, salvataggi, impostazioni personali o l'archivio originale `gta3.img`. Non è un gioco autonomo. Crediti in [CREDITS.md](../CREDITS.md).

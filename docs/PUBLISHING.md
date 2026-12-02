# Pubblicare III Beta su GitHub

La radice Git è questa cartella (`re3beta` nell'ambiente locale), non la cartella superiore `gta3betaedition`. Pubblicare i sorgenti da qui; non aggiungere `gta3pcdata`, `beta-assets/sources`, build, salvataggi o impostazioni personali.

Il checkout locale proviene da Hezkore. Per conservare il riferimento e impostare la destinazione III Beta, verificare prima `git remote -v`, quindi, se origin punta ancora a Hezkore e non esiste già upstream:

```powershell
git remote rename origin upstream
git remote add origin https://github.com/FulGerNet/III-beta.git
git fetch origin
```

Controllare la cronologia del repository remoto prima di integrare eventuali commit già presenti. Non usare push forzati per sostituirla. Verificare `git status`, includere nel commit anche i sorgenti dell'integrazione III Beta e i nuovi script in `utils/`, quindi pubblicare il branch scelto. Il nome locale può essere controllato con `git branch --show-current`; la scelta fra main e master deve essere coerente con il repository remoto.

`README.md`, `CREDITS.md` e `grandtheftauto3logo.png` devono trovarsi nella radice del repository pubblicato. Le istruzioni di preparazione dei pacchetti sono nel README. Le build generate non entrano nei commit: eventuali release vanno preparate separatamente, controllando prima le condizioni delle risorse incluse e conservando i crediti degli autori.

Il repository ora include anche `beta-assets/`: pubblicare questa cartella insieme ai sorgenti e al manifesto. I dati originali restano esterni; non sostituire le patch con i file ricostruiti in `artifacts/`. Il remote `origin` punta a FulGerNet/III-beta e `upstream` conserva il fork Hezkore.

# Automazioni del fork di origine

I file YAML in questa cartella sono copie storiche e non sono eseguiti da GitHub Actions. La nightly originale costruisce master, miami e lcs, pubblica release, elimina le nightly precedenti e aggiorna le issue: non è adatta alla distribuzione di III Beta né prepara le sue mod esterne. Gli script `.github/nightly-versions.sh` e `.github/potentially-fixed.sh` sono conservati ma non hanno workflow attivi che li invochino.

Il README.re3.md è una copia della documentazione upstream prima della preparazione di III Beta. I suoi collegamenti relativi sono storici e vanno interpretati rispetto alla radice del progetto di origine.

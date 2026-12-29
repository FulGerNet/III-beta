# Beta III 0.3.0 installer

The Windows ZIP installs beside its own executable and reads assets from a separate classic GTA III or **unmodified re3 data folder**. `GTA3.exe` is not required. This addresses [issue #3](https://github.com/FulGerNet/III-beta/issues/3): manual merging with a re3 installation is unnecessary.

## Normal installation

1. Extract the complete ZIP into a writable folder outside the source game/re3 data folder. Do not run directly inside the ZIP.
2. Run `Launch Beta III.cmd`.
3. Select the data folder containing `models`, `data` and `anim`. You can select `re3.exe`, one of those subfolders or a parent containing one unambiguous data folder when using `-GameData`.
4. Wait for verification/reconstruction, then start a new game for the merged Darkel campaign. Existing saves retain their separate script profile.

Windows PowerShell 5.1 and .NET Framework are used; Python, CLEO and ASI are not required. Keep approximately 6 GB free for the ZIP, reconstructed files and staging. The source folder is read-only throughout installation. Source and destination cannot be the same folder or contain one another.

## Source detection and compatibility

The launcher reuses `[Game] DataPath` in `re3betamod.ini`. It also recognizes adjacent `gta3pcdata`, `gta3pc`, `gta3` and `re3` folders. Source resolution accepts the actual data root, its executable, common game subfolders and one unambiguous child data folder. An ambiguous parent asks for a more specific folder.

The installer checks the data rather than the presence or hash of a particular executable. Original data hashes remain useful diagnostics, but a different source hash is accepted **only when the complete reconstructed resource has the exact expected SHA-256 and size**. This accommodates differences in unused bytes, padding and self-contained patches in otherwise compatible re3 distributions. Every output is verified before installed assets change. Missing/changed required bytes still stop installation; up to twelve affected resources are reported together. Converted assets and arbitrary modded folders are not promised compatible.

The Python maintainer installer uses the same output-verification rule. No installer downloads replacement original game files or alters the selected source. Archive entries are bounds-checked and the IMG index is cached during installation.

## Command-line options

```powershell
.\"Launch Beta III.cmd" -GameData "D:\Games\Unmodified re3" -PrepareOnly -NonInteractive
.\"Launch Beta III.cmd" -Repair -PrepareOnly -NonInteractive
```

- `-GameData`: select/change the source, also when a package is already installed. An existing INI is updated without resetting Beta experience or Extra addons.
- `-PrepareOnly`: verify/install without starting the game.
- `-Repair`: rebuild resources even if the manifest marker is current.
- `-NonInteractive`: fail with a useful message instead of opening a folder dialog when no source can be found.

Non-ASCII paths are retained using a Windows-compatible UTF-16 INI. An interrupted repair invalidates the old success marker before file promotion so the next launch retries. Missing core reconstructed files also trigger reconstruction. Saves and personal options are not part of the clean release ZIP.

## Troubleshooting

- **Source differs in required data:** select another complete, unmodified classic PC GTA III/re3 data folder with `-GameData`. An executable-only re3 download is insufficient.
- **More than one game-data folder:** select the intended child directly.
- **Corrupt package asset:** extract a fresh copy of the complete ZIP; check its `.zip.sha256` file.
- **A generated file is missing or damaged:** run with `-Repair`. The source files are never repaired or overwritten.
- **Setup succeeds but gameplay needs checking:** installation verification does not substitute for the maintainer's in-game checks.

The installer regression suite exercises source discovery without GTA3.exe, exact-output acceptance of compatible variations, rejection of changed required bytes, failed-install preservation, source separation, Unicode paths and `-PrepareOnly` preference migration. These checks do not launch the game.

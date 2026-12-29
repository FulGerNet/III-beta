# Beta III 0.3.0 integrated assets

This folder contains the mod assets used by the integration, author notices under `credits/`, and a manifest recording file sizes, reconstruction references and SHA-256 hashes.

- `files/`: mod assets that do not require an external original file.
- `patches/`: modifications and references to original byte ranges, without complete copies of the original base files.
- `manifest.json`: the full list of files to reconstruct and mod archives to assemble.
- `vehicle-pack.json`: imported DFF source-to-slot mapping, preservation status, source/package hashes and material corrections.
- `rnc-map-integration.json`, `liberty-statues.json`: approved map groups, preserved content, the added small sculpture and collision ownership.
- `claude-head-v030.json`: final Blender source/export hashes and the assigned image's pixel hash; packed Blender edits take precedence over external PNGs.
- `loading-final.json`, `beta-weapon-textures.json`: complete loading coverage and independent vehicle/weapon raster variants.
- `sources/`: maintainer source packs, local only and excluded from Git. Replaces the old external `Things to add` folder; not required to build or install the bundle.

Manifest version 2 stores large assets in parts no larger than 48 MiB (`.part000`, `.part001`, etc.), suitable for GitHub. The installer joins them in order and verifies complete file size and SHA-256 before installation. Audio is not resampled or re-encoded. Version 1 manifests remain supported.

To regenerate the bundle from local source packs, run from the repository root:

```powershell
py -3 utils/beta_bundle.py export beta-assets/sources "C:/path/to/GTA III" build/beta-assets-export
```

Mixed files are reconstructed from a local classic GTA III or unmodified re3 data folder. Source variations are accepted only if the complete reconstructed resource still matches its expected size and SHA-256. Incompatible required bytes stop installation before assets are copied. The source folder is not modified. See [the installer guide](../docs/installer.md), including support for upstream re3 data without GTA3.exe.

```powershell
py -3 utils/beta_bundle.py install "C:/path/to/GTA III" artifacts/re3beta-win64-selettore
```

Installing the bundle requires only Python 3.10 or newer's standard library. Pillow, NumPy and external source packs are only required for maintainer regeneration with `export`.

The bundle includes assets used by the current integration. It excludes unused packs, unselected alternatives, saves, personal preferences and the original `gta3.img`. The initial distributable preference preset is kept separately at `gamefiles/re3-defaults.ini`. This is not a standalone game. See [CREDITS.md](../CREDITS.md).

The additional vehicle pack originally supplied DFF models only. Recovered texture reconstructions by Derrick Keno now extend 14 dictionaries, supplying 49 previously unresolved names; three Rhino/Predator references remain unavailable. Texture and material corrections are documented in [the vehicle notes](../docs/vehicle-pack.md) and `recovered-vehicle-textures.json`. Existing bundled vehicle replacements are preserved.

`beta-radios.json` records the original hashes and WAV format of Head Radio and Lips 106 from GTA 3 Beta Radios (Lite), by Pedro Alvarez / Pedro1601 / PedroAlvarez1601. Both streams are retained as split bundle assets and used with Beta On. Source downloads are no longer required; original notices are preserved under `credits/`.

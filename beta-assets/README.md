# III Beta integrated assets

This folder contains the mod assets used by the integration, author notices under `credits/`, and a manifest recording file sizes, reconstruction references and SHA-256 hashes.

- `files/`: mod assets that do not require an external original file.
- `patches/`: modifications and references to original byte ranges, without complete copies of the original base files.
- `manifest.json`: the full list of files to reconstruct and mod archives to assemble.
- `vehicle-pack.json`: imported DFF source-to-slot mapping, preservation status, source/package hashes and material corrections.
- `sources/`: maintainer source packs, local only and excluded from Git. Replaces the old external `Things to add` folder; not required to build or install the bundle.

Manifest version 2 stores large assets in parts no larger than 48 MiB (`.part000`, `.part001`, etc.), suitable for GitHub. The installer joins them in order and verifies complete file size and SHA-256 before installation. Audio is not resampled or re-encoded. Version 1 manifests remain supported.

To regenerate the bundle from local source packs, run from the repository root:

```powershell
py -3 utils/beta_bundle.py export beta-assets/sources "C:/path/to/GTA III" build/beta-assets-export
```

Mixed files (missions, definitions, text, collisions, menus, police textures and other replacements) are reconstructed from the local GTA III copy. Game data must match the manifest hashes; otherwise installation stops before copying assets. The original folder is not modified.

```powershell
py -3 utils/beta_bundle.py install "C:/path/to/GTA III" artifacts/re3beta-win64-selettore
```

Installing the bundle requires only Python 3.10 or newer's standard library. Pillow, NumPy and external source packs are only required for maintainer regeneration with `export`.

The bundle includes assets used by the current integration. It excludes unused packs, unselected alternatives, saves, personal preferences and the original `gta3.img`. The initial distributable preference preset is kept separately at `gamefiles/re3-defaults.ini`. This is not a standalone game. See [CREDITS.md](../CREDITS.md).

The additional vehicle pack originally supplied DFF models only. Recovered texture reconstructions by Derrick Keno now extend 14 dictionaries, supplying 49 previously unresolved names; three Rhino/Predator references remain unavailable. Texture and material corrections are documented in [the vehicle notes](../docs/vehicle-pack.md) and `recovered-vehicle-textures.json`. Existing bundled vehicle replacements are preserved.

`beta-radios.json` records the original hashes and WAV format of Head Radio and Lips 106 from GTA 3 Beta Radios (Lite), by Pedro Alvarez / Pedro1601 / PedroAlvarez1601. Both streams are retained as split bundle assets and used with Beta On. Source downloads are no longer required; original notices are preserved under `credits/`.

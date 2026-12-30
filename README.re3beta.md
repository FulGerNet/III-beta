# Beta III v0.3.0 — technical notes

The current user guide is [README.md](README.md). [Beta options](docs/beta-options.md) is authoritative for package ownership and INI order; older release documents are historical. Upstream is integrated through Hezkore `5f84f8d3`.

## Building and installing

Clone with submodules. Use Git, CMake, an installed Visual Studio C++ generator and the Windows SDK. The maintained build is Windows x64/D3D9/OpenAL; the following uses Visual Studio 2022 as an example.

```powershell
git clone --recurse-submodules https://github.com/FulGerNet/III-beta.git
cd III-beta
cmake -S . -B build/re3beta -G "Visual Studio 17 2022" -A x64 -DRE3_INSTALL=ON -DRE3_GAME_DATA_DIR="C:/path/to/clean GTA III or re3 data" -DLIBRW_PLATFORM=D3D9 -DRE3_AUDIO=OAL -DOPENAL_INCLUDE_DIR="$PWD/vendor/openal-soft/include" -DOPENAL_LIBRARY="$PWD/vendor/openal-soft/libs/Win64/OpenAL32.lib" -Dmpg123_INCLUDE_DIR="$PWD/vendor/mpg123/include" -Dmpg123_LIBRARIES="$PWD/vendor/mpg123/lib/Win64/libmpg123-0.lib"
cmake --build build/re3beta --config Release --parallel 4
cmake --install build/re3beta --config Release --prefix artifacts/re3beta-win64-selettore
```

Python 3.10+ reconstructs the bundle for maintainer installs. The release ZIP instead uses the PowerShell/.NET bootstrapper and needs no Python. A complete unmodified re3 data folder is accepted without GTA3.exe; outputs must still match their exact expected size/hash. The original source is read-only. See [installer behavior and issue #3](docs/installer.md).

## Assets and package routing

The manifest describes raw files, verified original-data deltas and archives. Large assets use parts no greater than 48 MiB. Installers reconstruct in staging and verify every output before promotion. Local source packs are excluded from Git and are unnecessary for ordinary installation.

Stable BETA_* IDs are never renumbered. Internal components resolve to their user-facing package. The 0.3.0 additions retain TrainWindowLights at ID 42 and WeaponTextures at ID 43. Package fields are stored under BetaExperience, addon fields under ExtraAddons, and the source path under Game/DataPath. The INI organizer preserves these choices.

The seven new map groups belong to BetaMap. Placement IDs resolve against current model names; shared dictionaries and named collision records retain existing SP:RP work. The native alternate-map visibility path avoids applying retail culling indices to the beta city. Newport’s legacy tower is suppressed only while the E3 beta map owns the same model; the prior skybridge removal is preserved.

Both Liberty sculptures belong to Sculpture. The smaller statue is merged into the original static geometry, retaining the existing large sculpture/building in one LOD0 atomic. Its rasters use private rncsm_ names. Both surfaces contribute to the generated 2,576-triangle COL record. The original-map COL follows Sculpture; the map-local COMNBTM collision uses a BFT1 record switch so Sculpture Off restores the retail record without removing other BetaMap collisions.

Vehicle and Uzi rasters share misc.txd. Four prebuilt misc-00/01/10/11 variants keep VehiclePack and WeaponTextures independent. E3Hud retains icons, pager/portraits, markers, HUD colours and red Wasted/Busted; it does not own world weapon textures.

Claude’s final Blender head export retains the old 15 body geometries, frame matrices and atomic bindings. The image assigned inside the blend, including packed texture-paint edits, is authoritative. The external PNG never overwrites it. Exporter/source hashes invalidate stale exports, the head keeps mirrored UV addressing, and both player/playerp use the new head raster.

Intro owns all numbered loading slots, island splashes and textless E3 startup/main artwork. Missing source loadsc24 aliases source loadsc25. PS2Menu keeps its own extracted menu background and main-menu-only logo. Train window whites, halos and environment lights are one live Extra addon, default Off, requiring beta vehicles.

## Maintainer regeneration

The ordinary game-data install uses only beta-assets/manifest.json and its payloads. Regenerating selected sources additionally requires Pillow, NumPy and Blender for Claude. Run the existing vehicle/character/SP:RP importers first, then the final overrides:

```powershell
python utils/integrate_rnc_map.py
python utils/prepare_claude_head_030.py
python utils/prepare_final_loading.py
python utils/prepare_beta_weapon_textures.py
python utils/prepare_feature_options.py
python utils/complete_liberty_statues.py
python utils/prepare_last_release_fixes.py
python utils/prepare_beta_weapon_textures.py
python utils/integrate_rnc_final_details.py
python utils/fix_intro_wreck_colors.py
```

Local sources are retained under beta-assets/sources; downloads are not repeated for normal builds. The statue override runs after city/feature regeneration so its shared collision template remains current. The Blender source is read without auto-execution and is never saved over by the exporter.

## Verification and release staging

```powershell
python -m unittest discover -s utils -p "test_*.py"
python utils/package_windows_release.py
python utils/package_windows_release.py --archive
```

The native fixture projects under utils test production preference/resource routing, train lighting, Chinatown-door suppression, collision loading and other integrations without launching the game. A native librw reader validates real model loading/cloning/destruction. Windows installer tests run with PrepareOnly and never start re3.exe.

Release staging refuses to replace an existing release directory. Preserve the prior local candidate separately before rebuilding the same version. The ZIP includes default settings, the native bootstrapper, notices, integration reports and SHA256SUMS; it excludes personal INIs, saves, original game files and source work folders. The commit embedded in the final build and release metadata must match the pushed source revision.

[Completion and package audit](docs/release030-completion.md) · [Release notes](docs/RELEASE-v0.3.0.md) · [Publishing](docs/PUBLISHING.md). Gameplay, visual acceptance and controller testing remain with the maintainer.

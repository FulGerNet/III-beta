# Busker Blender performances

Models 85–88 use four authored 3.2-second performance loops, with 129 samples at 40 Hz, exported from the editable Blender files. The guitar soundboard faces forward. Each instrument now has its own licensed solo recording; the animation is not synchronized to the recording's tempo.

The saved sources are under `beta-assets/sources/busker-animation-blends/buskerN/buskerN.blend`. Their packed textures are editable without external image files. The adjacent original DFFs provide the native bind skeleton for export. On 2026-12-07 the external `Buskers_estratti` working folder was removed after verifying the installed assets and preserving all its files in `beta-assets/sources/editor-workspaces-20261207/Buskers_estratti.zip`. That directory also retains the complete Claude head editing workspace and a per-file SHA-256 verification report.

## Runtime

Each DFF retains the original 17-frame hierarchy: one clump root and sixteen pedestrian animation nodes. Sixteen body sequences are loaded from `DATA/RE3BUSKERS_ANIM.DAT`; translated keys subtract the native frame reset position, which AnimBlend adds back.

The instrument is the only atomic attached directly to the clump root in the exported model. `StartPerformance` moves it to a new child frame after pedestrian AnimBlend initialization. This keeps standard walking, hit and death associations compatible with the original traversal order. The instrument track stores a model-space delta, so its bind geometry is exported directly in model space.

The instrument uses the evaluated body's key indices and interpolation fraction. The store/interpolate/restore hooks also keep it aligned when smooth animation rendering is enabled. On interruption it follows its holding bone; pedestrian damage and civilian AI remain active. The instrument frame is owned and destroyed by the pedestrian clump.

## Export and install

From the repository root, using an installed Blender executable:

```powershell
blender -b --python utils/export_busker_blends.py
python utils/test_busker_blend_export.py
cmake --build build/re3beta --config Release --target re3 --parallel 4
python utils/install_busker_blend_export.py
```

To export alternative working copies, append `-- --blends-root <working-directory>` to the Blender command. The default uses the saved repository sources. Outputs are staged in `build/busker-blend-export`. Preserve updated DFFs and `re3buskers_anim.dat` in `beta-assets/sources/busker-animation-blends/exported` when accepting a new revision; `prepare_beta_assets.py` uses them during full regeneration.

The installer updates the four bundle members, their manifest hashes, the animation data, the installed beta archive and the compiled executable in `artifacts/re3beta-win64-selettore`. Other installed archive members are preserved byte for byte. Original installed files are retained in `build/busker-blend-install-backup`; existing backups are never replaced. The source GTA III data folder is untouched.

## Verification

The export is compared against evaluated Blender mesh vertices at seven timestamps for every musician, including instrument motion and loop closure. The initial integrated revision differs by less than one millionth of a model unit at those samples. All four DFFs also pass the same librw parser used by the game. The Windows Release build compiles successfully.

Gameplay testing is left to the user. No visual in-game confirmation is claimed by these checks.

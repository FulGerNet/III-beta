# III Beta — technical notes

> Integrated assets are stored in `beta-assets/`. See [README.md](README.md) for the current installation workflow without external packs. The regeneration section describes the maintainer workflow using local source mods.

Initial experimental integration on hez-gta-re3 `54e32e6b`.

## Starting on Windows

Open `re3.exe` in `artifacts/re3beta-win64-selettore`. On first launch, select the root folder of classic GTA III for PC. The build writes `re3betamod.ini` next to the executable, storing the path as `[Game] DataPath`. Other sections hold beta preferences.

Subsequent launches use that path while the required files remain available. Moving the folder or removing an essential file reopens the selector. Confirmation only updates `DataPath`. The selector suggests `gta3pcdata` or `gta3pc` when it finds either folder above the executable, and reports the first required missing or empty file.

`artifacts/re3beta-win64-selettore` is the current build. The first two Windows builds and the experimental School Bus package are archived in `build/artifacts-archivio`.

## III Beta options

Under **Settings → III Beta Options**, **Player skin** selects **Claude Beta** (default), **Claude Final** or **Claude Alpha**. This is saved to `[Player] Skin` in `re3betamod.ini`. Restart to apply a skin change made during a game. Claude Beta also replaces the first mission's prison model, `playerp`.

The first option is **re3 Beta: On / Off**, saved as `[Beta] Enabled=1/0`. Close and reopen the game to apply it: each session must use a consistent set of missions, model definitions, collisions and archives. Off uses the selected GTA III folder's assets and disables Claude Alpha, School Bus, beta models, street musicians, the B/L3 gesture and Birds' Cheat Menu. Engine menu translations remain available with Beta Off, without Darkel mission text. On restores beta assets and the selected skin. Ordinary user preferences, including density, remain personal settings.

Saves are separated: `userfiles-darkel` for Beta On, `userfiles` for Beta Off. Do not load a Darkel save in classic mode: the two `main.scm` files differ. Off cannot restore original assets already replaced directly in the external GTA III folder.

**re3 Options** comes before **III Beta Options**. Graphics and Display/video retain resolution, aspect ratio, screen mode, VSync, frame limit, antialiasing, brightness, draw distance, subtitles and densities. Engine extensions are under re3 Options; rendering extensions have their own submenu. Ordinary settings and extension settings have separate restore actions.

| re3 option | Meaning |
| --- | --- |
| PS2 alpha test | Reproduces PS2 transparency handling using two drawing passes. Affects transparent edges and overlaps; does not select beta content. |
| Island loading | Keeps only the current island, other islands' collisions, or their buildings too. Higher memory use can reduce island transition pauses. |
| Colour filter | Selects the final color treatment, including simple, normal and mobile variants. |
| Motion blur | Controls trails and blur in the final filter. |
| Light cubes | Enables an alternative rendering of bright world lights. |
| Droplets | Xbox-style screen droplets. |
| Vehicle pipeline | Selects vehicle rendering, including Neo when its assets are available. |
| Neo rim light / lightmaps / road gloss | Model edge lighting, lightmaps and road gloss. |
| Free camera / vehicle camera height | Freer camera movement and vehicle camera height. |
| Extended HUD / HUD position | HUD screen adaptation and PC/PS2-style positioning. |
| Smooth animations | Interpolates animations between simulation updates. |
| Cutscene borders | Cutscene letterboxing. |

**Info and credits** lists pack attributions and acknowledgments. Unverified authors are explicitly marked as such.

- Beta Bobcat by Nikey Laykov; street musicians restored by Voider Dev from Rockstar Games assets; Beta Intro by Jordan15. [Beta Bobcat](https://libertycity.net/files/gta-3/150289-gta-3-beta-bobcat-normal-and-lowered.html) · [Street Musicians from Beta Version](https://libertycity.net/files/gta-3/222554-street-musicians-from-beta-version.html) · [Beta Intro](https://pl.libertycity.net/files/gta-3/170130-beta-intro.html)
- The sculpture readme attributes the work to B_Smiles' project. The Beta Timecycle listing credits Rockstar Games and Filipcreate. [B_Smiles' Workshop](https://gtaforums.com/topic/892452-b_smiles-workshop/page/2/#comment-1070244611) · [Beta Timecycle](https://gamemodding.com/en/gta-3/others/65395-beta-timecycle.html)

## Contents

- Tony uses `betatonyface.png`; both Eightball variants use `betaeightballface.jpg` from `beta-assets/sources/betaeightandtony`. Their cutscene heads are updated while retaining the other textures.
- With Beta On and Claude Beta selected, `playerp` also uses Claude Beta's model and textures. The skin archive contains both slots; Beta Off retains the original assets.
- Both menu GTA logos use `beta-assets/sources/gta3betalogo.png`, preserving transparency and aspect ratio.
- **Burp / middle-finger gesture**: press **B** or **L3** while standing still, on foot and unarmed. It reuses the game's `FUCKU` animation and hand model. Each press triggers one gesture; wait for it to finish before repeating. L3 still operates the vehicle horn. No burp sounds or new pedestrian reactions are added. B and L3 are fixed bindings for this feature.
- In-game HUD and weapon icons from Daser's *PS2 Mod*, including radar, pager and crosshairs.
- Six Darkel missions and their traffic/pedestrian changes from Maru89's *GTA 3 - Beta Cars in Action*. The build uses the pack's blue Police and Enforcer, yellow School Bus in slot 152, Hachura, Beamer, Panto, Luton, Dyablo and Buggys. The pack credits X2X123 for School Bus, qwerty213 for Panto and Luton, Surya386 for Beamer and Hachura, and GTA Beta Version Mod Team for Police and Enforcer.
- Beta Bobcat, Cheetah, Infernus and Taxi from their dedicated packs.
- Novy and Xmags supplement the original zone populations: groups support sixteen entries without removing the eight original entries. Darkel's added entries are also retained.
- Luton (133) and Mr. Wongs (154) are recognized separately. Darkel IDs and `main.scm` are unchanged. The overlap with Vice City's unused RC vehicle IDs, which caused Mr. Wongs to be treated as an RC Baron, is removed.
- Buskers are managed by `src/extras/BetaBuskers.cpp` as actual civilian pedestrians (`CCivilianPed`, models 85–88), with collision, health, damage and AI. Instruments are already part of the original `musicians npcs` hand and pelvis meshes; separate objects do not represent the musicians.
- Bands contain 2–4 people on one sidewalk, spaced 1.9 meters apart. Spawning is atomic: if fewer than two fit, it retries. Crosswalks, uneven ground, obstacles and locations within 70 meters of the three safehouses are excluded. Script-registered safehouse garages are protected with a 45-meter margin. Manual spawning uses the same checks.
- Harmonica, tambourine, bongos and saxophone use articulated AnimBlend cycles reconstructed from the SA pack's poses and the original NPC hierarchies. These are not recovered original clips; the packs contain none. The percussionist sits with stationary bongos and alternating arms; hands holding harmonica and saxophone remain stable. The converter produces `data/re3buskers_pose.dat` and its quality manifest.
- Music comes from `beta-assets/sources/GTA III BUSKERS MOD/Buskers song/buskers.mp3`. Each band loops this positional track at full volume within 12 meters, fading to silence at 65 meters. Volume follows effects settings; menus, cutscenes and replays pause it. No separate instrument stems are supplied. Attacks interrupt the performance and music: pedestrians resume civilian AI and flee, while normal damage, falling and death remain active.
- The distributed initial preset now uses **3.4× traffic and pedestrians**, adjustable from 0.2× to 3.4×. The earlier traffic migration set 3× once for existing installations without `[re3beta] TrafficVersion=1`; later personal changes remain saved. Actual traffic also depends on zone, missions, space and pool limits.
- Newport sculpture restoration with collision.
- Beta timecycle, intro movies and seven promotional loading screens.
- 26 additional DFF vehicle models; seven existing replacements are preserved. See [vehicle-pack.md](docs/vehicle-pack.md) for slots, material corrections and pack credits. No TXD or handling files were supplied.

Darkel requires a new game. Windows saves for Beta On are under `userfiles-darkel` in the selected data folder. New pack strings are in English. Maru89's readme reports possible temporary missing Portland roads and buildings during Darkel missions.

## Regeneration

For the maintainer workflow, install the build and then apply local source assets from the repository root. Asset preparation requires Python with Pillow and NumPy (`py -3 -m pip install Pillow numpy`).

```powershell
cmake --build build/re3beta --config Release --parallel 4
cmake --install build/re3beta --config Release --prefix artifacts/re3beta-win64-selettore
py -3 utils/prepare_beta_assets.py "beta-assets/sources" ../gta3pcdata artifacts/re3beta-win64-selettore
```

The additional vehicle models are read from the bundled assets listed as additions in `beta-assets/vehicle-pack.json`, so regeneration retains them without needing the original external DFF folder. `utils/import_beta_vehicles.py` is the initial import tool and refuses to replace archive members already present.

## Updated menu and controls

F5 opens/closes the integrated CLEO-style menu. Numpad 8/2 moves, 5 confirms, 4/6 decreases/increases values. Backspace returns to the previous page. Top-row numbers do not activate entries.

Caps Lock and the controller look-behind action (R3) on foot keep Claude idle without rotating his body or head; only the view turns. The vehicle spawner keeps vehicles in front of the player on roofs and where the destination has no ground.

**F5 → Pedestrians → Spawn buskers** creates a band of 2–4 NPCs on the nearest clear sidewalk outside safehouse areas, searching up to 160 meters. Confirm with numpad 5. The message reports the actual number created; no new game is required.

Automatic spawning searches at 20–95 meters. Bands are removed when distant and out of sight; after an attack, the same location does not immediately repopulate. Ambient pedestrians are not saved. Generic cleanup and streaming do not delete instances while the busker system manages them.

Normal diagnostics go to `buskers.log` in the selected data folder. The old static-object `-buskertest` mode was removed because it did not represent the animated NPC implementation. No in-game testing has been performed for the current vehicle update; FulGerNet will perform those checks.

## In-game logo

**Settings → III Beta Options → On screen logo** displays `beta-assets/sources/re3beta.png` below the map at the bottom left, preserving transparency and proportions even with the ordinary HUD hidden. Off hides it. Changes are immediate and saved to `[Beta] OnScreenLogo=1/0` in `re3betamod.ini`. The default is now On, matching FulGerNet's current setting. It also works with re3 Beta Off. Labels appear on the left and values on the right to avoid overlap.

Short F5 and numpad presses are retained until the next logical update, without repeating while held.

## III Beta Options cursor

Mouse navigation ignores informational `MENUACTION_LABEL` rows, matching option rendering. The invisible restart reminder no longer offsets selection relative to the cursor.

Busker performances suppress normal idle animations and automatic head movements. Percussion strokes lift the hands above their contact poses with alternating phases; wind instrument hands stay still. Tab retains normal behavior without triggering the added rear view.

## Restored audio, HUD and musicians

**VillageIdiot's GTA 3 Audio Restoration** integrates `a3_ss.wav`, `c1_tex.wav`, `class.wav` and `police.wav` without resampling. These include PS2 Asuka/Catalina dialogue, the restored Double Clef FM track and PS2 police radio. English subtitle `CAT2_D` is merged into the mod text, preserving Darkel strings, menus and other translations. The audio resolver prioritizes packaged WAVs even where the PC table specifies MP3 and uses the same paths for stream duration. Beta Off uses original external data. Credits appear in-game and in `CREDITS.md`; source notices are under `beta-assets/credits/cut audio to restore/`.

The money counter uses dark red `(180, 32, 32)` with Beta On; Beta Off retains the PC color.

Automatic and manual busker spawning require a real wall behind every musician, checked at two heights, with 2.2 meters of clear space in front. The wall normal sets orientation; the band must face the nearest street path. Walls must be within sidewalk reach; parked cars, pedestrians and small objects do not qualify. If fewer than two musicians fit in front of the same wall, the search retries without spawning a partial band. Safehouse exclusions remain active. `buskers.log` records band position and orientation.

Busker DFF frame order is adapted to original pedestrians: re3 clones civilian animation associations by traversal index, so a different order assigned movements to incorrect joints during walking and fleeing. Reflected frames are converted to right-handed bases, transferring reflection into mesh vertices and normals without changing the visible rest pose; engine quaternions cannot represent reflections. Leg reconstruction avoids ambiguous identical UVs: native standing poses for standing musicians, open thighs and relaxed knees for the percussionist. Both original bongos remain in the `Smid` mesh between the legs, below the hands. Performances use a 0.8-second cycle and wider alternating percussion strokes; these remain reconstructed animations.

The percussionist's leg bend is recovered from the SA mod's seated reference: raised knees, downward shins and feet near the body. Right-leg UVs differ in the reference; its bend is reconstructed from the left leg in the rig's anatomical coordinates. The former legs-stretched-forward pose is removed. The other three musicians are unchanged.

## Beta names and updated menus

With Beta On, beta vehicle names are applied to GXT keys in every language, including vehicle entry labels. Alternate names include Cop Car, Hum Vee, Ice Creamer, PHUQ-2 and U-Jerk Truck. Beta Off retains retail names. The invisible RB_RST row, previously selectable by controller between re3 Beta and On screen logo, is removed. The old `re3betaedition.png` logo is removed; `gta3betalogo.png` is the menu logo and `re3beta.png` appears below the radar.

## Initial preferences

`gamefiles/re3-defaults.ini` captures the current development setup without a personal game path or saves. On first load without a readable `re3.ini`, the engine loads this distributed preset; subsequent preference writes still target the user's `re3.ini`. On Windows the preset is resolved next to the executable regardless of the selected data directory, including Beta Off. Existing preference files take precedence. Controller bindings are included. Restore-menu actions keep their existing engine defaults.

## Native first-person view and ambient passengers

See [native-mods.md](docs/native-mods.md) for FirstPersonIII (GeniusZ) and III Passengers (Fire_Head), controls, source acknowledgments and adaptation limits. Both are implemented in the engine; their original 32-bit ASIs are not loaded. The first-person animation assets are included in the bundle. Select first person with the normal camera-change binding (controller Back). FOV and head bob settings are under III Beta Options → First person view. Ambient passengers are generated with Beta On.

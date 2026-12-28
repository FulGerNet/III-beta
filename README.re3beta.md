# Beta III v0.2.0 — technical notes

> Integrated assets are stored in `beta-assets/`. See [README.md](README.md) for the current installation workflow without external packs. The regeneration section describes the maintainer workflow using local source mods.

Initial experimental integration on hez-gta-re3 `54e32e6b`. Updated through `5f84f8d3` on 2026-12-28; see [upstream integration notes](docs/upstream-integration.md).

## Starting on Windows

Open `re3.exe` in `artifacts/re3beta-win64-selettore`. On first launch, select the root folder of classic GTA III for PC. The build writes `re3betamod.ini` next to the executable, storing the path as `[Game] DataPath`. Other sections hold beta preferences.

Subsequent launches use that path while the required files remain available. Moving the folder or removing an essential file reopens the selector. Confirmation only updates `DataPath`. The selector suggests `gta3pcdata` or `gta3pc` when it finds either folder above the executable, and reports the first required missing or empty file.

`artifacts/re3beta-win64-selettore` is the current build. The first two Windows builds and the experimental School Bus package are archived in `build/artifacts-archivio`.

## Beta III options

The authoritative package and configuration guide for the next release is [beta-options.md](docs/beta-options.md). It supersedes historical PS2 HUD labels and INI sections below. Every switch owns a complete package of related components.

Under **Settings → Beta III Options**, **Player skin** selects **Claude Beta** (default), **Claude Final** or **Claude Alpha**. This is saved to `[Player] Skin` in `re3betamod.ini`. Restart to apply a skin change made during a game. Claude Beta also replaces the first mission's prison model, `playerp`.

The first option is **Beta III: On / Off**, saved as `[Beta] Enabled=1/0`. Close and reopen the game to apply it: each session must use a consistent set of missions, model definitions, collisions and archives. Off uses the selected GTA III folder's assets and disables Claude Alpha, School Bus, beta models, street musicians, the B/L3 gesture and Birds' Cheat Menu. Engine menu translations remain available with Beta Off, without Darkel mission text. On restores beta assets and the selected skin. Ordinary user preferences, including density, remain personal settings.

Saves are separated: `userfiles-darkel` for Beta On, `userfiles` for Beta Off. Do not load a Darkel save in classic mode: the two `main.scm` files differ. Off cannot restore original assets already replaced directly in the external GTA III folder.

**re3 Options** comes before **Beta III Options**. Graphics and Display/video retain resolution, aspect ratio, screen mode, VSync, frame limit, antialiasing, brightness, draw distance, subtitles and densities. Engine extensions are under re3 Options; rendering extensions have their own submenu. Ordinary settings and extension settings have separate restore actions.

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

- Restored road crimes: red-light running (dispatch 9), speeding above 80 km/h for two seconds (48), and three significant vehicle/object impacts in ten seconds (29). Each offence grants at least one wanted star and queues its original radio sample. Silent's Destroyable Airtrain is integrated natively with its 15m rocket radius and credits. These features require Beta On; see [detection rules and verification](docs/restored-road-crimes.md). LCS retarget version 4 also corrects the arm surface and elbow/hand offsets left in the original T-pose.
- Tony uses `betatonyface.png`; both Eightball variants use `betaeightballface.jpg` from `beta-assets/sources/betaeightandtony`. Their cutscene heads are updated while retaining the other textures.
- With Beta On and Claude Beta selected, `playerp` also uses Claude Beta's model and textures. The skin archive contains both slots; Beta Off retains the original assets.
- Both menu GTA logos use `gta3betalogo_real.png` on 2048x1024 transparent textures, preserving aspect ratio.
- **Burp / middle-finger gesture**: press **B** or **L3** while standing still, on foot and unarmed. It reuses the game's `FUCKU` animation and hand model. Each press triggers one gesture; wait for it to finish before repeating. L3 still operates the vehicle horn. No burp sounds or new pedestrian reactions are added. B and L3 are fixed bindings for this feature.
- The HUD uses the supplied weapon icons and retains the radar, pager and crosshairs from Daser's *PS2 Mod*.
- Six Darkel missions and their traffic/pedestrian changes from Maru89's *GTA 3 - Beta Cars in Action*. The build uses the pack's blue Police and Enforcer, yellow School Bus in slot 152, Hachura, Beamer, Panto, Luton, Dyablo and Buggys. The pack credits X2X123 for School Bus, qwerty213 for Panto and Luton, Surya386 for Beamer and Hachura, and GTA Beta Version Mod Team for Police and Enforcer.
- Beta Bobcat, Cheetah, Infernus and Taxi from their dedicated packs.
- Novy and Xmags supplement the original zone populations: groups support sixteen entries without removing the eight original entries. Darkel's added entries are also retained.
- Luton (133) and Mr. Wongs (154) are recognized separately. Darkel IDs and `main.scm` are unchanged. The overlap with Vice City's unused RC vehicle IDs, which caused Mr. Wongs to be treated as an RC Baron, is removed.
- Buskers are managed by `src/extras/BetaBuskers.cpp` as actual civilian pedestrians (`CCivilianPed`, models 85–88), with collision, health, damage and AI. The authored instruments are separate atomics within each pedestrian clump; their runtime frames are created after AnimBlend initialization, preserving the original 16-node locomotion mapping.
- Each spawn creates one solo musician, randomly selected from four variants. Both automatic and manual spawning use the same wall-backed sidewalk checks. Crosswalks, uneven ground, obstacles and locations within 70 meters of the three safehouses are excluded; script-registered safehouse garages retain their 45-meter margin. A lone performer continues playing until interrupted or removed by the ordinary distance rules.
- The four musicians use the edited Blender performances: lower mouth contact and accented lateral shifts for the flute, a forward-facing guitar with strumming and upper-body rhythm, alternating palm contact on stationary bongos, and lower saxophone placement with jazz sway. The 3.2-second cycles are sampled into `data/re3buskers_anim.dat`; instruments follow the same animation phase and render interpolation as the body. `data/re3buskers_pose.dat` retains the placement heights and bone names. These are authored adaptations, not recovered original clips. See [Blender export and installation](docs/busker-blender-animations.md).
- Each musician loops its own solo recording: Latin quena flute (CarlosCarty, CC BY 4.0), charango (luis_audp, CC0), bongos (MarleneAyni, CC0), or saxophone (MonahanMusic, CC BY 4.0). Prepared mono MP3 loops are `audio/re3beta/busker_{flute,charango,bongos,sax}.mp3`; source links, licenses and adaptations ship under `credits/Busker solo audio`. Full volume within 12 meters fades to silence at 65 meters. Volume follows effects settings; menus, cutscenes and replays pause playback. Attacks interrupt performance and music while civilian AI and damage remain active.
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

**F5 → Spawner → Street musician** creates one NPC on the nearest clear sidewalk outside safehouse areas, searching up to 160 meters. Confirm with numpad 5; no new game is required. **Spawner → Pedestrians** separates the spawn catalogs into **Peds** (ordinary population), **Story** (story characters and Claude) and **Extra** (additional pedestrian models).

Automatic spawning searches at 20–95 meters. Solo musicians are removed when distant and out of sight; after an attack, the same location does not immediately repopulate. Ambient pedestrians are not saved. Generic cleanup and streaming do not delete instances while the busker system manages them.

Normal diagnostics go to `buskers.log` in the selected data folder. The old static-object `-buskertest` mode was removed because it did not represent the animated NPC implementation. No in-game testing has been performed for the current vehicle update; FulGerNet will perform those checks.

## In-game logo

**Settings → Beta III Options → On screen logo** displays `betaIII.png` below the map at the bottom left, preserving transparency and proportions even with the ordinary HUD hidden. Off hides it. Changes are immediate and saved to `[Beta] OnScreenLogo=1/0` in `re3betamod.ini`. The default is now On, matching FulGerNet's current setting. It also works with Beta III Off. Labels appear on the left and values on the right to avoid overlap.

Short F5 and numpad presses are retained until the next logical update, without repeating while held.

## Beta III Options cursor

Mouse navigation ignores informational `MENUACTION_LABEL` rows, matching option rendering. The invisible restart reminder no longer offsets selection relative to the cursor.

Busker performances suppress normal idle animations and automatic head movements. Percussion strokes lift the hands above their contact poses with alternating phases; wind instrument hands stay still. Tab retains normal behavior without triggering the added rear view.

## Restored audio, HUD and musicians

**VillageIdiot's GTA 3 Audio Restoration** integrates `a3_ss.wav`, `c1_tex.wav`, `class.wav` and `police.wav` without resampling. These include PS2 Asuka/Catalina dialogue, the restored Double Clef FM track and PS2 police radio. English subtitle `CAT2_D` is merged into the mod text, preserving Darkel strings, menus and other translations. The audio resolver prioritizes packaged WAVs even where the PC table specifies MP3 and uses the same paths for stream duration. Beta Off uses original external data. Credits appear in-game and in `CREDITS.md`; source notices are under `beta-assets/credits/cut audio to restore/`.

The money counter uses dark red `(180, 32, 32)` with Beta On; Beta Off retains the PC color.

Automatic and manual busker spawning require a real wall behind every musician, checked at two heights, with 2.2 meters of clear space in front. The wall normal sets orientation; the band must face the nearest street path. Walls must be within sidewalk reach; parked cars, pedestrians and small objects do not qualify. If fewer than two musicians fit in front of the same wall, the search retries without spawning a partial band. Safehouse exclusions remain active. `buskers.log` records band position and orientation.

Busker DFF frame order is adapted to original pedestrians: re3 clones civilian animation associations by traversal index, so a different order assigned movements to incorrect joints during walking and fleeing. Reflected frames are converted to right-handed bases, transferring reflection into mesh vertices and normals without changing the visible rest pose; engine quaternions cannot represent reflections. Leg reconstruction avoids ambiguous identical UVs: native standing poses for standing musicians, open thighs and relaxed knees for the percussionist. Both original bongos remain in the `Smid` mesh between the legs, below the hands. Performances use a 0.8-second cycle and wider alternating percussion strokes; these remain reconstructed animations.

The percussionist's leg bend is recovered from the SA mod's seated reference: raised knees, downward shins and feet near the body. Right-leg UVs differ in the reference; its bend is reconstructed from the left leg in the rig's anatomical coordinates. The former legs-stretched-forward pose is removed. The other three musicians are unchanged.

## Beta names and updated menus

With Beta On, beta vehicle names are applied to GXT keys in every language, including vehicle entry labels. Alternate names include Cop Car, Hum Vee, Ice Creamer, PHUQ-2 and U-Jerk Truck. Beta Off retains retail names. The invisible RB_RST row, previously selectable by controller between Beta III and On screen logo, is removed. `gta3betalogo_real.png` is the menu logo and `betaIII.png` appears below the radar.

## Initial preferences

Graphics settings include **Show HUD: On / Off**, default On. The choice is saved as `[Graphics] ShowHUD` in `re3.ini`; restoring graphics defaults enables it again. Off hides the HUD, its messages and the on-screen beta logo.

`gamefiles/re3-defaults.ini` captures the current development setup without a personal game path or saves. On first load without a readable `re3.ini`, the engine loads this distributed preset; subsequent preference writes still target the user's `re3.ini`. On Windows the preset is resolved next to the executable regardless of the selected data directory, including Beta Off. Existing preference files take precedence. Controller bindings are included. Restore-menu actions keep their existing engine defaults.

## Native first-person view and ambient passengers

See [native-mods.md](docs/native-mods.md) for FirstPersonIII (GeniusZ) and III Passengers (Fire_Head), controls, source acknowledgments and adaptation limits. Both are implemented in the engine; their original 32-bit ASIs are not loaded. The first-person animation assets are included in the bundle. Select first person with the normal camera-change binding (controller Back). FOV and head bob settings are under Beta III Options → First person view. Ambient passengers are generated with Beta On.


## Graphic style

Settings > Beta III Options > **Graphic style** switches immediately between **Modern (RE3)** (default) and **Classic (PS2)**. The selection is saved as `[Beta] GraphicStyle=Modern/Classic` in `re3betamod.ini`, independently of Beta On/Off. Missing or unknown values use Modern.

Modern retains the user's current re3 settings. Classic reconstructs a beta/PS2-inspired presentation using the reference screenshots: a 640x480 downsample of the complete game frame (including HUD), point upscaling into a centered 4:3 image with black borders, the normal colour filter with faint trails, cooler/darker ambient lighting, a cyan daylight sky and closer fog (far clip capped at 650). Weather, time of day and mission-specific camera effects remain active. This is a reconstruction, not recovered PS2 rendering code. The monitor resolution stays unchanged; the lower resolution is applied to the presented image, rather than reducing geometry rendering cost. Menus retain their normal resolution and mouse coordinates.

Classic overrides are applied only while rendering and updating the current lighting; they never overwrite Modern preferences in `re3.ini`. Returning to Modern restores those preferences. The beta weapon ammunition text is lowered by seven HUD units; Beta Off keeps its previous position.

Release compilation and bundled GXT integrity were checked. In-game visual verification is left to FulGerNet as requested; check the ammunition bar, the 4:3 proportions, day/night and rain, switching back to Modern, and persistence after restarting.

## Modern Beta III mod menu

F5 opens the reorganized menu. The header now scrolls **Enjoy Beta III - have fun in Liberty City!** with a red/blue police-light flash and layered text glow. Birds remains credited as the source of the original cheat menu.

The main menu contains Player, Vehicle workshop, Weapons, Spawner, Time and weather, World and missions, Pedestrian behaviour, Teleports, and Fun and extras. Character wardrobe and Save game are under Player. Vehicle workshop contains modifications to the current vehicle; creation is under Spawner. Common toggles show their current ON/OFF state, and time, weather, speed, densities and wanted level show current values. Density adjustments use the same 0.2-3.4 range as Settings and are saved.

**Spawner > Vehicles / Pedestrians / Props** opens an alphabetical catalog and immediately requests the selected model for a 3D preview in front of the player. Streaming is asynchronous, so an uncached model briefly shows a loading message. Vehicles use their localized beta display names. Catalogs include streamed cars and boats, regular pedestrian models (excluding player/mission special slots), and dynamic object definitions; map buildings, roads and LODs are excluded. Pedestrians are spawned as ordinary male/female civilians with the selected appearance. Street musicians retain the existing wall/sidewalk-aware band spawner under the same Spawner section.

Use numpad **8/2** to browse; **4/6** jumps eight catalog entries; **5** creates the selected model at the preview position. Outside catalogs, 4/6 adjusts values and 5 activates an action. Backspace returns and F5 closes. While open, D-pad navigates, Cross/A selects and Circle/B returns. Holding a controller confirm button does not repeat the action. The menu displays ten ordinary rows or eight catalog rows, a position counter, scrollbar for long catalogs and a context/status footer.

Previews are cloned render instances with model references; they never enter world sectors, entity pools, AI, collision or save files. They are destroyed on selection/category change, close, pause, cutscene, death, restart and shutdown. Skinned matrices, model transforms and vehicle alpha components are handled in the 3D pass. Spawning checks pool capacity and occupied space. Pedestrians and props require ground; vehicle placement retains the player's elevation if no ground is found ahead, including rooftops. Boats use the water level where available.

The menu tracks at most 32 active spawns using engine entity references. **Remove my spawned entities** removes only those tracked entities, keeping occupied vehicles. Engine deletions clear the corresponding tracking slots; temporary props expire after five minutes or when far away. Bands remain managed by the existing busker system.

The controls captured from the maintainer setup were captured into the distributed defaults (Controller and Bindings only), including Vibration=0, Setup=0 and Method=1. New installations and **Restore defaults** on the controls page use this preset; existing personal `re3.ini` files retain precedence. Other preference categories are preserved.

Release compilation and control-preset consistency are checked without launching the game. Visual and gameplay testing remains with FulGerNet as requested: header animation, all three preview catalogs, creation/cleanup, pause/close/restart, keypad/controller navigation and restoring controls.

## Pedestrian Spawner

The Spawner includes regular pedestrians and complete mission/cutscene character bodies discovered in the installed archives. Detached heads and non-pedestrian props are excluded. Story characters use dedicated model slots rather than the four slots used by mission scripts. Preview loading is protected independently of wanted-level and mission requests, including the FBI agent.

## Multiplayer maps, noclip and controller shortcuts

**Multiplayer** in the main/pause menu opens five restored maps as singleplayer exploration sessions. **F6 / Back+A** toggles noclip on foot; **F5 / Back+B** opens/closes the mod menu. Noclip uses WASD / left stick, E-Q / RB-LB vertically and Shift / RT for speed. See [multiplayer-maps.md](docs/multiplayer-maps.md) for map selection, credits, packaging and controls. In-game verification is left to FulGerNet.

## Remaster (Custom), LCS pedestrians and story-load transition

The LCS skeletons now use native animation traversal order and a distinct non-animated root, fixing the pack's incorrect leg animations. **Traffic enhanced** adds optional dense district/time-based traffic. Claude Beta's `Shead` is also used for the separate cutscene head when that skin is actually loaded. See [traffic-lcs-claude.md](docs/traffic-lcs-claude.md) for behavior, limits, extraction and validation.

Beta III Options > Graphic style now cycles through Modern (RE3), Classic (PS2) and **Remaster (Custom)**. Remaster adds a dedicated pre-HUD shader with highlight bloom, local sharpening, saturation and a soft contrast curve; it disables frame trails, increases direct/ambient separation and ground-light brightness, extends the weather-dependent far clip, and enables the Neo lightmap, gloss and pedestrian rim-light passes. Dynamic vehicle environment reflections use a 512×512 target instead of the default 128×128. A dedicated road shader adds sun highlights and environment reflections that grow with `CWeather::WetRoads`, retaining the original asphalt texture as a surface mask. Weather, missions and day/night lighting remain active. This is a custom rendering mode for the existing assets, not a replacement of every texture/mesh, ray tracing or a physically based renderer. Modern settings remain saved independently; `[Beta] GraphicStyle=Remaster` selects this mode.

**LCS peds addon: On / Off** is Off by default (`[Beta] LCSPedsAddon=0`). All **128** supplied variants from **lcs_peds_by_ForeverL** are registered with new IDs **5200–5327**, independent DFF/TXD names and a separate `models/lcspeds/lcs.img` archive. ForeverL is credited in the in-game credits and `credits/LCS Peds/README.txt`. No GTA III pedestrian is replaced. When enabled, approximately 30% of civilian model choices use a loaded addon model; the original population still appears. The normal pedestrian path/placement logic supplies positions. Eight addon models are streamed at a time and rotated through the pack, with asynchronous requests instead of a blocking load. Supplied gang, emergency and story-character appearances are additional wandering civilians, preserving existing gang, police and mission logic. Off stops addon spawning and releases the residency requests; pedestrians already present leave through normal population cleanup. Definitions remain registered while Off to keep model IDs stable. The option also works with Beta III disabled, and is suspended in multiplayer-map exploration.

Loading a story save from an arena now rebuilds the static city in the common restart path, before any saved collision/island/path data is applied. Full shutdown drains streaming while the old model/TXD stores are valid. Rebuilding for a load skips starting the introductory script, and a successful save load resolves collisions and streams the final restored camera scene again. `utils/session-tests` compiles the production restart function with engine stubs and checks all five arenas, repeated story loads and ordinary restarts. This is an offline lifecycle test, not an in-game reproduction.

Validation: Windows x64 Release build; all three added HLSL shaders compile; 128 native pedestrian skeletons pass the production catalog validator; LCS hashes, IDs, IDEs and archive roundtrip pass; existing multiplayer-map and bundle tests pass. Visual quality, performance and the reported map transition still require in-game confirmation.


## Mod package options

Beta III Options has four choices: Beta III On/Off, Beta experience, Extra addons and Info and credits. The ordinary Back row is retained. The main-menu Multiplayer link opens the map-selection screen. Page IDs must match the positional order in `MenuScreensCustom.cpp`; `test_menu_ids_match_array_positions_and_all_links` guards this relationship.

`BetaFeatures.h` keeps stable internal component IDs for installed BFT1 templates, and `RE3_BETA_PACKAGES` defines 20 user-facing packages. Player skin, Graphic style and On screen logo retain their first three positions. Packages follow in gameplay, vehicles/characters, audio, presentation, exploration/tools and small cosmetic order. Darkel includes School Bus, Panto/Luton, Beamer/Hachura, Police/Enforcer, Dyablo, Buggys and its pedestrians. The separate beta vehicle package includes its models, compatible textures and beta names. Beta characters groups Toni, 8-Ball, Maria, Luigi and the police texture. PS2 HUD owns HUD, radar and red money. Beta landmarks groups Newport towers and the Face of Liberty sculpture; Beta intro groups the intro and loading screens. Noclip and the middle finger gesture now have independent switches, separate from multiplayer maps and traffic crimes respectively. Traffic crimes retains pedestrian police reports.

Preferences are stored under `[BetaPackages]`, with migration from the old owning feature's setting. Old per-component settings cannot leave half a package enabled. Beta experience packages default On; the independent GTA 3D Map and Peds addons default On, including when the shipped preset is missing. Existing personal selections take precedence. LCS Peds and Passengers default Off and are gated by the master Beta III setting. Master Off also gates the density enhancements, logo and custom graphics style, while preserving all selected values. Package and master changes require a process restart.

`prepare_feature_options.py` supplies verified manifest resources, menu labels in every language and archive-member routing. Shared data use BFT1 templates with per-component On/Off spans; each component resolves to its package at runtime. Both installers reconstruct these through the standard manifest. PS2 ped.ifp contains 236 clips, covers all PC clip names and is reconstructed unchanged. Text dictionaries support 512 KiB. Native Windows regression tests exercise production option/resource code; Python tests cover positional menu routing, exact data reconstruction, mixed data, labels and animations. In-game verification is left to FulGerNet.


## Distributed user preset

`gamefiles/re3-defaults.ini` captures the current re3 settings. `gamefiles/beta-defaults.ini` supplies all 20 Beta experience package values and the two GTA 3D addon defaults explicitly, without the personal Game/DataPath. Beta preference readers use the shipped defaults as a per-key fallback and preserve existing personal values. Both files are copied by the existing gamefiles packaging step.


## GTA 3D and character integration

GTA 3D Map (feature 36) replaces Portland while retaining the original Staunton and Shoreside IDE/IPL files and geometry. Shared donor texture dictionaries may supply beta textures globally. Other-island DFFs and donor-only radar tiles are excluded from the overlay archive; water, train routes and full-world radar use the base game. Combined placements use 5,313 building slots, 2,261 dummy slots and 1,216 road-object slots. Road capacity is 1,536; cullzone.dat serialization still reads/writes exactly the original 1,214 road-pointer entries, preserving retail cache compatibility. Retail visibility indices remain disabled for the changed city.

GTA 3D Peds (feature 37) replaces 78 ordinary retail slots by model name and keeps their IDs and behavior. Player appearance and story actors are separate. Beta Maria and Luigi (feature 39) is by rebeldavid2010 and has one switch in Beta experience; its two rigid skeletons are normalized for native re3 traversal. Its later archive supplies the named mission models. Luigi's referenced retail kenjii128 texture is reconstructed using a verified base-game delta. Cutscene heads clone the selected character's actual Shead atomic and materials. Claude Beta's playerh head is cloned only while Claude Beta is active, so the edited head and its new texture follow that selection in cutscenes.

Save profiles now depend only on Darkel (footer bit 2). The map bit in older footers is ignored; loading a save changes Darkel but preserves the user's map switch. The two save destinations are userfiles and userfiles-darkel; old GTA 3D folders remain discoverable for existing files. UI type text is removed and a red C marks non-Darkel saves. A different path-graph bitset length is rejected rather than reading flags for the wrong map's nodes. The current save-list renderer resolves indices from SaveSlot IDs rather than row positions, including the All saved games row.

Red 3D arrows (feature 38) is in Beta experience. The empty RB_RST label row has been removed. The supplied radar_save.png replaces only radar_save inside the PS2 HUD dictionary and follows the PS2 package switch.

GTA 3D Map retains the classic hidden package model and its original texture. Only this collectible uses a private retail texture dictionary; the other GTA 3D pickups retain their appearance.

## v0.2.0 presentation and release

The supplied loadsc0/mainsc1/mainsc2 and mainmenu24 images belong to the existing Intro/loading-screen package. Menu dictionary variants keep that switch independent of PS2 HUD/logo ownership. The multiplayer-map selection page uses multiplayer24, with correct custom-page transition sprites. The Windows executable includes the replacement icon and product version 0.2.0. See [release details](docs/RELEASE-v0.2.0.md) for all changes, installation and verification scope.

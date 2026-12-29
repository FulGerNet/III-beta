<p align="center">
  <img src="beta3hdlogo.png" alt="Beta III" width="320">
</p>

# Beta III v0.2.0 — Vehicle Expansion & Stability Update

**Liberty City, reimagined through the content and atmosphere of early GTA III builds.**

Beta III, previously known as **re3beta / re3 Beta Edition**, is an experimental fan project that brings missions, vehicles, characters and visual details inspired by the development of Grand Theft Auto III to re3. It combines work by several modders and adapts it to the engine, with dedicated options and a separate classic mode.

The project is maintained by **FulGerNet** and is based on [Hezkore's hez-gta-re3 fork](https://github.com/Hezkore/hez-gta-re3), starting from integration base `54e32e6b` and updated through upstream `5f84f8d3` (2026-12-28). This is not a recovered official beta: it includes community restorations, reconstructions and original adaptations. The original game and assets belong to their respective owners.

[Repository](https://github.com/FulGerNet/III-beta) · [Releases](https://github.com/FulGerNet/III-beta/releases) · [Issues](https://github.com/FulGerNet/III-beta/issues) · [Full credits](CREDITS.md)

## Preparing v0.3.0

Latest Hezkore engine changes, corrected PS2 menu proportions and text columns, a main-menu-only Beta III logo, slow automatic two-column credits, and the SP:RP beta model/texture collection under the existing package options. Special thanks to SP:RP Team, tecvalkyrie, AlexMoreau888 and rebeldavid2010.

The misplaced stadium tree is removed. Campus roads gain definitions, path nodes and collisions; model dictionaries retain shared textures. Existing musician animation rigs/instruments and Luigi facial weights are preserved. See [SP:RP integration](docs/sprp-integration.md) for all variant choices, material repairs and collection runtime limitations. [Maintainer gameplay checks remain pending](docs/RELEASE-v0.3.0.md); this preparation does not publish a release.

## What's new in v0.2.0

- **GTA 3D Map and Peds**, enabled by default with independent switches: early Portland geography and 78 pedestrian replacements retain retail IDs and behavior. Staunton/Shoreside layouts, full-world radar, water and train routes remain original. Claude Alpha uses the donor outfit; player selection stays independent. The three Newport skybridges remain removed with GTA 3D Map active, and hidden packages use their classic model and texture.
- **Character updates**: revised Claude Beta head and texture, including its prison model and cutscene head; Beta Maria and Luigi form one package, with native skeleton/material corrections and their own mission archive. The save/map loader has larger path/road capacity, compatible retail visibility-cache serialization, and protection for saved cranes absent from the current city.
- **Solo street musicians**: one randomly selected musician at a clear wall-backed sidewalk pitch, away from safehouses. Four editable Blender performances animate flute, guitar, bongos and saxophone, including the instruments. Each now plays its own freely licensed solo loop: Latin quena and saxophone under CC BY 4.0, charango and bongos under CC0. Source links, authors and adaptations ship in `credits/Busker solo audio`; the former shared music track is removed. Music pauses with menus/cutscenes/replays and stops on interruption.
- **Controls and HUD**: holding Caps Lock/R3 restores Claude's rear-looking head/body behavior. When the dedicated B/L3 gesture is enabled, Claude no longer gives the finger automatically. Weapon icons are slightly darker orange; the raised, smaller ammo text matches their visible yellow-orange and has a black shadow. The PS2 save icon artwork is restored.
- **Presentation**: new `loadsc0`, `mainsc1` and `mainsc2` artwork belongs to the existing intro/loading-screen package. Backgrounds and PS2 HUD artwork remain independent, with original assets restored when their package is disabled. A new transparent 2048×1024 menu-logo texture replaces the old logo source. The multiplayer map selector uses `multiplayer24`, including during menu transitions. The original `mainmenu24` background is restored. The executable has a new multi-size icon and v0.2.0 Windows metadata.
- **Menus and saves**: pedestrian spawning has separate Peds, Story and Extra catalogs; red 3D mission arrows have their own switch. Save selection can browse the existing classic/Darkel and legacy GTA 3D save folders, marks classic saves with a red **C**, and restores the save's mission-script profile while keeping the selected map. New saves use the classic or Darkel directory; existing profile folders remain readable. Mod switches stay grouped into complete packages, with GTA 3D addons defaulting On.
- **Distribution and tools**: the Windows ZIP includes the PowerShell/.NET asset installer, a clean default preset, source/asset notices and file hashes. New preparation and regression tools cover GTA 3D assets, character integration, busker export/audio, save profiles, cranes and artwork routing. Working-source backups remain local under `beta-assets/sources`; personal settings, saves and original game data are excluded from the release.

This remains an experimental build. The maintainer has approved the in-game tests of this update; automated checks additionally cover code and asset reconstruction. See [technical notes](README.re3beta.md), [credits](CREDITS.md) and [release details](docs/RELEASE-v0.2.0.md).

## Latest approved update

- BetaCarsInActionWIP adds Stinger/Shark, Sentinel, Mule, Banshee/Rumbler and the default bonus Stallion through the existing Beta vehicles switch. Existing beta models are preserved; Predator and Rhino receive their missing textures. Credits include adv_enture1995 and rebeldavid2010 without duplicate entries. Matching collision and handling data are applied only to the new replacements; shared handling remains protected. [Integration details](docs/vehicle-pack.md).
- Beta Rhino entry now treats absent door frames as missing components and guards direct door animation calls, preventing access through the missing right-hand hatch node. The beta model is preserved.
- Bridge fixes preserve map entity ordering and reject incompatible saved building swaps. Busker instruments are hidden whenever their performance animation stops. The original main-menu background is restored.

## Included content

- **Traffic enhanced / Pedestrians enhanced**: optional dense district/time-based traffic and crowds, each automatically maximizing its re3 density slider. LCS models use corrected weighted skin bindings; Claude Beta supplies the separate cutscene head. Beta On removes the three Newport tower skybridges, and Enhancements is organized under re3 Options. [Details](docs/traffic-lcs-claude.md).

- **Remaster (Custom)** graphic style: dedicated bloom/colour/sharpening shader, enhanced lighting, 512×512 vehicle environment reflections and weather-dependent wet-asphalt reflections. Select it in Beta III Options; Classic (PS2) and Modern (RE3) remain available.
- **LCS peds addon**, Off by default: all 128 supplied appearances from **ForeverL**'s *lcs_peds_by_ForeverL* pack, using additional IDs and a separate archive. Original GTA III pedestrians remain in the population.

- **Restored multiplayer maps**: five selectable maps for singleplayer exploration, converted to PC by Zmey20009. **F6 / Back+A** toggles noclip; **F5 / Back+B** opens the mod menu. [Controls and credits](docs/multiplayer-maps.md).

- **Six Darkel missions** from *GTA 3 - Beta Cars in Action*, with changes to traffic, pedestrians and parked vehicles.
- **Beta and reconstructed vehicles**: School Bus, Hachura, Beamer, Panto, Luton, Dyablo, Buggys, Police and Enforcer, plus Bobcat, Cheetah, Infernus and Taxi from dedicated packs.
- **26 additional vehicle models** from the supplied *Vehicles.dff Files* pack, covering cars, utility and emergency vehicles, buses, a boat, helicopter, plane and subway train. Seven existing replacements are preserved. Derrick Keno's texture reconstructions supply 49 previously unresolved names. See the [vehicle integration notes](docs/vehicle-pack.md) before testing.
- **Claude Beta** by default, with **Claude Alpha** and Claude Final available as alternatives. Claude Beta also replaces the prison outfit in the first mission.
- **Street musicians**: one solo musician at a time, randomly selected from four variants, in front of a wall facing the street. Authored animations, positional music and normal civilian reactions remain active; automatic spawning and the F5 menu both create one performer.
- **VillageIdiot's GTA 3 Audio Restoration**: PS2 Asuka and Catalina dialogue, a restored Double Clef FM track and police radio from the supplied pack; the English subtitle is merged into the existing text.
- **GTA 3 Beta Radios (Lite)** by **Pedro Alvarez / Pedro1601 / PedroAlvarez1601**: Head Radio and Lips 106, copied without resampling or re-encoding and active with Beta On.
- **PS2 HUD and icons**, a red money counter in beta mode, the Newport sculpture with collision, a beta timecycle, intro movies and seven promotional loading screens.
- **Native FirstPersonIII adaptation by GeniusZ**: on-foot and vehicle views, mouse/controller look, custom weapon animation assets and native settings; select the view through the normal camera cycle (keyboard camera binding or controller Back), retaining the selected first-person view across vehicle entry and exit. [Details and limits](docs/native-mods.md).
- **Ambient traffic passengers**, a native adaptation inspired by Fire_Head's III Passengers, optional in **Extra addons**, Off by default.
- **Beta III Options**: a scrollable **Beta experience** submenu with complete mod-package switches (all On by default), **PS2 animations**, and **Extra addons** with Passengers and LCS peds (both On by default).
- **Beta vehicle names** in every language with Beta On, and beta faces for Tony and both Eightball variants, including their cutscene heads.
- **A menu inspired by Birds' Cleo Cheat Menu**, integrated into the engine, and a middle-finger gesture on B/L3.
- Improvements inherited from re3 and Hezkore's fork: widescreen and controller support, rendering options, interpolated animations and various fixes.

The integration's reference configuration is **Windows x64, Direct3D 9 and OpenAL**. The upstream engine supports other platforms; this does not mean Beta III has been verified on all of them.

## Requirements and installation

You need your own copy of **classic Grand Theft Auto III for PC**, with the complete original game data. The Definitive Edition is not the intended version. The mods used by Beta III are included in `beta-assets/`, already adapted for the integration. Files that also contain original game content are reconstructed from your own copy rather than distributing those original portions as complete files.

When a Beta III release is available:

1. Extract the package into a dedicated writable folder.
2. Launch `re3.exe` and select the root folder of your classic GTA III installation.
3. Start a **new game** for the Darkel missions.

The selector saves the path in `re3betamod.ini`, next to the executable, under `[Game] DataPath`. If the path becomes invalid, it asks again. Do not use Hezkore's releases as Beta III packages: those are builds of the upstream project.

In the local development setup, the current package is in `artifacts/re3beta-win64-selettore`; this generated folder is not included in the repository.

## Modes, settings and saves

Open **Settings → Beta III Options**:

| Option | Behavior |
| --- | --- |
| Beta III | Master On/Off switch. Off disables all mod packages and both extra addons after restart, retaining their individual preferences. |
| Beta experience | Scrollable package list. Each switch enables/disables a complete mod package; all packages default On, including PS2 Animations. |
| Extra addons | LCS Peds addon, Passengers addon, Traffic enhanced, Pedestrians enhanced, GTA 3D Peds and GTA 3D Map. The GTA 3D addons default On; the other addons default Off. All are also gated by the master Beta III switch. |
| Info and credits | Mod attributions and acknowledgments. |

**Multiplayer** in the main menu opens the five restored multiplayer maps.

Beta experience groups the supplied content by package: **GTA 3 - Beta Cars in Action** (Darkel missions, its vehicles and pedestrians), **Vehicles.dff Files** (the beta vehicle collection, models, textures and names), **Beta Tony and Eightball**, **Claude Beta / Claude Alpha**, **Street Musicians from Beta Version**, **Face of Liberty**, **Beta Timecycle**, **Beta Intro**, **Promotion Loading Screens**, **PS2 Mod** (HUD, radar and red money), **GTA 3 Audio Restoration**, **GTA 3 Beta Radios (Lite)**, **The First Person View for III**, **Cleo Cheat Menu - Birds**, **Restored Beta Features** (native restorations), **Destroyable Airtrain 1.0**, **PS2 Animations**, **Multiplayer Maps v2.3** (including exploration noclip) and **Beta Police Officer Texture**.

**GTA 3D Peds** and **GTA 3D Map** are independent switches in Extra addons, both On by default. Map replaces Portland with the GTA 3D geography and applies its available beta textures across the city, while retaining the original Staunton and Shoreside models and layouts, full-world radar, water and train routes. Peds replaces all 78 ordinary retail pedestrian slots (including gangs and services), retaining their existing behavior and IDs. Player selection remains separate: only Claude Alpha receives the GTA 3D outfit, adapted to its existing mesh and UVs. Claude Beta and Final are preserved. The LCS addon remains additive. Restart Beta III to apply package or master-switch changes. Darkel includes its own vehicles; no separate vehicle switches or external vehicle-package requirement are exposed. Turning Darkel Off uses the original mission script and original save directory. Start a new game when changing scripts and do not transfer saves between script modes. Beta experience starts with Player skin, Graphic style and On screen logo, followed by the mod packages and first-person settings. Traffic enhanced and Pedestrians enhanced are under Extra addons.

New installations use `beta-defaults.ini` for the supplied Beta III preset (PS2/Classic graphics, motion blur Off, logo On, LCS/Passengers Off, traffic/pedestrian enhancements Off and all mod packages On). Personal values override these defaults per key. Beta preferences are stored in `re3betamod.ini`; ordinary engine settings are stored in `re3.ini`. **re3 Options** contains engine extensions, with a separate rendering submenu.

Fresh installations without `re3.ini` load the distributed `re3-defaults.ini`, captured from FulGerNet's current setup: 1920×1080 fullscreen, VSync on, frame limiter off, draw distance 1.8, traffic and pedestrian density 3.4×, subtitles on, automatic device-language selection, and the included controller, audio and rendering preferences. Existing personal settings take precedence. Resolution availability still depends on the display. The on-screen logo defaults to On; Claude Beta and Beta mode remain the defaults. The selected game path and saves are not distributed. Traffic density remains adjustable from 0.2× to 3.4×. The controls restore action also uses the distributed personal control preset; other restore actions retain their engine defaults.

Saves are stored under the selected data folder: **`userfiles-darkel` with Darkel active**, **`userfiles` with Darkel disabled or Beta Off**. The two `main.scm` scripts differ: do not move saves between modes. Beta Off cannot restore original files that other mods have already overwritten in the external folder. Keep a clean copy of the game data.

## Additional controls

| Control | Action |
| --- | --- |
| Camera-change binding / controller Back | Cycles views, including first person with Beta On. |
| F5 | Opens/closes the integrated Birds menu. |
| Numpad 8 / 2 | Moves the selection. |
| Numpad 5 | Confirms. |
| Numpad 4 / 6 | Changes values. |
| Backspace | Goes back. |
| F5 → Spawner → Pedestrians | Separate **Peds**, **Story** and **Extra** catalogs, each with model preview and spawning. |
| F5 → Spawner → Street musician | Finds a clear sidewalk and spawns one solo musician away from safehouses. |
| B / L3 | Middle-finger gesture while standing still, on foot and unarmed. L3 still operates the horn in vehicles. |
| Hold Caps Lock / R3 on foot | Rear view with Claude's restored look-behind animation. |

The menu is a native integration: CLEO is not required for these features. DLL/ASI mods and modifications targeting the original GTA III executable are not automatically compatible with re3.

## Building from source

Clone this repository with its submodules:

```powershell
git clone --recurse-submodules https://github.com/FulGerNet/III-beta.git
cd III-beta
```

On Windows you need Git, CMake 3.14 or newer, Visual Studio with C++ tools and the Windows SDK, and the Direct3D 9 dependencies required by librw. Python 3.10 or newer is also required to install the integrated assets. OpenAL and mpg123 are in the `vendor` paths used below. Choose an installed Visual Studio generator; this example uses Visual Studio 2022:

```powershell
cmake -S . -B build/re3beta -G "Visual Studio 17 2022" -A x64 -DRE3_INSTALL=ON -DRE3_GAME_DATA_DIR="C:/path/to/GTA III" -DLIBRW_PLATFORM=D3D9 -DRE3_AUDIO=OAL -DOPENAL_INCLUDE_DIR="$PWD/vendor/openal-soft/include" -DOPENAL_LIBRARY="$PWD/vendor/openal-soft/libs/Win64/OpenAL32.lib" -Dmpg123_INCLUDE_DIR="$PWD/vendor/mpg123/include" -Dmpg123_LIBRARIES="$PWD/vendor/mpg123/lib/Win64/libmpg123-0.lib"
cmake --build build/re3beta --config Release --parallel 4
cmake --install build/re3beta --config Release --prefix artifacts/re3beta-win64-selettore
```

With `RE3_GAME_DATA_DIR` pointing to your GTA III folder, `cmake --install` also installs the integrated mods from **[beta-assets/](beta-assets/README.md)**. You no longer need to obtain `beta-assets/sources`, or install Pillow or NumPy to prepare the package. The installer checks the hashes of required data and reconstructs mixed files locally. If the data does not match the expected version, it reports the incompatible file without installing a partial overlay.

Alternatively, after installing the engine without `RE3_GAME_DATA_DIR`, run:

```powershell
py -3 utils/beta_bundle.py install "C:/path/to/GTA III" artifacts/re3beta-win64-selettore
```

Complete the Windows package with the audio libraries:

```powershell
Copy-Item vendor/openal-soft/dist/Win64/OpenAL32.dll artifacts/re3beta-win64-selettore/
Copy-Item vendor/mpg123/dist/Win64/libmpg123-0.dll artifacts/re3beta-win64-selettore/
```

The destination must be outside the original GTA III folder. Files in `beta-assets/files/` are mod assets; `beta-assets/patches/` stores the changes and references needed to reconstruct mixed files. The manifest lists all files and their hashes. External source packs are only needed by maintainers regenerating the bundle with `utils/beta_bundle.py export`; that workflow uses `requirements-assets.txt` and the historical scripts. The additional DFF models are retained from the bundled vehicle assets during regeneration.

See the [Beta III technical notes](README.re3beta.md) for implementation details. The [historical re3 documentation](docs/upstream/README.re3.md) is preserved for reference: its instructions, releases and policies belong to the upstream project.

## Status and known limitations

This project is experimental. The new Darkel mission strings are in English. Maru89's pack readme reports possible temporary missing roads and buildings in Portland during those missions. The musicians' animations are reconstructed, not recovered original clips; the supplied music is one group track without separate instrument stems. Musician diagnostics are written to `buskers.log` in the data folder.

The additional vehicle pack includes reconstructed textures for 49 previously unresolved names. Three references remain unavailable: `tankbits64` for Rhino and `weath_board64hv` / `wood02` for Predator. Window materials are tinted and reflections are capped separately for paint, glass, matte panels and trim across the imported pack. Cabbie also has corrected additive vertex lighting. Original handling and collision behavior are retained for these slots; no Hum Vee handling file was supplied. These vehicles and the two beta radio stations require in-game testing. See [the complete mapping and material corrections](docs/vehicle-pack.md).

## Contributing

Open an [issue](https://github.com/FulGerNet/III-beta/issues) with your version or commit, operating system, Beta On/Off mode, reproduction steps and any external mods. Do not attach game data or unnecessary personal paths. See [CODING_STYLE.md](CODING_STYLE.md) for code conventions; describe changes and the checks actually performed.

The upstream fork's old nightly workflows are archived under `docs/upstream/` and are inactive: they also built Vice City and Liberty City Stories and did not prepare Beta III's external packages. This repository does not publish releases automatically.

## Credits and terms of use

The project builds on work by the re3 team, Hezkore and the mod authors listed in **[CREDITS.md](CREDITS.md)**. The additional vehicle pack credits **darthvader20011, Jeansowaty, Aztecas_5, CasualSergiu, ToyGT_one, GeneralSteve93, TheN00ster and Son Of Big Boss**; their individual roles are preserved in the full credits and in-game menu. Thanks to everyone supporting and testing Beta III. Integration development was assisted by ChatGPT.

The upstream project does not assign a general license to the code and describes its use for study, documentation and modding, discouraging piracy and commercial use. This preparation introduces no new license for inherited code or mods. Dependencies retain their respective licenses; credits do not replace redistribution permission for external packs. Beta III is not affiliated with Rockstar Games or Take-Two Interactive.


### Saved-game compatibility

Saves are separated only by mission script: `userfiles` for classic missions and `userfiles-darkel` for Darkel. The GTA 3D Map option is independent and is preserved when a save is loaded. A red **C** at the right marks a classic (non-Darkel) save. Darkel saves have no extra type label. **All saved games** also finds files in the former GTA 3D folders without deleting them; new saves always use the two shared script folders. Legacy footer map bits are ignored.

**Red 3D arrows** is in Beta experience. It changes only the 3D arrow markers to red. **Beta Maria and Luigi**, by rebeldavid2010, has one independent switch in the same list. The PS2 HUD/icons package includes the supplied PS2 save-house icon; no separate switch is added.

## Switches and packages (next release)

[Beta options](docs/beta-options.md) documents every package, ownership and INI order. Each switch controls a complete package of related resources and behavior. The former PS2 HUD package now uses the original E3 HUD without a code tint.

The next release updates 29 non-Darkel vehicle replacements from BetaCarsInActionWIP, adds early-beta civilian appearances and two rebeldavid2010 female pedestrians to Beta peds, and adds AlexMoreau888's corresponding buildings to Beta map. Both packages are in Beta experience. First person moves to Extra addons and defaults to Off. Luigi uses a beta head mesh bound to the native facial animation rig; in-game lip-motion verification remains pending.

PS2-style menus are now a Beta experience package, with splash3, original panel textures, supplied transparent illustrations/logo and working bottom tabs. Multiplayer includes cosmetic host/find/connection/player pages alongside the existing map exploration. Loading artwork remains under Intro; red 3D arrows belong to E3 HUD and mission markers. See [package options](docs/beta-options.md) for controls and ownership.

The refined PS2 menu uses one seamless, more translucent centered panel, no main-menu logo, and click-release-safe bottom tabs. Classic PS2 lighting defaults to On and affects geometry lights without changing sky/skybox assets or the existing weather palette. Purple collision reward text restores the original unused dollar string under E3 HUD and mission markers; location names are white in that same package. See [classic lighting and bonus notes](docs/classic-lighting.md).

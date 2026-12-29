<p align="center"><img src="beta3hdlogo.png" alt="Beta III" width="320"></p>

# Beta III v0.3.0 — Beta Map & SP:RP Expansion

Beta III, previously re3beta / re3 Beta Edition, brings community restorations and reconstructions of early GTA III content to re3. It is maintained by **FulGerNet**, based on [Hezkore’s fork](https://github.com/Hezkore/hez-gta-re3), integrated through `5f84f8d3`. This is not a recovered official beta or a standalone game.

[Releases](https://github.com/FulGerNet/III-beta/releases) · [Issues](https://github.com/FulGerNet/III-beta/issues) · [Credits](CREDITS.md) · [Technical notes](README.re3beta.md)

## What changed in 0.3.0

- Seven approved Open Beta map groups: Bedford Avenue E3, Bedford Point roads, Torrington Police Headquarters, Shoreside/airport, Staunton waterfront/buildings, early subway artwork and the E3 elevated railway. Existing SP:RP campus/casino content and earlier Portland repairs remain.
- The smaller sculpture beside Face of Liberty is added from the selected reference variant. Both sculptures have matching triangle collision. The package remains independently controlled by **Beta landmarks and sculpture**.
- Claude Beta uses the maintainer’s final head and the **edited image assigned inside Claude_Beta_Final.blend**, including packed texture-paint changes. The external PNG does not override it. The original body and animation rig are preserved for player and playerp.
- All 25 numbered loading slots and the three island transitions use supplied SP:RP artwork. Textless E3 greyscale artwork replaces the startup/main backgrounds. Source loadsc24 is absent, so that slot uses loadsc25 artwork under the correct texture name.
- **Beta weapon textures** independently controls the beta Uzi texture. Vehicle wheel and weapon rasters share misc.txd through four verified variants; toggling either package preserves the other.
- Main-menu **MULTIPLAYER** is uppercase. Wasted/Busted use beta money red under **E3 HUD and mission markers**. **Train night lights** is an Extra addon, disabled by default.
- The PS2 frontend, scrolling credits, Classic/Remaster presentation, save compatibility and SP:RP integration remain available. The old three Newport skybridges stay removed, and the legacy tower archive cannot overwrite the approved E3 map tower.
- The installer now accepts complete, unmodified re3 data folders without requiring GTA3.exe, recognizes more source layouts, preserves preferences when changing sources and supports repair/noninteractive installation. See [issue #3 and the installer guide](docs/installer.md).

See [0.3.0 release notes](docs/RELEASE-v0.3.0.md), [completion and package audit](docs/release030-completion.md), [package options](docs/beta-options.md), and [0.2.0 history](docs/RELEASE-v0.2.0.md).

## Install on Windows

1. Extract the complete **Beta-III-v0.3.0-windows-x64.zip** into a writable folder outside your game data.
2. Run **Launch Beta III.cmd** and select a complete classic PC GTA III or unmodified re3 data folder containing models, data and anim. The original GTA3.exe is not required; an executable-only upstream release is insufficient.
3. Wait for verified resource reconstruction. Start a new game for the merged Darkel campaign; existing saves retain their legacy script profile.

Windows x64, Windows PowerShell 5.1 and .NET Framework are required. No Python, CLEO or ASI loader is needed to play. Allow approximately 6 GB for extraction, installation and temporary data. The source folder is read-only; keep it separate from the Beta III package.

```powershell
.\"Launch Beta III.cmd" -GameData "D:\Games\Unmodified re3" -PrepareOnly -NonInteractive
.\"Launch Beta III.cmd" -Repair -PrepareOnly -NonInteractive
```

The installer accepts source variations only if each reconstructed output retains its exact expected hash and size. Incompatible required bytes are reported before installed files change. DataPath is saved without resetting personal options, including Unicode paths. [Full installation and troubleshooting guide](docs/installer.md).

## Options, controls and saves

Open **Settings → Beta III Options**. **Beta experience** contains the complete mod packages, including Beta map, Beta peds, Claude, weapon textures, E3 HUD, PS2 menus and sculpture. **Extra addons** contains LCS peds, passengers, enhanced traffic/population, first person and train night lights; these default Off. The master Beta III switch gates them all and retains individual selections. Data-changing packages require restart; train lighting applies live. [Every option and INI key](docs/beta-options.md).

- **F5 / Back+B:** tools, cheats, spawn catalogs and previews.
- **F6 / Back+A:** noclip. **F7 / Back+X:** freecam.
- **B / L3:** enabled middle-finger gesture while stationary, on foot and unarmed.
- **Caps Lock / R3 held:** rear view and Claude’s look-behind animation.
- **Multiplayer:** preview host/find/setup pages and five working single-player exploration maps; no network multiplayer.

Saves are separated by mission script: userfiles for classic and userfiles-darkel for Darkel. The selected map is independent. A red C marks classic saves; legacy folders remain readable. Switching map layouts can affect existing positions and traffic, so check the intended save/profile in game.

## Build and verification

Clone with submodules. Windows builds require Git, CMake, Visual Studio C++ tools/SDK, the vendored D3D9/OpenAL dependencies and Python 3.10+ for asset reconstruction. [Build configuration and regeneration](README.re3beta.md).

The playable maintainer build is artifacts/re3beta-win64-selettore. Clean release staging and ZIP are under artifacts/releases. Generated files, game data, saves, personal INIs and local source packs are excluded from Git.

Automated checks cover bundle hashes, native model parsing, material coverage, collision indices, package routing, source compatibility and installer behavior. **In-game testing remains with FulGerNet**; automated verification does not claim gameplay approval. Commit/push does not automatically publish a GitHub Release.

## Credits and terms

See [CREDITS.md](CREDITS.md) and the bundled source notices. Special thanks to SP:RP Team, tecvalkyrie, AlexMoreau888, rebeldavid2010, darkcenturies, the re3 team, Hezkore and all credited mod authors. Integration development was assisted by ChatGPT.

The original game belongs to its owners. Inherited code and mods retain their own terms; this project introduces no blanket license for them. Dependencies retain their included licenses. Credits do not replace redistribution permission. Beta III is not affiliated with Rockstar Games or Take-Two Interactive.

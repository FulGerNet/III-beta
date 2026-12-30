# Beta III 0.3.0 — Beta Map & SP:RP Expansion

Final local release package. Gameplay, visual and controller acceptance remain with FulGerNet; automated checks do not claim in-game approval.

## Content and behavior

- Hezkore integration through 5f84f8d3; existing SP:RP/Darkel campaign, campus, casino, vehicle/ped packages, PS2 frontend and save-profile compatibility retained.
- Seven approved map groups add 31 models, merged texture dictionaries, placements and named collision overlays: Bedford Avenue/Point, Torrington police headquarters, Shoreside/airport, Staunton waterfront, subway artwork and elevated railway.
- Face of Liberty retains its existing model and gains the reference’s smaller neighboring statue. Both have matching triangle collision, controlled by Sculpture independently of BetaMap. Existing Newport skybridge removal and tower precedence are retained.
- Claude uses the maintainer’s final head and the edited image inside Claude_Beta_Final.blend, including packed texture-paint changes. External PNGs do not override the blend. Body and animation rig remain intact for player/playerp.
- Complete SP:RP loading artwork, including island transitions; source slot 24 is absent and uses slot 25. Textless E3 greyscale artwork replaces startup/main loading backgrounds.
- Independent beta Uzi/bat texture option and GTA3D beta bat model; uppercase MULTIPLAYER; Wasted/Busted use beta money red under E3Hud. Train night lights is an Extra addon, default Off.
- Installer support for complete unmodified re3 data without GTA3.exe, flexible source selection, preserved personal preferences and repair/noninteractive modes. Compatible source variations still require exact output hashes. This addresses issue #3 without modifying the source game.

The final fixes also restore Face of Liberty material groups, the school-bus grille UVs, armed Beta bank-intro actors, early tree textures/campus canopy shading and navy/white police-van plus aqua car wrecks on the intro bridge. See [the complete changes since 0.2.0](RELEASE-DESCRIPTION-v0.3.0.md).

## Verification

Windows x64/D3D9/OpenAL build and full bundle reconstruction; Python source/asset/collision/package tests; native production preference, collision, train and door tests; native model load/clone/destroy checks; Windows PowerShell/.NET installer regression tests using PrepareOnly. No game launch.

## Installation and review

Extract the full ZIP outside the source game/re3 data folder, run Launch Beta III.cmd and select the folder containing models, data and anim. An upstream executable without game data is insufficient. New Darkel games use the merged campaign; existing saves keep their legacy script profile.

[Installer and issue #3](installer.md) · [Package options](beta-options.md) · [Completion/audit](release030-completion.md) · [Credits](../CREDITS.md). Original source files, local work folders, personal INIs and saves are excluded from the release ZIP.

# Beta III v0.2.0

Windows x64, Direct3D 9, OpenAL. Based on the existing integrated re3 checkout; no new upstream merge is included.

## Artwork and switches

`res/beta-presentation/loadsc0eMainsc1e2.jpg` supplies the three named loading/menu splash textures. `mainmenu24_beta.jpg` supplies the main-menu background. The existing Beta Intro/loading-screen switch owns these images; no new switch is added. Three verified menu dictionaries cover loading-artwork/HUD On/Off combinations. The all-Off case resolves to the user's original dictionary.

`gta3betalogo_real.png` replaces the removed `grandtheftauto3logo.png` source. Both menu-logo textures use a transparent 2048Ã—1024 canvas, preserving the supplied artwork's aspect ratio. Logo selection retains the existing PS2 HUD package ownership. `res/nuovaiconadire3exe.png` generates the executable's seven icon sizes (16â€“128 px), and the executable reports product/file version 0.2.0.

The multiplayer map-selection page uses the existing `multiplayer24` artwork. Custom-page background selection now assigns the current sprite correctly, retaining the previous page's separate transition background.

## Gameplay and content carried into this release

- Independent GTA 3D Map/Peds switches default On. Portland is replaced; original other-island layouts and full-world water/radar/routes are retained. The Alpha outfit, shared textures and native pedestrian material/skeleton handling are integrated separately from Claude Beta.
- GTA 3D loading uses larger road/path capacities and skips retail visibility indices for the alternate city while preserving the original 1,214-entry road-cache serialization. Saved crane references absent from the city are checked before use; compatible crane state loading is corrected.
- Newport towers retain the three-bridge removal with GTA 3D Map. Hidden packages resolve to the original model and a private copy of its original texture dictionary, reconstructed from the user's game.
- Beta Maria/Luigi, Claude's revised head/texture and selection-aware cutscene heads are integrated. The HUD save icon is updated.
- Four Blender-authored busker performances include articulated instruments. Solo spawning uses clear wall-backed sidewalks and safehouse exclusions. Instrument-specific mono MP3 streams follow effects volume, range, interruption and pause state. Licensed sources and processing metadata are distributed; the former single unverified track is removed.
- The dedicated middle-finger package suppresses automatic player gestures while retaining manual B/L3 input. Caps Lock/R3 look-behind behavior is restored. Weapon tint, ammo size/placement and black shadow are refined.
- Peds/Story/Extra catalogs, package organization, independent red mission arrows and cross-profile save browsing are included. Save headers/footers select the script profile without replacing the user's map preference; classic saves display a red C.

## Installation

Extract `Beta-III-v0.2.0-windows-x64.zip` completely into a writable directory outside GTA III. Run `Avvia Beta III.cmd` and select a supported classic PC GTA III installation. Windows PowerShell 5.1 and .NET Framework perform verification/reconstruction; Python, CLEO and ASI loaders are not required. Original game files are not changed. Start a new game when changing Darkel mission scripts.

The package excludes local settings, saves, original GTA III archives, build intermediates, editable-workspace backups and downloaded source recordings. Only manifest-referenced integrated assets and their notices are shipped. `release-info.json` records the source commit and hashes; `SHA256SUMS.txt` covers staged files and a separate checksum accompanies the ZIP.

## Verification scope

Release compilation, native regression tools, Python asset tests and a clean run of the Windows asset installer are required before delivery. No in-game visual or gameplay verification is claimed.

Verified for this build: Release compilation; 47 Python tests with one legacy source-pack test skipped; eight native regression tools (including feature routing); four Blender/native geometry comparisons; pixel-exact artwork and embedded-icon checks; and clean Windows PowerShell/.NET reconstruction of all 3,496 resources and archives. In-game testing remains with the user.

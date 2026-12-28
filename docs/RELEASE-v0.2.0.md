# Beta III v0.2.0 — Vehicle Expansion & Stability Update

Refreshed Windows x64 release: Direct3D 9 and OpenAL. This package replaces the earlier v0.2.0 archive and includes all of its content plus the approved fixes and vehicle expansion below. No new upstream merge is included.

## Changes since the initial v0.2.0 package

- **Callahan Bridge / GTA 3D Map:** retain the original donor bridge placement and model, and preserve entity allocation order used by saves. The oversized invisible donor blocker is hidden and has collision disabled without deleting its slot. Saved building swaps are rejected when their original model does not match the current building. Ground queries reject invalid world/sector coordinates.
- **Street musicians:** separate instruments are visible only while the matching performance animation is active. They disappear on interruption, escape or death, preventing floating instruments. Existing solo music and body animation remain intact.
- **Beta vehicles:** selectively integrate BetaCarsInActionWIP into the existing switch: Boxsta to Stinger/Shark, Beamer to Sentinel, Luton to Mule, Viper to Banshee/Rumbler, and the default bonus Stallion to Stallion. Existing beta meshes are preserved. Four matching collision records and three handling rows support the new replacements; shared Sentinel/Beamer and Stallion/Panto handling is preserved. Missing Predator and Rhino textures are appended without replacing existing rasters. Brigham, tanker, alternate Stallions and external car-sound loader files are excluded. Both contributors are credited once per author entry.
- **Beta Rhino:** missing door frames count as absent components, and direct door-opening/rotation calls guard absent frames. This fixes entry through the missing right-hand hatch node while preserving the beta model.
- **Main menu:** restore the original `mainmenu24` background and remove the rejected custom source. The beta loading splashes, high-resolution logo, executable icon and multiplayer map-selection background remain included under their existing options.

## Other v0.2.0 content

Independent GTA 3D Map/Peds switches default On. Early Portland geography and 78 pedestrian replacements retain retail IDs; original other-island layouts, water, radar and train routes remain. Claude Alpha and Claude Beta selections remain separate. Newport towers have no skybridges and hidden packages use their classic model even with GTA 3D Map active.

Claude Beta has the revised head/texture and selection-aware cutscene head. Beta Maria and Luigi form one package. Four Blender-authored busker performances use separate freely licensed flute/quena, saxophone, bongos and charango loops. Caps Lock/R3 look-behind is restored; the dedicated gesture package limits the player's middle-finger gesture to manual B/L3 input. Weapon icons and smaller, raised ammunition text share the orange-yellow HUD treatment with a black shadow.

The existing loading-screen option owns the new `loadsc0`, `mainsc1` and `mainsc2` artwork. The transparent high-resolution logo retains its existing HUD ownership. The multiplayer map selector uses `multiplayer24`. Pedestrian catalogs, independent red mission arrows, grouped mod packages and cross-profile save browsing are included. Save headers select the mission-script profile while retaining the user's map preference.

## Installation

Extract `Beta-III-v0.2.0-windows-x64.zip` completely into a writable directory outside GTA III. Run `Launch Beta III.cmd` and select a supported classic PC GTA III installation. Windows PowerShell 5.1 and .NET Framework verify and reconstruct the assets; Python, CLEO and ASI loaders are not required. Original game files are unchanged. Start a new game when changing Darkel mission scripts.

The ZIP excludes personal settings, saves, original GTA III archives, build intermediates, editable-source backups and downloaded donor packs. It contains only manifest-referenced integrated assets, the installer and notices. `release-info.json` records the source commit, title and hashes; `SHA256SUMS.txt` covers staged files, with a separate checksum for the ZIP.

## Verification

The maintainer approved the in-game tests before this refreshed package was prepared. Automated validation covers the Release build, bundled resource reconstruction, existing-switch rollback, preserved beta meshes/rasters, complete textures for the five new vehicles, author credits in all language variants, native model loading and regression fixtures for the bridge, busker visibility and Rhino door handling. The Windows PowerShell/.NET installer is also exercised against a clean output directory before delivery.

Validation result: 52 Python tests completed successfully, with one legacy source-pack test skipped because its original maintainer pack is unavailable. Native bridge/busker and vehicle-door fixtures pass; all five new vehicle models parse through the game's librw reader. The asset manifest contains 3,507 verified resources.

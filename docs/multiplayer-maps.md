# Restored multiplayer maps and noclip

With Beta III enabled, **Multiplayer** is available in both the main menu and pause menu. Select **Red Light**, **Chinatown**, **The Tower**, **The Sewer**, or **Industrial Park** to start a fresh singleplayer exploration session. This reconstructs access to the cut multiplayer maps; it does not implement network play, opponents, scores or multiplayer rules.

Selecting another map rebuilds the world. Start a normal **New game** or load a story save to return to Liberty City. Story missions do not run in map exploration. Saves are disabled before any save file is opened. Death and arrest return the player to the selected map's entrance. Vehicles, weapons and pedestrians can be created through the mod menu.

## Controls

| Action | Keyboard | Xbox-style controller |
| --- | --- | --- |
| Noclip on/off, on foot | F6 | Hold Back, press A |
| Mod menu open/close | F5 | Hold Back, press B |
| Move in noclip, relative to camera | W/A/S/D | Left stick |
| Look | Mouse / normal camera controls | Right stick |
| Rise / descend | E / Q | RB / LB |
| Faster movement | Hold Shift | Hold RT |
| Mod menu navigation | Numpad 8/2/4/6, 5 to select, Backspace to return | D-pad, A to select, B to return |

Chords trigger once per press and consume their buttons. Back alone changes camera when released. Noclip suspends movement while the mod menu is open. It preserves and restores the player's previous collision, gravity and damage flags, and is cleared on death, cutscenes, player destruction and restart. Turning it off inside solid geometry returns the player to the noclip entry point. Exit a vehicle before activating it.

## Assets and attribution

- Original GTA III multiplayer map assets: **Rockstar Games**.
- PC conversion and restoration, **Multiplayer Maps / mp_modV2.3**, version 2.3 dated 26 November 2015: **Zmey20009**. [Project thread](https://gtaforums.com/topic/735138-multiplayer-maps/); [conversion attribution](https://gta.fandom.com/wiki/Multiplayer_in_GTA_III).
- The supplied version notice and Russian changelog are retained under `beta-assets/credits/Multiplayer Maps/` and distributed under `credits/Multiplayer Maps/`.

Only map definitions, placements, collisions, zone data and their required DFF/TXD members are imported. The package's trainer, mission script, keyboard settings, text replacement, path replacement and cull-zone replacement are excluded. The normal game's global generic texture dictionary is reused. No complete source `gta3.img` is distributed.

Each session loads one placement file and keeps its map collisions resident. The archive is separate from the existing beta mods. COL-only boundary planes remain invisible; three long model names are shortened consistently across definitions, placements, collision records and DFF names to fit the engine's archive format. Map spawn coordinates come from the supplied teleporter list.

`utils/import_multiplayer_maps.py` records the imported resources in `beta-assets/multiplayer-maps.json` and the normal bundle manifest. Bundle regeneration preserves these integrated resources without requiring the original download. `utils/test_multiplayer_maps.py` checks hashes, archive members, map dependencies, DAT references and collision chunk alignment without running the game.

The engine's extra-model directory grows as needed. Isolated maps leave roughly 2,900 base archive models undefined, exceeding the original 128-entry allocation and corrupting memory during archive indexing. `utils/directory-tests` compiles the actual directory implementation in an isolated harness and checks 4,096 entries, archive offsets, duplicate handling and an initially empty allocation with Release assertions disabled. This test does not initialize or launch the game.

Map sessions also omit Portland's automatically created crusher garage and clear garage/door pointers inherited from a previous story session. Its doors are absent from the arenas: the previous initialization called `UpdateCrusherAngle` through a missing second door, reaching an invalid matrix write. Windows recorded repeated access violations at RVA `0x2c373e` in build timestamp `0x6b119efa`, matching `CMatrix::SetRotateXOnly`. Crusher animation methods now also tolerate missing doors. `utils/garage-tests` compiles the production initialization/animation methods with isolated engine stubs and checks all five map selections, stale doors, normal-game initialization and present/missing crusher parts without launching the game.

Map sessions do not read, generate or apply the retail `data/cullzone.dat` visibility cache: it stores pool indices for the original city's object placement order. Reusing those indices in an isolated arena caused the next access violations at RVA `0x246a73` in build `0x6b11a07d`, inside `CCullZone::DoStuffEnteringZone_OneBuilding`. All four non-Tower entrances lie inside retail cull zones; the Tower entrance is above them, but descending at its entrance reaches retail zone 356 around altitude 30. Visibility resolution resets arena cull state, and direct/per-frame cull updates are skipped only for map exploration. Subway geometry is kept visible. Normal sessions load their retail cache again.

`utils/cull-zone-tests` compiles the production cull initialization, cache loading, zone lookup and update methods against isolated engine stubs. Run `cull_zone_check` with the original game's `data/cullzone.dat` path. It checks all five entrances, every update phase while descending from 160 to -80, old-session state removal, no retail-cache I/O or zone callbacks during exploration, and restoration of normal city culling. It does not launch the game.

Release compilation and offline package checks are performed by Codex. All in-game tests are reserved for FulGerNet, as requested: enter all five maps, walk on their floors, switch maps, return to a normal game/load a save, check death respawn, and try the keyboard/controller noclip and menu controls.

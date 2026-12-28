# Upstream integration — 2026-12-28

Merged master through `5f84f8d3`, 38 commits after the previous `21737abc` integration. Existing uncommitted changes were saved in `0d50a201` before merge `b6113c51`. Upstream fixes cover frame-independent doors/camera, loading settlement, statistics scrolling, aspect scaling and enhancements. Fork README/issue templates, the larger audio filename buffer, streaming regression mode and custom frontend packages remain intact. GXT changes are merged by key into the engine texts and every applicable bundle variant.

The upstream density controls move to Enhancements while retaining Beta III's traffic label. See [0.3.0 preparation](RELEASE-v0.3.0.md) for current validation and pending gameplay checks.

## Previous integration — 2026-12-03

Merged Hezkore/hez-gta-re3 master through `21737abc` (33 commits after `54e32e6b`) into Beta III, preserving the existing fork history. The pre-update state is retained as `backup/pre-upstream-20261203` at `972bbe2d`.

## Engine changes

- Entry info pool increased to 10,000.
- Repaired cars close their doors; emergency vehicle lights use corrected positions.
- Entering an ambulance preserves health above 100.
- Controller reconciliation preserves analog trigger pressure.
- Debug camera teleport works on foot; startup vehicles follow the road and ground; `-time` sets the starting clock.
- Pedestrian car-entry fix from upstream.
- Motion blur uses a 16-bit trail to avoid uneven fading at high frame rates. librw is updated to `e5e485b345b34557d5a4ae6020eaf848503edea4`, from Hezkore's fork.
- Settings gains the upstream Enhancements page: rotating map arrow, show all shops and hide large ammo counts, all off by default.

## Fork preservation

Beta III menus, rendering style, first person, multiplayer exploration maps, noclip, spawners, missions, assets, presets, credits and repository documentation are retained. The upstream README remains archived under `docs/upstream/README.md`; the Beta III bug report form is retained.

GXT conflicts were resolved per key, applying only changed upstream entries. Existing fork entries were checked for conflicting edits and preserved. Both the engine GXT files and the Beta On/Off asset bundle texts were updated, including manifest hashes and reconstruction patches.

## Validation

- Windows x64 / D3D9 / OpenAL Release compilation.
- Existing Python asset regression suite: 23 tests passed.
- Existing native directory, garage, cull-zone and pedestrian catalog checks.
- CMake installation validates and reconstructs the asset bundle against local original game data.

The game is not launched automatically. Visual checks still needed: motion blur at high FPS, the three new Enhancements options, controller input, first-person camera and multiplayer exploration maps.

# SP:RP integration for 0.3.0

Special thanks to SP:RP Team, tecvalkyrie, AlexMoreau888 and rebeldavid2010. The supplied `pacchettosprp` collection is inventoried by relative path, byte size and SHA-256 in `beta-assets/sprp-integration.json`. Run `python utils/integrate_sprp.py` to reproduce the integration with the supplied collection and local GTA III reference data.

## Existing package ownership

| Beta III option | Imported content |
| --- | --- |
| Beta map | Assembled campus/district, casino, petrol advertisements, stadium, Portland tenements, Little Italy and Red Light buildings; associated IDE/IPL and named collision records. |
| Beta characters and police | Catalina, her black outfit/head, Colombian robber and the supplied Eight Ball textures; Maria/Luigi bodies and textures use the existing internal MariaLuigi subpackage. The native Luigi facial head and weights are retained. |
| Street musicians | Our four pre-import bodies and textures restored exactly from baseline 0d50a201, retaining our independent instruments, audio and Blender performance clips. |
| Beta vehicles and names | Classic sport wheels and dark wheel texture overlay; unrelated MISC rasters remain present. |
| E3 HUD and mission markers | Supplied pager and mission portraits, merged by raster name into the E3 HUD. Existing weapon icons remain intact. |
| Beta intro and loading screens | Supplied blue loading dictionaries, retaining the existing initial loading and main-screen artwork. |
| Beta weather and lighting | Supplied early timecycle. |
| Beta missions and vehicles | Magnum, minigun and cane collection models, registered as props at IDs 5400–5402 with matching TXDs and collisions. The six existing Darkel missions remain, with two native additional jobs using supplied scenes/audio; new games use the merged SP:RP campaign. |

Package switches retain their stable IDs. Changes require restarting the process, as with the existing asset packages. New wheel, HUD and Darkel resources use the same file/archive gates as their owning options. Beta map Off selects the original city DAT and does not load SP:RP placements or collision overlays.

## Variant and material decisions

The collection contains overlapping stages of the same campus. Texture dictionaries are raster overlays: earlier supplied layers fill absent names, with later layers replacing matching names. District supplies the assembled campus mesh and placement stage. The standalone GTA3 exports take priority for the stadium and Portland buildings; `redlightbuild12_GTA3 (2)` supplies the final Red Light variant. All 55 overlapping-file decisions remain visible in the report. Alternative meshes of the same building cannot occupy the same model slot simultaneously.

The assembled campus references three rasters absent from every supplied dictionary. `camp_brief` uses the supplied `camp_notice`, `camp_return` uses `camp_side`, and `camp_shade` uses `camp_plaster`, with separate native texture names. These are explicit compatibility repairs, not recovered missing artwork. Shared textures are preserved for neighboring models, LODs and the original city.

Source collision records replace their matching names inside complete loaded COL files. Missing solid-model collisions are generated from transformed visible triangles, welded at UV seams, with degenerate faces removed and indices/bounds checked. Generated surfaces use default concrete; supplied collision materials remain unchanged. Night light meshes and LODs do not get physical collision. The three new campus roads have matching object definitions and supplied pedestrian/car path nodes.

The misplaced `veg_treenew16` instance at `(0, -162.917, 54.5397)` in the Portland `industne.ipl` was above Staunton's stadium. Only that instance is removed.

## Collection runtime boundary

See [the detailed story and weapon status](sprp-script-status.md) for the currently active mission script, the three weapon/prop models and the donor script compatibility requirements.

The two alternative SCMs and the Paramedic/Marty story patches are merged at decoded-instruction boundaries with explicit vehicle conflict resolution. All six pre-existing Darkel missions remain unchanged; two native supplemental jobs use the supplied dk01/dk03 scenes, cameras, voices and subtitles. See the story status document for new-game and legacy-save behavior. The external trainer and donor weapon tables are not loaded.

The supplied road atlas now uses the private streamed name `sprpgen.txd`, bound only to the imported map models. A map archive cannot replace the shared `generic` TXD slot. Wheel overlays start from the complete original MISC dictionary, retaining all ten weapon textures and the train vent as well as the beta wheel variants. Our original busker models are restored exactly. Early Weather and the upstream joystick behavior are retained.

## Validation and gameplay handoff

Automated checks cover the complete supplied source inventory, 77 imported meshes, complete material bindings, map IDs/placements, collision record integrity and triangle indices, native parsing of model archives, native pedestrian traversal and exact busker baseline hashes. Release compilation and full asset reconstruction are performed locally. The game is not launched: maintainer checks remain pending for building interiors/roof collision, campus traffic and paths, LOD transitions, musician poses, HUD artwork and every relevant package On/Off.

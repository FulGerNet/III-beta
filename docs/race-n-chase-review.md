# Race'n'Chase / Open Beta: integration review

**Final implementation status:** the maintainer selected points **1–7 only**. All seven are integrated in BetaMap using selected visual assets from release `open-beta-win64-1.0-R8`. The original comparison below remains the review record; its statements about no import describe the earlier audit, not the current build. See [final completion](release030-completion.md) and `beta-assets/rnc-map-integration.json`. Points 8–26 were not newly selected. The beta Uzi texture was separately approved and owns its own WeaponTextures switch.

Reference: [darkcenturies/race-n-chase](https://github.com/darkcenturies/race-n-chase/tree/3a48cb1dd2516fd1afcd9964699a3599576ed89c), checked out locally in `../../references/race-n-chase`. Commit: `3a48cb1dd2516fd1afcd9964699a3599576ed89c`.

This is a proposal list, not an import. The source checkout contains engine/mod code, mod descriptors, recipes and declared asset hashes. Most DFF/TXD/IPL/COL game assets are excluded from Git. No release pack or music was downloaded. Names below describe the project's reconstruction choices; they do not establish that every feature existed in an authentic beta build.

The audit compares declared reference hashes against the current Beta III bundle and the user's retail fallback. Different bytes alone do not prove a feature is missing: shared dictionaries, importer repairs and merged collisions change hashes. Texture/collision overlays need record-level comparison. See [per-file evidence](race-n-chase-map-audit.json), regenerated with `python re3beta/utils/audit_race_n_chase.py`. The [descriptor catalog](race-n-chase-feature-catalog.md) includes every checked-in mod descriptor; the source README also documents engine features that have no separate mod.xml.

## Map candidates, with untouched areas first

| ID | Candidate | What the reference contains | Current Beta III / proposed priority |
| --- | --- | --- | --- |
| 1 | Bedford Avenue E3 | Divided avenue, road_broadway02, surrounding towers and six matching full-detail/LOD building meshes; two collision overlays. | **High**: all seven named DFFs currently resolve to retail, with different declared hashes. A concrete area we have not replaced. |
| 2 | Bedford Point roads | Broadway road textures, comsw.ipl and culling placements. | **High**: COMSW placement is still retail. Some shared textures already have replacements; review individual rasters before merging. |
| 3 | Torrington Police Headquarters | Early police headquarters, surrounding buildings/alley, two light meshes, matching LODs, police textures and collision. | **High**: all ten named DFFs currently resolve to retail. Casino work nearby does not replace this complex. |
| 4 | Shoreside Vale and airport | Early airport/poster textures and landne/landsw placements. | **High**: LANDNE and LANDSW placement files still resolve to retail. The two dictionaries already have map versions; compare their rasters separately. |
| 5 | Staunton waterfront and buildings | Waterfront/block/park/construction/hospital dictionaries and COMNBTM/COMSE placements. | **High for placements**: both IPLs still resolve to retail. Existing SP:RP models and casino overlays must be retained. |
| 6 | Early subway artwork | comsub_b, comsub_c, subway, subway1 and subway_comtop dictionaries. | **Medium**: all five map dictionaries differ from the reference declarations. Artwork alternative, not proven wholly absent. |
| 7 | E3 elevated railway | Twelve rail meshes plus railway.txd; exposed sleepers/steelwork and taller guardrails. | **Medium**: these names already exist in our GTA3D map archive, but the thirteen hashes differ. Compare geometry before replacing. Independent of the newly optional window lighting. |
| 8 | Liberty Campus refinements | Campus courtyard, ground levels, roofs, south buildings, tower roof, materials, trees and distant models; story-height support. | Already assembled from SP:RP/District in Beta III. Consider only incremental variants after comparing placement, mission heights and collision. |
| 9 | Liberty Memorial Coliseum | Stadium model, texture dictionary and collision. | Already present through AlexMoreau888/SP:RP. Reference hashes differ; do not reinstall the entire campus/stadium package without inspecting the actual variant. |
| 10 | Mask statue / beta landmarks | GTA 2000 mask statue and collision. | Existing Sculpture/Newport package already covers beta landmarks. Compare the particular sculpture before considering an alternative. |
| 11 | Oicho-Kabu Casino | Exterior, roof garden, lighting and collision in the city/Mixed Lighting work. | Already integrated from supplied SP:RP, including generated garden collision. Review incremental differences only. |
| 12 | Portland district refinements | Harwood pumps; Saint Mark's terraces; Hepburn blocks; Red Light District/Luigi/cinema; Portland View hospital and shop frontage; Frozen Food Produce sign; Ammu-Nation arrow. | Portland is already heavily modified by GTA3D, AlexMoreau888 and SP:RP. Lower priority; merge selected models/rasters rather than a whole district. Hospital and Ammu-Nation packages already exist here. |
| 13 | Chinatown variants | Green, terraces, crossings, market, canopies and brick corner. Current source deliberately restores the Classic corner/fire-escape building and collision in selected providers. | Already modified here, including temple and today's obsolete-door fix. These are competing layouts; inspect before importing. |
| 14 | Canopy shadows / trees / props / newspapers | Selected canopy-shaded meshes across the city, early tree textures and props, yellow newspaper classifieds; reconstructed Donkey Does Dallas magazine title. | Candidates for selective detail work. Broad canopy changes touch many meshes: the declared list has 139 entries, so it must not overwrite our repaired terrain or buildings wholesale. |
| 15 | Big Ass Bagels / Gold Bullion / petrol artwork | Reconstructed wheeled cart and damaged variant; warmer Bullion Run bars; petrol advertising. | Cart/gold are candidates. Petrol advertising is already integrated from SP:RP; compare exact rasters. Mission triggers/collision need preservation. |

## Other elements available for selection

| ID | Candidate | Reference behavior and Beta III comparison |
| --- | --- | --- |
| 16 | E3 silver train and vehicle variants | Silver train, early vehicles, LC plates, flat paint/dark glass, Space paint, Yakuza trim and alternative Dyablo variants. Beta III already has a deliberately selected BetaCarsInAction vehicle set plus protected Darkel cars. These are alternatives, not an automatic upgrade. |
| 17 | Vehicle behavior | Esperanto hydraulics, Manana horn, headlight lens flares, engine-off hold, burst tyres, breakable windscreens and melee damage. Source/runtime features; choose individually. |
| 18 | Combat additions | Police using car doors as cover, larger blood effects, detached heads, explosion lighting, pistol recoil, manual reload and shoulder aiming. Mostly additions to our existing behavior; detailed compatibility review needed before a port. |
| 19 | Early weapons | Alpha Colt/Uzi appearance, with separate Darkel Magnum/Minigun rewards. Model variants and new weapon gameplay must be considered separately. |
| 20 | Pedestrians, actors and movement | Early gang variants, Zaibatsu, early FBI/fireman, Alpha Misty, Donald Love, 8-Ball prison outfit, player walk, sideways weapon hand and gang sprint. Beta III already has Beta peds and story-character packages; compare specific variants, not names alone. |
| 21 | Mission alternatives | Demo mission; Luigi revisions; Marty phone discovery; two reconstructed Darkel jobs with rewards; Crazy Ambulance with 15 levels/checkpoints; scene skipping; opening Sentinel and Donald Love's butler. Catalina's Escape is explicitly marked upcoming in the README. Beta III retains six Maru89 Darkel missions and an SP:RP merge: select additions without replacing that campaign. |
| 22 | HUD and presentation | Beta fonts/menu colours, weapon icons, pager/portraits, blinking blips, orange/E3 city radar and gray rim. Many equivalents already exist under E3Hud and PS2Menu here; compare the exact alternative. |
| 23 | Weather and visual effects | E3/early weather, water/particles, colour filter, ambient occlusion, lit tiles, light glows, optional no light streaks and no camera shake. Beta III already has Timecycle and Classic/Remaster presentation. Effects require individual review; AO/explosion surface lighting has MSAA/depth restrictions in the reference. |
| 24 | Audio restoration alternatives | Beta/teaser sound banks, police radio, restored cutscene dialogue/subtitles, beta stations and buskers. Beta III already owns corresponding restoration/radio/busker packages. Source declarations reviewed; audio was not fetched. |
| 25 | Engine and quality-of-life | 30 Hz game logic decoupled from rendering, GPS/radar zoom, photo mode/gallery, controller prompts/deadzones/vibration, focus handling, regeneration up to 50, distant lights, configurable spawn ranges, full-map LOD and FusionFix adaptation. Source features, not map assets; substantial ports should be assessed separately. |
| 26 | Mod framework and tools | Priority-based Mod Loader, live resource refresh, grouped selections, Classic/Story/Demo profiles, native extensions and trainer. Beta III already has package switches and save separation. This is a different framework and would be a separate architectural decision. |

## Evidence and limits

- Runtime map ownership was read from the bundled `data/gta3dmap.dat`; matching DFF/TXD names were compared with the GTA3D map archive and retail fallback. Shared/vehicle/sculpture packages can own different names or higher-level variants, so their presence is assessed from our package docs as well.
- The reference's current City & Roads grouping describes 39 components. A visible group is not one independent map: several entries depend on one another, and several select alternative variants for the same resources.
- 70 declared Portland Final/City asset hashes already match the map archive exactly. Many remaining differences are repairs, variants or merged content; a hash mismatch is not a request to replace them.
- No reference code was executed. No candidate was merged. All in-game tests and visual acceptance remain with the maintainer.

Suggested first selections: **1, 2, 3, 4 and 5**, followed by **6 and 7** if their visual variants are wanted. Select by ID; each accepted candidate still needs its assets and a focused compatibility comparison before integration.

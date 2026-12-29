# Beta III 0.3.0 completion

The maintainer approved the seven map candidates from the conversation summary, not the entire reference catalog. No game was launched; gameplay, camera and visual acceptance remain with the maintainer. This build is staged locally, not published.

## Integrated content

- **BetaMap:** Bedford Avenue E3, Bedford Point roads, Torrington Police Headquarters, Shoreside/airport, Staunton waterfront/buildings, early subway artwork and E3 elevated railway. Selected visual assets were retrieved using exact HTTP ZIP ranges from [Open Beta R8](https://github.com/darkcenturies/race-n-chase/releases/tag/open-beta-win64-1.0-R8); no complete release, music, executable or plugin was downloaded. Railway texture reconstruction uses validated local retail copies and the required visual literal spans. There are 31 models, 21 merged dictionaries, five approved placement files and 23 named collision records. Model IDs are rebound by current names. Existing campus, casino, Portland terminal and terrain repairs are preserved.
- **Newport compatibility:** the new E3 `block4_scraperl0` includes the old three skybridges. Exactly 16 triangles per bridge are removed to retain the earlier requested behavior. Named collision overlays are filtered consistently. The later legacy Newport archive is prevented from overwriting the E3 tower while BetaMap is On; Sculpture remains independently available with BetaMap Off.
- **Claude:** `Claude_Beta_Final.blend` replaces only Shead and its head raster. The edited image assigned inside the blend, including packed texture-paint changes, is authoritative; the external PNG never overwrites it. Fifteen body geometries, skeleton, frame transforms and atomic attachments remain byte-identical. Both player and playerp are updated and the head's mirrored UV sampler is retained. Exporter/source hashes prevent stale exports.
- **Liberty sculptures:** the smaller reference sculpture is extracted as a 656-triangle part and appended beside the existing Face of Liberty model. The original large sculpture/building and rasters remain intact. Private material aliases avoid texture conflicts; both sculptures have a combined 2,576-triangle collision record. Sculpture Off restores the retail record without changing other beta-map collisions.
- **Installer / issue #3:** complete unmodified re3 data folders are supported without GTA3.exe. Source roots, executable/subfolder selections and unambiguous parents are recognized. Compatible source differences are accepted only when every reconstructed output retains its exact size/hash. The launcher preserves preferences when changing sources and supports Repair, PrepareOnly and NonInteractive. [Installer guide](installer.md).
- **Loading:** all 25 numbered screens use the supplied SP:RP Blue Loading Screens. The source has no number 24, so loadsc24 aliases source loadsc25. Three island-transition textures use SP:RP artwork too. The supplied E3 greyscale textless mainsc1.txd replaces the old betaloadingsc1.png and the loadsc0/mainsc1/mainsc2 resources. The beta selector can now use every numbered screen.
- **Weapons:** the selected upstream weapon overlay contains `uzi_all`. It is installed under a new Beta weapon textures / WeaponTextures switch. No separate Colt texture was found in that overlay; weapon meshes and gameplay statistics are unchanged. Vehicle wheels share misc.txd, so four named-raster variants prevent either package from controlling the other.

## Beta experience ownership audit

| Option | Result |
| --- | --- |
| Player skin | Existing choices retained; Beta selects the updated Claude assets. |
| Graphic style | Existing Modern/Classic/Remaster behavior retained. |
| On screen logo | Existing independent HUD/logo gate retained. |
| Beta missions and vehicles | Darkel SCMs, save profiles and protected vehicles retained. |
| Traffic crimes and police reports | Existing owner and callbacks retained. |
| Beta vehicles and names | Existing vehicle set retained; wheel rasters isolated from beta weapon textures. |
| Beta weapon textures | New stable feature ID 43; default On; independently saved under BetaExperience. |
| Beta peds | Existing ped/LCS boundaries retained; Claude is not put in this package. |
| Beta map | Owns all seven added map groups, placement/collision/texture dependencies and alternate visibility behavior. |
| Beta characters and police | Existing actor/head bindings retained; Claude remains separate. |
| Claude beta and alpha outfits | Owns final user head and edited Blender image; Alpha remains unchanged. |
| PS2 character animations | Existing native IFP package retained. |
| Restored dialogue and sounds | Existing material and audio choices retained. |
| Beta radio stations | Existing station ownership retained; no radio files fetched for this update. |
| Street musicians | Existing models, clips, instruments and audio retained. |
| Beta weather and lighting | Existing supplied Early Weather retained. |
| Classic PS2 lighting | Existing independent light profile retained. |
| E3 HUD and mission markers | Existing HUD rasters, pager, portraits, marker/number colours and beta-red Wasted/Busted retained; does not control world weapon textures. |
| PS2-style menus | Existing independent menu layout/background retained; main MULTIPLAYER label stays uppercase. |
| Beta landmarks and sculpture | Both Liberty sculptures and their collision; explicit E3-map tower precedence resolves the tower overlap. |
| Beta intro and loading screens | Owns complete loading set, island splashes, startup artwork and existing intro assets. |
| Explore multiplayer maps | Existing exploration sessions retained; normal beta map remains suspended there. |
| Free flight / tools / destructible aircraft / gesture | Existing independent behavior retained. |

Extra addons remain independently gated by the Beta III master. TrainWindowLights stays default Off, changes live, and requires the beta vehicle package. The INI organizer now preserves that selection as well as the new weapon-texture option. Existing stable feature IDs are unchanged.

## Validation and deliverables

Windows x64/D3D9/OpenAL Release build; verified bundle reconstruction; Python source/asset/placement/collision/loading/texture tests; production native preference/routing, train and Chinatown-door tests. Native librw parses, clones and destroys all 31 imported map models and both Claude models without launching the game. Production preference tests cover all four wheel/weapon combinations, master Off, persistence, Newport precedence and existing package fallbacks.

The final run additionally covers real Windows PowerShell/.NET installer execution in PrepareOnly mode, compatible/incompatible re3 source fixtures, Unicode path/preference preservation, both sculptures and record-level collision ownership. Build/test counts are recorded with the local release verification logs. Game testing remains pending by design.

Final verification: **112 Python tests: 111 passed, one maintainer-source fixture skipped**; **3,827 bundle resources** reconstructed and verified. Native production option/record routing, train/door tests and native statue/Claude load/clone/destroy checks passed. Seven Windows installer tests passed without starting the game.

The playable build is `artifacts/re3beta-win64-selettore/re3.exe`. Clean release staging and its ZIP use `artifacts/releases/Beta-III-v0.3.0-windows-x64`. Source inventories are `beta-assets/rnc-map-integration.json`, `beta-assets/claude-head-v030.json`, `beta-assets/loading-final.json` and `beta-assets/beta-weapon-textures.json`.


## Final 0.3.0 corrections

- Restored the original Face of Liberty area while retaining the added small statue. Both meshes share one static LOD0 atomic: separate LOD0 atomics previously replaced one another in the static model loader. Existing collision coverage for both statues is retained.
- E3 HUD and mission markers now makes the default blue cylindrical mission-entry markers red. Custom marker colours, transparency and pulsing remain unchanged; disabling the option restores blue.
- The opening cutscene resolves its PLAYERX actor to the selected Beta Claude playerp model and texture when Beta Claude is active. Other skin selections and cutscene actors retain their original resolution.
- Verification: production-helper native checks cover marker colours and intro actor selection; asset checks verify one static atomic, original geometry preservation and both statue collisions. In-game verification is left to the user.

- Intro assertion correction: special-model streaming preserves the PLAYERX script/IFP identity while selecting playerp archive geometry and textures. A native regression executes the production request function and checks the identity/resource separation for Beta On and Off.

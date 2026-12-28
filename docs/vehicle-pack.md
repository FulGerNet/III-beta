> For the next release, [beta-options.md](beta-options.md) and beta-assets/next-beta-integration.json supersede the historical five-car preservation policy below. The updated package replaces 29 existing non-Darkel vehicles and their texture dictionaries. Mission vehicle resources remain unchanged. Two broken source texture references are repaired: Carrier uses its matching body raster and the limousine recovers the original Stretch atlas under the expected material name.

# Additional beta vehicle pack

The supplied pack contains 33 DFF models. The integration adds 26 models to the separate beta archive and preserves seven existing replacements. Recovered community texture reconstructions now supply 49 previously unresolved texture names across 14 vehicle dictionaries. Model appearance has been tested by FulGerNet; the current material and texture corrections have been approved in gameplay testing by the maintainer.

## Vehicle mapping and material corrections

| Supplied DFF | Archive slot | Result | Window tints | Reflection corrections | Prelight vertices | Material-colour flags |
| --- | --- | --- | --- | --- | --- | --- |
| `ambulan.dff` | `ambulan.dff` | added | 25 | 156 | 0 | 20 |
| `armour.dff` | `securica.dff` | added | 18 | 111 | 0 | 0 |
| `armytruk.dff` | `barracks.dff` | added | 3 | 103 | 0 | 0 |
| `astrovan.dff` | `moonbeam.dff` | added | 22 | 149 | 0 | 0 |
| `beamer.dff` | `beamer.dff` | preserved existing model | 0 | 0 | 0 | 0 |
| `buggy.dff` | `bfinject.dff` | added | 3 | 70 | 0 | 0 |
| `bus.dff` | `bus.dff` | added | 6 | 86 | 0 | 0 |
| `cabbie.dff` | `cabbie.dff` | added | 16 | 145 | 8996 | 2 |
| `carrier.dff` | `blista.dff` | added | 22 | 143 | 0 | 0 |
| `chopper.dff` | `chopper.dff` | added | 0 | 11 | 0 | 2 |
| `coach.dff` | `coach.dff` | added | 0 | 115 | 0 | 0 |
| `dodo.dff` | `dodo.dff` | added | 11 | 68 | 0 | 12 |
| `eldorado.dff` | `esperant.dff` | added | 12 | 120 | 0 | 0 |
| `firetruk.dff` | `firetruk.dff` | added | 10 | 174 | 0 | 0 |
| `freight.dff` | `linerun.dff` | added | 10 | 110 | 0 | 0 |
| `garbage.dff` | `trash.dff` | added | 10 | 62 | 0 | 0 |
| `humvee.dff` | `patriot.dff` | added | 18 | 139 | 0 | 0 |
| `icecream.dff` | `mrwhoop.dff` | added | 24 | 71 | 0 | 0 |
| `intrepid.dff` | `kuruma.dff` | added | 18 | 135 | 0 | 0 |
| `limo.dff` | `stretch.dff` | added | 18 | 170 | 0 | 0 |
| `luton.dff` | `luton.dff` | preserved existing model | 0 | 0 | 0 | 0 |
| `nova.dff` | `peren.dff` | added | 23 | 234 | 0 | 0 |
| `pickup.dff` | `bobcat.dff` | preserved existing model | 0 | 0 | 0 | 0 |
| `polboat.dff` | `predator.dff` | added | 3 | 24 | 0 | 0 |
| `police.dff` | `police.dff` | preserved existing model | 0 | 0 | 0 | 0 |
| `reliant.dff` | `manana.dff` | added | 10 | 169 | 0 | 8 |
| `riviera.dff` | `idaho.dff` | added | 10 | 176 | 0 | 4 |
| `subway.dff` | `train.dff` | added | 0 | 18 | 0 | 0 |
| `swatvan.dff` | `enforcer.dff` | preserved existing model | 0 | 0 | 0 | 0 |
| `tank.dff` | `rhino.dff` | added | 2 | 33 | 0 | 0 |
| `taxi.dff` | `taxi.dff` | preserved existing model | 0 | 0 | 0 | 0 |
| `testeros.dff` | `cheetah.dff` | preserved existing model | 0 | 0 | 0 | 0 |
| `transit.dff` | `rumpo.dff` | added | 18 | 209 | 0 | 8 |

## Glass and Cabbie lighting

The early models use maximum reflection coefficients even for transparent white window materials. The integration reduces window reflections and tints neutral white glass while preserving its original alpha. The remaining washed-out bodies, bumpers and wheels also use excessive reflections. The imported pack now uses distinct upper bounds for paint (0.25), windows (0.2), matte textured surfaces (0) and trim (0.12), preserving material colours, paint markers and alpha. Geometry material-colour modulation is explicitly enabled, so removing reflections cannot disable authored panel colours. The seven pre-existing replacements are unchanged.

Cabbie additionally contains constant RGB (70,70,70) prelighting on 8,996 vertices. librw adds this to the dynamic illumination, contributing to the washed-out body. This redundant RGB contribution is cleared while preserving vertex alpha, mesh topology, normals and UVs. The same surface-specific reflection profile is applied throughout the newly imported pack. No geometry, handling or collision is changed.

The normalizer is `utils/fix_beta_vehicle_materials.py`; `vehicle-material-fixes.json` records before/after hashes and edit counts. Original download hashes remain in `vehicle-pack.json`; `packaged_sha256` identifies corrected models. The bundled model assets are the distribution source of truth and survive source regeneration.

Existing exact-name texture reuse from earlier integration is retained. Derrick Keno's reconstructed TXD/TGA textures from [page 54](https://gtaforums.com/topic/709116-wipiii-gta-3-beta-cars/page/54/#comment-1070143836) and [page 55](https://gtaforums.com/topic/709116-wipiii-gta-3-beta-cars/page/55/#comment-1070146055) supply the recovered textures. Only names required by the 26 added models are appended, preserving existing texture payloads. TGA images are converted to native D3D8 BGRA textures with mipmaps; Esperanto uses matching native entries from `eldorado.txd`. `recovered-vehicle-textures.json` records additions per dictionary.

Three references remain unresolved because the reconstruction pack explicitly excludes Tank and Police Boat: `tankbits64` (Rhino), `weath_board64hv` and `wood02` (Predator). No substitutes are invented. The downloaded `testeros.txd` is not installed because the existing Cheetah replacement is preserved. These are community reconstructions, not recovered official beta TXDs. No handling files accompanied the DFF download; GeneralSteve93's Hum Vee handling credit is preserved without applying an absent handling file.

## Testing

Compilation, bundle reconstruction, material alpha preservation and unchanged mesh data are checked locally. In-game testing of the current fixes is left to FulGerNet. Check glass and Cabbie appearance in daylight and at night, along with moving parts, passengers, damage and collision.

Run `artifacts/re3beta-win64-selettore/re3.exe` with Beta On. Slots retain their existing game names, including beta display-name overrides. New Darkel missions still require a new game.

## Credits

darthvader20011 — texture editing; Jeansowaty — texture editing, model provider; Aztecas_5 — modelling; CasualSergiu — texturing; ToyGT_one — for video; GeneralSteve93 — Hum Vee handling edit; TheN00ster — texturing; Son Of Big Boss — modelling.

See [CREDITS.md](../CREDITS.md) and the [supplied notice](../beta-assets/credits/Vehicles.dff%20Files/README.txt).

## Maintainer workflow

The checked-in bundle includes the model additions and material corrections. Installation does not require the original external DFF folder. `prepare_beta_assets.py` retains the bundled DFFs and dictionaries during regeneration, and `beta_bundle.py export` preserves the vehicle report and pack credit notice. The initial importer refuses to overwrite an existing report or archive members.

## Historical BetaCarsInActionWIP selective integration

The new source archive contains 35 DFFs and 34 TXDs. The default bonus Stallion is also available separately. Integration keeps every previously bundled beta mesh byte-for-byte and adds these five replacements under the existing **Beta vehicles** package:

| Source | Retail slot | Collision | Handling |
| --- | --- | --- | --- |
| Boxsta | Stinger (Shark name) | matching donor | donor BOXSTA, mapped to STINGER |
| Beamer | Sentinel | matching donor | existing SENTINEL, shared with the separate Beamer |
| Luton | Mule | matching donor | donor LUTON, mapped to MULE |
| Viper | Banshee (Rumbler name) | matching donor | donor VIPER, mapped to BANSHEE |
| PreReleaseStyledStallion, default variant | Stallion | existing retail | existing STALLION, shared with Panto |

Only textures referenced by each new model are packaged. The Sentinel's `sentinalbody64`, absent from the source TXD, is retained from the original game; the Viper's missing `carundera64` comes from the donor's shared textures. Existing lighting normalization is applied only to the five new meshes.

The donor also supplies the last three unresolved textures on existing beta vehicles: `weath_board64hv` and `wood02` on Predator, and `tankbits64` on Rhino. Every pre-existing raster remains byte-for-byte identical. Existing vehicle handling and collisions are retained: the pack uses different model variants, and importing its entire IDE/COL/handling tables would overwrite already integrated vehicles or conflict with existing IDs. Shared Sentinel/Beamer and Stallion/Panto handling is explicitly protected. Wheel model changes are limited to the two new Sentinel and Mule replacements.

Brigham and tanker have no corresponding unmodified retail slot; they are retained as local sources rather than assigned to unrelated vehicles. Existing beta replacements, alternate Stallions, the global colour palette and external car-sound loader configuration are not imported. No new mod switch or vehicle ID is introduced. VehiclePack-off reconstructs retail rows for the new replacements.

Authors are credited in [CREDITS.md](../CREDITS.md) and all in-game language variants, with one entry per name. The reproducible importer is `utils/integrate_bcia_wip.py`; `beta-assets/bcia-integration.json` records source hashes, mappings, preserved mesh hashes, texture provenance and affected resources. Gameplay testing has been approved by the maintainer.

## Beta Rhino entry fix

The imported Rhino has `door_lf_dummy` but no `door_rf_dummy`; the original Rhino has both. Entry can select the right-hand side, while damage status still reports that absent door as intact. `CAutomobile::OpenDoor` previously passed that null frame to the RenderWare object iterator and door rotation code.

`IsDoorMissing` now checks whether the corresponding frame exists as well as its damage status. Direct door-opening and rotation calls also return safely for absent frames. Existing hatches and retail vehicle doors keep their normal animation and damage behavior. The beta mesh, textures, handling and collision data are unchanged.

`utils/vehicle-door-tests` compiles the three production methods into a native regression fixture. It checks missing-side entry, direct rotation, existing hatch opening/closing and retail/detached door behavior. Gameplay verification has been approved by the maintainer.

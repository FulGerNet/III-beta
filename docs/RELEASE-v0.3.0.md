# Beta III 0.3.0 preparation — SP:RP Beta Expansion

This is the preparation branch state for maintainer gameplay testing, not a published release or gameplay approval.

- Hezkore upstream master merged through `5f84f8d3` (38 commits after `21737abc`). Local changes were preserved first in `0d50a201`, followed by merge `b6113c51`. Fork documentation and translated Beta III strings are retained; changed upstream GXT keys are merged into all applicable bundle variants.
- PS2 main/pause menu rows, labels, value columns and tabs fit the panel. Stats use its interior viewport. The supplied Beta III logo appears in the main menu's upper right, with its original aspect ratio, and is absent while paused.
- Credits scroll automatically at a slow wall-clock pace, support manual adjustment, and show names in gold and contributions in blue, with two-line text support. SP:RP Team, tecvalkyrie, AlexMoreau888 and rebeldavid2010 receive special thanks at the top.
- SP:RP models and textures are assigned to existing options. See [integration notes](sprp-integration.md) for all compatibility repairs and the collection runtime boundary.
- The misplaced stadium tree is removed by its exact instance.

In-game validation is left to FulGerNet. Check main/pause menus across languages and aspect ratios; credit readability and scrolling; stadium, campus, casino and Portland collision/LOD behavior; traffic on the new roads; cutscene heads and musician animations; HUD/pager/loading textures; package restart and Off fallback; existing classic/Darkel saves. No release tag is created automatically.

## Automated validation

- Windows x64/D3D9/OpenAL Release build succeeds; 3,792 bundle resources verify and install in `artifacts/re3beta-win64-selettore`.
- Python suite: 91 tests, 90 pass and one maintainer-source fixture is skipped. Includes nine SP:RP integration checks, four concept-car removal checks and 3,150 native IFP pose samples from the existing animation regressions.
- librw parses 1,412 installed DFF files: 1,347 map, 54 beta, four story-character, four Darkel actor/prop, two Claude models and the wheel file. Native material lookup also checks the real weapons and selected street furniture; all 69 lookups resolve.
- Production PS2 tab navigation tests pass for mouse/controller, disabled pages, binding/progress guards, click-release ownership and theme Off.
- Production options tests pass, including the new SP:RP file gates and story-character archive ownership, restart semantics and master Off fallback.
- Production collision loader accepts the supplied large stadium record and rejects malformed/truncated files. Imported map collision records have unique names, finite vertices, complete payloads and in-range triangle indices.
- Production saved-vehicle resolver tests pass for the removed addon slot, valid car/boat IDs, the Dodo, incompatible classes, nonvehicle IDs and out-of-range indices. Both pool and garage restoration use the resolver.

The import inventories all 313 supplied files and selects 77 distinct meshes. Texture-only character groups and overlapping source variants are tracked separately in the machine-readable report.

## Final concept-vehicle removal

The concept Bug/Beetle is removed entirely from the current package, its data templates, text/credits and asset regeneration path. The retired internal feature ID stays unused; other package IDs are unchanged. Old saves referencing missing vehicle models use a retail fallback, including garage records. See [SP:RP story and weapon status](sprp-script-status.md) for what the collection's weapon and script files currently do.

## SP:RP regression fixes and story build

- Restore the complete MISC weapon/wheel texture dictionary; isolate the map road atlas from shared generic textures.
- Restore our four buskers exactly; retain SP:RP Early Weather and upstream joystick behavior.
- Preserve all six existing Darkel missions and add Cold Reception / Twenty Suits with supplied dk01/dk03 animation, camera, voice and timed dialogue resources. Magnum, minigun and cane remain props.
- Merge SP:RP story changes and the 13 guarded Paramedic/Marty patch blocks into the 86-entry campaign. Existing saves keep their original SCM; the merged campaign requires a new game.
- Automated validation: 90 Python tests pass, one source-fixture check skipped; native mission-state, package routing, save-profile/session checks and native material resolution are run locally. In-game verification remains with the maintainer.

## Final 0.3.0 presentation and map corrections

- Additional Darkel jobs share the existing series unlock after The Getaway (JM6).
- Correct omitted IDE flags (27 records) and the missing lamppost2 damage-LOD range. The production loader initializes all optional flags and unused distance slots; malformed model counts/IDs are rejected.
- The three terrain meshes at the north Portland tunnel exit have explicit reverse-winding render faces and longer visibility ranges. Their collision, vertices, UVs and textures remain intact; this works without EXTRA_MODEL_FLAGS.
- PS2 map help uses only its own footer and preserves controller zoom input. Credits have plain gold/blue text, a BETA III by FulGer heading and separate SP:RP/general sections.
- Portland elevated-train windows glow white from 20:00 to 05:59; day materials, bodywork and the other subway trains are preserved.
- World sprites use the camera's actual perspective projection in both 4:3 and widescreen. Classic/PS2 is the fresh-install default; motion blur is Off and Classic mode no longer forces it.
- Claude's head cap is shorter and rounder with a lower side/back hair taper. Native skeleton, neck, fifteen body meshes and other texture rasters are preserved. The source atlas and geometric recipe are retained.

See [the final fixes and reference comparison](release030-fixes.md). Automated rendering checks do not replace the maintainer's in-game visual pass.

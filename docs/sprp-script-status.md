# SP:RP story and weapon status

## Active in Beta III

The existing Maru89/Beta Cars in Action mission script remains active when the Beta missions and vehicles option is enabled. `data/main.scm` is still 662,055 bytes, SHA-256 `9a6078e6a1c26ca8e4483c8bb8fc062cdd77580a5d205c416c92df847e6869a4`. The SP:RP import did not replace it or merge new mission bytecode into it. Classic/Darkel save profiles remain separate.

SP:RP contributes imported map/character/vehicle/HUD/loading assets under the existing options. IDE model definitions, IPL placements, COL collision records and campus path nodes are map/asset data; those changes do not activate the collection's missions.

## Darkel weapon assets

| Source model | Beta III ID | Current status |
| --- | --- | --- |
| `aw_magnum` | 5400 | Model, matching texture and collision registered as an object. |
| `aw_minigun` | 5401 | Model, matching texture and collision registered as an object. |
| `gun_cane` | 5402 | Cane/cutscene prop, texture and generated mesh collision registered. |

These are not new usable weapon types. No inventory slot, firing implementation, damage/ammunition behavior, pickup, AI weapon logic or new weapon animation binding has been added. `betadk.tbl` contains the donor's weapon parameters but is not consumed by Beta III. The source definitions use IDs 5584/5587; the imported graphics use safe free slots inside this engine's existing model table instead. Registering a model does not register a weapon.

The collection also supplies `dk01` and `dk03` animation/camera/dialogue resources (`.ifp`, `.dat`, `.wav`, `.lines`). They have not been connected to Beta III's mission and cutscene triggers. Adding playable weapons and those missions is a separate native-code/script integration task.

## Why the collection scripts were not copied over

The two supplied replacement mission scripts are each 606,553 bytes, but differ from one another and from the active Beta III script:

- Beta Story Cars: SHA-256 `febcf23d1f008274b102710d78441030ee7b8f096cd80060364169376c57bba9`.
- Campus Story Heights: SHA-256 `7996728a650bf7c15ff7082774e79b385853f13516aa6ca64a115385dd24147f`.

Only one `main.scm` can be loaded. Replacing it wholesale would replace the current campaign rather than combine the contributions.

Beta Paramedic provides seven XML binary-patch blocks and Marty Chonks Payphone six. Each block specifies an offset, an expected SHA-256 and replacement bytes. They depend on the exact script version and a collection patch loader; Beta III does not apply these patches. Their branches, jump addresses, globals, models and save compatibility need checking against the intended mission script before merging.

Collection XML manifests describe package selection/dependencies; copying them does not add a loader to re3. The external trainer DLL, collection-specific manual reload/RC antenna configuration, source dialogue changes and story modules have not been activated by this import. Their source inventory is retained in `beta-assets/sprp-integration.json`. Existing independently implemented Beta III features continue to use their current code/assets.

## Removed concept car

The concept Bug/Beetle is removed from the current Beta III package: mesh, TXD, collision, IDE/handling/colour records, text labels, attribution for that removed asset and regeneration instructions. Its former model slot 155 remains undefined. The internal feature slot 9 is a permanently inactive compatibility hole so all other package IDs remain stable. It has no menu text or selectable option.

Older vehicle-pool or garage records referencing an unavailable car model resolve to the original Idaho slot (Hachura with its beta vehicle replacement enabled). The pool slot, position and saved vehicle state remain loadable without requesting undefined model 155. Original game reference data and historical Git commits are not rewritten.

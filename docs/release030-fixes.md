# Beta III 0.3.0 final fixes

## Progression and compatibility

The six Maru89 Darkel missions remain unchanged. The two additional SP:RP jobs become available after **The Getaway (JM6)**, when the existing campaign starts `DARK_PH`. The original first-contact loop and saved completion global preserve that unlock after the pager finishes. The trigger layout is verified in both campaign revisions. Existing saves retain their exact legacy SCM; new games use the SP:RP/Maru89 merge. Early Weather and upstream joystick behavior are retained.

## Portland geometry and materials

GTA3D's IDEs omit 27 optional flag fields, including the pictured picnic table and several street objects. Previously `CFileLoader::LoadObject` passed uninitialized flags into additive blending, lighting, draw-last and depth-write settings. The native parser now initializes these values. Bundled records explicitly include zero flags. One lamppost definition also omitted its third distance; it is restored only after matching the existing prefix against the user's local original IDE.

The `ind_land089a/b/c` meshes surround the north end of Darkel's Portland tunnel. Explicit reverse-winding render triangles make their existing surfaces visible from both sides, with visibility extended to 300 metres. No collision, terrain vertex, material or UV is removed or displaced. The generated binmeshes match the triangle lists, and the change does not depend on the disabled EXTRA_MODEL_FLAGS configuration. `utils/fix_release030_assets.py` and `beta-assets/release030-map-fixes.json` retain the repair and hashes.

The earlier shared-generic TXD collision and truncated MISC dictionary are also repaired. Real weapon, lamp, phone and traffic-light materials are resolved by the native librw reader. Static data/material checks and native parser tests cover the fix; the screenshot location still needs the maintainer's in-game camera check.

## Reference repository

Inspected [Race'n'Chase at 7bc555b](https://github.com/darkcenturies/race-n-chase/tree/7bc555b), including its [scenery/terrain LOD handling](https://github.com/darkcenturies/race-n-chase/blob/7bc555b/src/modloader/api/SceneryHost.inc), engine patches and story tools. The source contains terrain/LOD preservation work, but I could not establish that it fixes the exact gap in the supplied screenshot. Beta III uses the local geometry/IDE repairs above; it does not merge that framework or download its music.

## Menu, sprites and train

The PS2 map page suppresses the standard map legend/back labels and draws one PS2 footer; shoulder-button zoom is no longer consumed by tab navigation. Credits have no per-name rectangle, with the FulGer heading, a gap, SP:RP thanks, another gap, then general credits. Gold author and blue contribution columns retain slow automatic scrolling.

World sprite scale is derived from the actual camera view window rather than a linear FOV ratio, including scope zoom and aspect changes. Fresh settings select Classic/PS2 and motion blur Off; Classic mode no longer forces strong blur. Personal explicit settings still override distributed defaults.

The early elevated-train mesh has 48 dedicated glass triangles. Only their shared untextured glass material is made white and bright at night (20:00–05:59), then restored immediately after each wagon render. Body paint, signs, day glass and other subway cars are unaffected. Native tests exercise both sides of each time boundary and shared-material restoration.

## Claude

The retained source UV atlas has a lower side/back hair taper. The head's upper 65 mm is gently broadened and its peak lowered by up to 15 mm. Sixty-six head vertices change; the eyes, nose, jaw, neck attachment, hierarchy, fifteen body meshes and non-head texture rasters remain intact. Source PNG, recipe and hashes are retained in `beta-assets/sources/claudebeta-head-v030`, `utils/prepare_claude_head_030.py` and `beta-assets/claude-head-v030.json`. This is an authored interpretation of the requested beta/Mafia reference, not a recovered original beta model. An offline Blender comparison is available in `build/claude-head-v030-preview.png`.

## Validation handoff

Release x64/D3D9/OpenAL build and full bundle reconstruction are performed locally. Python checks validate the complete source inventory, bytecode, cutscene timelines, exact old Darkel programs, map/collision integrity, head/body separation, defaults and material dictionaries. Native tests exercise IDE parsing, sprite projection, train time boundaries, PS2 input, package routing, save profiles, restart cleanup and the added mission state machine. The game is left closed for FulGerNet's gameplay/visual testing; no release tag is created automatically.

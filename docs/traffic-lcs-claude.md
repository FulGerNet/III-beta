# Traffic enhanced, LCS animation repair and Claude Beta head

## Traffic enhanced

**Settings > Beta III Options > Traffic enhanced: On / Off** is an immediate, persisted option, Off by default (`[Beta] TrafficEnhanced=0`). It is independent from Beta III On/Off and suspended in multiplayer-map exploration.

On sets and persists the normal re3 car-density slider to its maximum (3.4), then applies a district/time-dependent budget of up to 420 ambient cars. Busier zone densities and morning/evening rush hours raise demand; overnight demand is lower. The engine attempts up to sixteen spawns per logical frame, with 512 vehicle and 1,024 pedestrian pool slots, 2,048 audio entities and larger visibility lists. These are budgets, not guaranteed nearby counts: lane availability, streamed models, traffic already present and free driver slots still constrain generation. Mission traffic suppression remains effective.

Cars use normal road paths, lanes, collision tests, drivers and traffic-light AI. Spawn spacing is reduced while exact vehicle collision checks remain; the spawn/retention area grows and off-screen queues are retained longer. Drivers and passengers do not consume the sidewalk population's density quota. Free vehicle/pedestrian slots remain reserved for missions and emergency services. Off restores ordinary generation and cleanup rules; cars already nearby leave through normal cleanup. Retail replay packets only support one-byte indices: recording/playback are suspended while either enhanced option is active or oversized pool slots remain occupied, then resume when indices are safe.

## Pedestrians enhanced

**Settings > Beta III Options > Pedestrians enhanced: On / Off** is Off by default and persisted as `[Beta] PedestriansEnhanced=0/1`. On sets and persists the normal re3 pedestrian-density slider to its maximum (3.4), and adds up to six normal pedestrian-generation attempts per logical frame. District and clock determine an on-foot target up to 450 people. Normal sidewalk paths, collision and pool-space checks still apply; scripted density suppression is respected. Enabling either enhanced option forces its corresponding re3 slider back to maximum if lowered while active. Turning it Off leaves the slider at its current value for manual adjustment.

## LCS repair

The supplied models are weighted, single-geometry pedestrians. Correcting only frame serialization did not repair their skin bindings. `utils/retarget_lcs_peds.py` aligns the model and all sixteen inverse bind matrices to GTA III's animated bone axes, while retaining weights, UVs, triangles and textures. Animation associations for the addon are rebound by bone name on the actual clump. The report records retarget version 4 and updated hashes. The arm surface and elbow/hand offsets are also converted from the LCS T-pose to native relaxed arm directions; changing bind axes alone was insufficient. See `docs/restored-road-crimes.md`. The native IFP regression evaluates weighted vertex deformation at 3,150 samples across walk, run, female locomotion and idle clips. All 128 models keep their IDs; the static corpse/cutscene variants `jd_shot` (5307) and `salboot` (5323), which are weighted only to the root, remain available in the catalog but are excluded from ambient walkers. ForeverL's credit and the Off default remain unchanged.

## Newport towers and menu organization

Beta On replaces only the `block4_scraperl0` model (2182), placed at (238.968, -867.503, 102.713). Exactly sixteen triangles per skybridge are removed, 48 total; all remaining triangles, vertices, UVs, tower geometry and the courtyard remain unchanged. The retail collision record has no bridge surfaces and is preserved, alongside existing Beta collision restorations in the same COL. The distant LOD already has an open gap. The replacement archive loads only for Beta story sessions; Beta Off uses the original model and collision. Model/COL resources are distributed as deltas against the user's original files, and bundle regeneration preserves the integration. **Enhancements / Miglioramenti** now lives under **re3 Options**, including its Back navigation.

## Claude Beta extraction and cutscenes

`ClaudeBeta_da_modificare/` in the workspace contains the submitted Blender edit, the current archived `player.dff` and `player.txd`, checksums and Italian editing instructions. The head object is **Shead**. The latest head edit is integrated in both `player` and `playerp`; all 15 other geometries, skeleton matrices, atomic attachments and original TXDs remain byte-identical. `ClaudeBeta_aggiornato.blend` contains the edited head with its missing external image recovered from the original integrated TXD and packed into the Blender file. The submitted edit is preserved separately. The canonical source and conversion report record the updated source and member hashes.

All 128 LCS peds / 256 source files were verified against the normalized bundle and the installed IMG/DIR before the requested `da aggiungere` cleanup. No runtime resource depends on that download folder. Verification hashes are recorded in `build/lcs-source-cleanup-verification.json`; the integrated models, TXDs, definitions, report and ForeverL credit remain in the project and distribution.

Cutscene scripts request the separate retail `playerh` head, even when the body uses Claude Beta. With Beta actually loaded, the engine now clones the gameplay model's `Shead` geometry and renders it at the cutscene body's head transform. Textures come from the Beta head itself. Future edits to the exported gameplay head therefore also appear in cutscenes. Default/Alpha and other characters retain their existing heads. The Beta replacement is a rigid head following the body animation; it does not acquire the retail head's separate facial deformation rig. Clones have their own frames and are released on object cleanup/destruction.

## Verification

Windows x64 Release build; native hierarchy validation for all 128 converted LCS models; native animation traversal and geometry/UV preservation checks; archive roundtrip checks; production traffic-generation test for district/rush-hour demand, bounded work, mission suppression, pool reserves and Off; production cutscene-head tests for Beta-only selection, head transform, fallback and clone lifetime. These checks do not launch the game. Walking/running LCS peds, actual traffic density/performance, replay, and cutscene head alignment still require visual gameplay confirmation.

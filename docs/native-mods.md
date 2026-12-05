# Native FirstPersonIII and III Passengers adaptations

The supplied packages target the original 32-bit GTA III executable. Beta III integrates their functions in its own engine instead of loading the ASIs into the x64 build. The source packages are archived under the local, Git-ignored `beta-assets/sources/` collection. Distributed assets and notices are under `beta-assets/files/` and `beta-assets/credits/`; installation does not require the external `da aggiungere` folder.

## The First Person View for III

**Author: GeniusZ** (GitHub: GenisZ). [Original source](https://github.com/GenisZ/FirstPerssonIII). Original acknowledgments: **kenking**, GTA III reverse engineering; **Shagg_E**, animation framework and demo animations; **ilufir**, logo design; **DK and others**, Plugin SDK. Both original readmes are preserved in `beta-assets/credits/FirstPersonIII/`.

The native camera supports on-foot and in-vehicle views, mouse/controller look, a visible body with the head hidden during its draw, configurable field of view, optional animation head bob and aiming zoom. It suspends during cutscenes, replay, scripted cameras, death/arrest and native scoped-weapon views. Beta Off uses the existing camera. View settings do not alter saves.

Controls:

- **The normal camera-change binding** cycles into and out of first person alongside the other views, both on foot and in vehicles. This is **Back** on the standard PC controller setup and the configured camera key on the keyboard (C / Home in the supplied preset).
- First person is a dedicated camera mode, processed in the normal camera pipeline. Switching enters/leaves it directly, without interpolating through the player model. The crosshair and aim vector are centered while the mode is active.
- First-person selection carries across vehicle entry and exit, including the target change during the exit animation. Changing to another view updates the selection rather than reviving a stale first-person preference on the other side.
- **Settings → Beta III Options → Beta experience → First person view** controls FOV (50–110 degrees) and head bob. Selection uses the camera cycle, without a separate enable switch. FOV starts at 80 and head bob Off. Settings persist in the existing `re3.ini` under `[FirstPerson]`.
- Mouse and controller look use the engine's existing sensitivity and inversion settings. Vehicle look-left/right/behind actions are retained.

`anim/fps.ifp` and `fp_weapons.dat` are included unchanged in the asset bundle. All 32 animation names used by the source's animation table are present in the supplied 42-clip `fps` block. The animation adaptation adds weapon idle/sprint poses and synchronized firing, reload, throw and melee presentation overlays. Original gameplay animation callbacks, ammunition handling and hit timing remain authoritative. DAT fire points synchronize visual timing; DAT loop start/end values do not change gameplay loops. Native sniper/RPG aiming views retain their engine behavior.

The original plugin GUI, assembly patches, torso matrix hooks and per-car offset editor are not ported. The settings live in the native frontend. The camera and animation code are a native adaptation, not an identical binary port. Camera alignment, weapon placement and clipping across Claude variants and vehicles require in-game testing.

## III Passengers

**Author: Fire_Head**, as identified by the supplied filename and the [pack listing](https://libertycity.net/files/gta-3/114854-iiipassengers.html). The original plugin adds NPC passengers to traffic; it is unrelated to entering a car as a player passenger.

With Extra addons / Passengers On, 35% of eligible newly generated civilian traffic cars receive one or two seated civilian passengers, bounded by actual seat capacity, population target and the existing ped-pool reserve. Civilian taxis can receive passengers without applying their driver-specific model selection. Police, gang crews, scripted vehicles and buses retain existing behavior. Existing cars do not gain occupants retroactively. Passengers defaults Off. Its switch applies to newly generated cars and is also disabled by the master Beta III switch.

The native implementation is based on the documented function and re3's existing occupant APIs. The original plugin's exact probability and internal logic were not recovered. The supplied ASI is retained only as a local source reference. The recorded PE machine type is `0x14c` (x86); no supplied ASI is installed into the runtime package.

## Verification

The source inventory in `beta-assets/credits/extra-mods-source-files.json` records hashes and sizes before external-folder cleanup. Asset installation verifies manifest hashes. Compilation and archive reconstruction are verified locally; in-game camera, combat, vehicle and passenger tests remain pending with FulGerNet. No commit or push is performed automatically.

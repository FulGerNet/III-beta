# Beta III package options

Every switch controls a **package of related mods, resources and behavior**, rather than one individual mod or file. Future changes must keep each component under its owning package and verify both On and Off, including shared data, archives and text. Internal BETA_* IDs are stable because installed BFT1 templates store these numbers; never renumber or delete them when regrouping menu options.

## Beta III Options

Beta III enables the selected packages. Off restores external retail data and suspends the extra addons, custom graphic style and on-screen logo without forgetting selections. Data-changing packages require a process restart. Darkel scripts use a separate save directory; start a new game to begin its missions.

## Beta experience (menu and INI order)

| Option / INI key | Package contents |
| --- | --- |
| Player skin / Skin | Claude Beta, Alpha or Final; additional outfits require the Claude package. |
| Graphic style / GraphicStyle | Modern preserves re3 preferences; Classic uses a 640x480, 4:3 presentation and PS2-inspired lighting; Remaster adds custom shaders, lighting and reflections. |
| On screen logo / OnScreenLogo | Logo beneath the radar while Show HUD is enabled. |
| Beta missions and vehicles / Darkel | Darkel missions, scripts, related population and School Bus, Panto, Luton, Beamer, Hachura, Police, Enforcer, Dyablo and Buggys. These vehicle models and textures are protected from the updated cars importer. Handling rows shared with retail-slot replacements are preserved too (including Hachura/Idaho, Dyablo/Infernus and Buggys/Kuruma). |
| Traffic crimes and police reports / RoadCrimes | Red lights, speeding and collision offences, radio reports and pedestrian reports to police. |
| Beta vehicles and names / VehiclePack | Updated BetaCarsInActionWIP models, their matching texture dictionaries, wheel definitions and compatible collisions/handling; existing dedicated beta vehicles and beta names. Darkel vehicles retain their package. |
| Beta weapon textures / WeaponTextures | Beta Uzi `uzi_all` raster found in the selected Open Beta weapon overlay. Independent of VehiclePack and E3Hud. Four prebuilt misc.txd combinations preserve vehicle wheel rasters and restore retail weapon textures when Off. Weapon models, damage and statistics remain unchanged. |
| Beta peds / BetaPeds | Existing 78 GTA 3D pedestrian replacements, overridden by seven early-beta variants from The Beta Collection: cas_man, ct_man1, fatfemale01, gang05, gang06, li_man2 and male03. Also includes rebeldavid2010's prostitute and prostitute2. Texture-only early variants retain their matching retail mesh. No late-beta variants or story actors are imported here. IDs and AI behavior remain unchanged. |
| Beta map / BetaMap | GTA 3D Portland, classic hidden packages and the existing bridge fixes, plus AlexMoreau888's Duncans, Ammu-Nation, Carson Hospital/ground and stadium at their corresponding Portland/Staunton placements. The supplied stadium collision replaces its matching record; shared map dictionaries preserve neighboring models' textures. SP:RP adds the assembled campus/district, casino, petrol advertisements and Portland buildings, with named collision overlays or generated mesh collision; see [SP:RP integration](sprp-integration.md). |
| Beta characters and police / Faces | Toni, 8-Ball, Maria, Luigi, associated textures and heads, and the pedestrian police texture. Luigi's beta head uses the native 19-bone facial rig for mouth animation. Story actors remain separate from Beta peds. |
| Claude beta and alpha outfits / Claude | Beta/Alpha model, texture and head resources; Claude Beta also supplies playerp. |
| PS2 character animations / PS2Animations | PS2 ped.ifp character animation dictionary. |
| Restored dialogue and sounds / AudioRestoration | Restored Asuka/Catalina dialogue and subtitles, Double Clef track and police radio. |
| Beta radio stations / BetaRadios | HEAD/LIPS beta station replacements. |
| Street musicians / Buskers | Musicians, instruments, performances, audio and automatic/manual spawning. |
| Beta weather and lighting / Timecycle | Beta timecycle; graphic styles may apply additional rendering adjustments. |
| Classic PS2 lighting / ClassicLighting | Default On. Flatter geometry lighting based on the SkyGfx PS2 material-lighting comparison, with existing librw PS2 modulation. Redistributes sun light into ambient fill without changing sky/skybox, fog, clouds, water or timecycle inputs. See [lighting notes](classic-lighting.md). |
| E3 HUD and mission markers / E3Hud | E3 HUD.TXD with SP:RP pager and portrait raster overlays, preserving every other original raster: weapon icons, crosshairs, pager and radar, plus red money, gold ammunition text (248,177,0), red 3D mission arrows and default cylindrical mission-entry markers, restored purple collision reward text and white location names with their original fade and black shadow. Never reintroduce a code tint on the icons. Internal PS2Hud remains a compatibility ID. |
| PS2-style menus / PS2Menu | Reconstructed PS2-style frontend: splash3 behind every panel, a seamless composition of the original fe2_mainpanel textures, seven working bottom tabs, left-side options and transparent illustrations from the supplied menu.txd. The supplied Beta III logo appears in the upper right of the main menu only, never during pause; option/value columns and tabs fit the panel. Default On; restart after changing this package. Independent of loading artwork and the HUD package. |
| Beta landmarks and sculpture / Sculpture | Newport towers and the Face of Liberty sculpture with their resources and collisions. This existing package remains independently selectable. |
| Beta intro and loading screens / Intro | Movies, loading screens, menu presentation and logos, independently of the in-game HUD. |
| Explore multiplayer maps / MultiplayerMaps | Five multiplayer maps as single-player exploration sessions; this does not add network multiplayer. |
| Free flight (noclip) / Noclip | Free movement without collisions using F6 or Back+A. |
| Cheats and tools menu / BirdsMenu | F5 / Back+B tools, cheats, spawn catalogs and previews. |
| Destructible aircraft / Airtrain | Destructible Airtrain and rocket interaction. |
| Middle finger gesture / Gesture | B/L3 gesture while stationary, on foot and unarmed; no new sound or pedestrian reactions. |

## Extra addons (menu and INI order)

| Option / INI key | Package contents |
| --- | --- |
| LCS Peds addon / LCSPedsAddon | 128 additional LCS appearances, streamed in rotation alongside existing pedestrians. |
| Passengers addon / Passengers | Passengers in ambient traffic vehicles. |
| Traffic enhanced / TrafficEnhanced | Increased zone/time-based traffic; sets car density to 3.4x at startup. |
| Pedestrians enhanced / PedestriansEnhanced | Increased population targets through BetaPopulation; sets pedestrian density to 3.4x at startup. |
| First person camera / FirstPerson | FirstPersonIII camera, associated weapon definitions and animations; **Off by default** for new settings. Existing personal choices remain saved. |
| Train night lights / TrainWindowLights | White elevated beta-train windows, halos and four environment lights per wagon from 19:00 to 06:59. **Off by default**; changes apply immediately and persist. Requires Beta III and Beta vehicles and names; subway cars and original headlights remain unchanged. |
| First person settings | FOV and head bob, stored in the engine's re3.ini [FirstPerson] section. |

The master Beta III switch gates these addons. Beta map and Beta peds are also suspended during multiplayer-map exploration.

## Configuration and maintenance

re3betamod.ini follows [Beta], [BetaExperience] and [ExtraAddons] in menu order, followed by [Game] DataPath. The shipped beta-defaults.ini uses the same layout. Legacy GTA3DMap/GTA3DPeds, PS2Hud, [Player], [BetaPackages] and previous section placements remain readable; new writes use BetaMap/BetaPeds, E3Hud and the correct sections. Personal settings override shipped defaults. The game initially chooses its language from the operating system; saved language choices remain available. Project documentation, installers and tool messages are English.

Regeneration order: update_beta_packages.py, fix_luigi_facial_rig.py, prepare_ps2_menu.py, prepare_e3_options.py, then the final selected integrations: integrate_rnc_map.py, prepare_claude_head_030.py, prepare_final_loading.py, prepare_beta_weapon_textures.py, prepare_feature_options.py, complete_liberty_statues.py, followed by the normal build/install. Final importers retain their selected sources. All installed resources are reconstructed from the bundled manifest without the incoming folders. Each importer must retain author attribution and validate texture coverage. The integration inventories are beta-assets/next-beta-integration.json, beta-assets/rnc-map-integration.json and beta-assets/liberty-statues.json; Luigi's binding report is beta-assets/luigi-facial-rig.json.

The Beta Collection was also checked for vehicle, timecycle, HUD and story-character alternatives. Its competing vehicle versions are not layered over the explicitly requested updated BetaCarsInActionWIP; its E3 HUD is already installed. No unrelated timecycle or late/story variant is enabled implicitly. The source archive includes alternative Infernus/Idaho variants and Brigham/tanker models without existing replacement slots; these are recorded rather than overwriting Darkel or assigning arbitrary new slots.

## Large collision records

The supplied stadium collision is 60,696 bytes (60,688-byte payload). The original collision loader's shared work_buff holds only 55,000 bytes. LoadCollisionFile now uses a per-record dynamic buffer, checks header and read lengths, and terminates the model name explicitly. Do not copy mod collision records into the shared scratch buffer. The native utils/collision-load-tests fixture exercises the production loader with the actual stadium record, both new/reused collision models, and truncated or unreasonable input. In-game verification still belongs to the maintainer.

## PS2-style frontend and multiplayer previews

The new frontend reuses existing PC menu actions, save confirmation flows, settings and translations. The seven bottom tabs are Stats, Load, Briefs, Controls, Audio, Display and Language. Stats/Briefs remain unavailable before a game exists. Click a tab, use L1/R1, Tab/Shift+Tab, or Left/Right on action rows. Settings rows retain Left/Right value editing. Enter/X selects, Esc/O returns, and Start resumes an active game. Tab changes honor pending-setting cleanup and are blocked during key assignment or non-interactive progress screens.

The Intro/loading package now uses betaloadingsc1.png for loadsc0, mainsc1 and mainsc2. The PS2-menu package owns only the menu presentation. Red3DArrow is a stable internal component owned by E3Hud; it no longer has a separate menu or INI switch. Beta peds includes the newly supplied fatfemale01.txd. These ownership rules prevent menu style from changing world markers or loading-screen selections.

Multiplayer now has Host game, Find game, Connection, Player setup and Explore maps pages with the corresponding donor illustrations. Host mode/map/player count, connection type and appearance selectors are presentation-only, session-local fields. Start/join/refresh/direct-connect actions show Unavailable and make no network calls. Explore maps retains all five working single-player arena entries. The PS2 menu style may be disabled without removing these pages.

The PS2 menu no longer draws or packages a main-menu logo. Donor full-page images contain opaque backgrounds and baked bars; preparation extracts transparent illustration mattes so the original panel corners and live tab bar remain functional. The four original corners are composed into a single texture to eliminate filtering cracks. Rendering and tab hit tests share PS2MenuLayout.h: the panel now occupies logical (30,52)-(610,432), with alpha blending explicitly restored after opaque 2D draws, a lighter body opacity and the tab row at y=414-432. A tab owns both press and release of its click, preventing accidental actions on the destination page. The reference screenshot guides layout rather than supplying a flattened menu image.

Verification: Python asset/pixel, label, ownership and routing checks; native tests execute the production tab-input method with scaled mouse coordinates, controller wrap, disabled tabs, focus cleanup and theme Off. Final visual and controller/gameplay verification remains with the maintainer.

## Classic presentation revision

Classic now resolves the completed frame through a 512x448 camera texture and bilinear upscale into a 4:3 viewport. This is a PS2-inspired presentation approximation, not hardware emulation or a claim about a beta build framebuffer. The PS2 colour wash keeps its original intensity. Motion blur defaults to Off and is no longer forced by Classic mode; an explicit personal motion-blur setting remains available. Modern settings remain scoped and restored, the frontend bypasses the resolve, and device-loss handling uses librw camera raster recovery. Existing PS2 alpha testing and material lighting remain active. No fabricated scanlines, chromatic aberration or SA radiosity are introduced. Technical reference: https://github.com/aap/skygfx .

E3Hud also owns white vehicle entry names, retaining their black shadow and fade. With E3Hud disabled the retail colour is retained. Footer overlays use independent x=64..576 margins inside the panel and end at its bottom y=432; rendering and hit testing share these bounds.

E3Hud owns the Wasted/Busted title colour too: both use the same beta money red (180,32,32), preserving their original fade and shadow. Switching E3Hud off restores the retail title colour after restart. The main menu's MULTIPLAYER label is uppercase in all language resources and text variants.

The Beta map package suppresses the two retail script-created Chinatown bank doors at x=1035.5625, y=-700.75/-699.375, z=15.3125 in front of the beta temple. Their script handles remain valid for campaign and save compatibility; rendering and collision are disabled when adding new or restored instances to the world. Retail map reloads restore both flags. The temple mesh and its entrance are unchanged.

The seven approved Race'n'Chase map groups belong to BetaMap: Bedford Avenue E3, Bedford Point roads, Torrington Police Headquarters, Shoreside/airport, Staunton waterfront/buildings, early subway artwork and the E3 elevated railway. Their 31 models, 21 dictionaries, five placement files and 23 named collision records retain existing SP:RP resources. The E3 Newport tower wins over the later legacy Newport archive only while BetaMap is active; its three previously removed skybridges remain removed. With BetaMap Off the independent Sculpture package retains its legacy tower variant.

Claude owns the submitted Claude_Beta_Final.blend head and the edited image assigned inside that blend, including packed texture-paint changes, for both player and playerp. An external PNG does not override those edits. Fifteen body geometries, the skeleton, frame transforms and atomic bindings remain unchanged. The new head retains mirrored UV sampling.

Intro owns all 25 numbered SP:RP loading screens, three island transitions and the textless E3 greyscale startup/main backgrounds. The supplied set has no loadsc24: that slot uses loadsc25 artwork under the correct texture name. loadsc0, mainsc1 and mainsc2 use the supplied greyscale mainsc1.txd. The PS2 menu's independently extracted background remains under PS2Menu.

Sculpture also owns the smaller reference statue beside Face of Liberty. It is appended to the existing model without replacing the large sculpture/building. Private rncsm_ rasters avoid altering the large sculpture's texture. Both statues contribute to one generated 2,576-triangle collision record. In the beta-map COMNBTM collision, a record-level template restores retail collision when Sculpture is Off while keeping unrelated BetaMap records.

Freecam belongs to Noclip: F7 or Back+X toggles a detached camera while the player remains in place. Enter on foot with player control; WASD/left stick moves, mouse/right stick looks, E-Q/RB-LB changes altitude, Shift/RT accelerates. Toggle off restores gameplay camera; reset, death and cutscenes release it.

Physical sector registration clips dynamic broadphase indices to the world grid in Add and RemoveAndAdd, preventing out-of-range sector access at world edges. The reported bridge assertion is guarded, but the originating entity and route still require runtime reproduction.

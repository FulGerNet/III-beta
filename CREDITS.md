# III Beta credits

Special thanks to **SP:RP Team**, tecvalkyrie, AlexMoreau888 and rebeldavid2010 for the beta model and texture collection supplied by AlexMoreau888. The 0.3.0 integration and variant decisions are recorded in [the SP:RP integration notes](docs/sprp-integration.md).

III Beta is maintained by **FulGerNet**. The integration combines contributions from several authors; their work remains credited to its respective creators. The attributions below come from local readmes, integration notes and credit strings in `utils/prepare_beta_assets.py`. Unverified attributions are explicitly identified.

## Engine and upstream project

- **Rockstar Games and the original GTA III teams** — original game, world, characters and assets.
- **The re3 team and contributors** — reverse engineering and engine development, including aap, Fire_Head, shfil, erorcun, Nick007J and Serge as listed in the original documentation. See the preserved [original README](docs/upstream/README.re3.md) and Git history for the complete history.
- **Hezkore and contributors to [hez-gta-re3](https://github.com/Hezkore/hez-gta-re3)** — starting fork and engine improvements.
- **aap and contributors to [librw](https://github.com/aap/librw)** — rendering implementation.
- **Authors of dependencies under `vendor/`** — audio, video and support libraries; retain their respective notices and license files.

## Integrated mods and references

| Mod / content | Authors and contributions | Attribution source |
| --- | --- | --- |
| GTA 3 - Beta Cars in Action | **Maru89**: Darkel missions and integration pack | `GTA3 Beta Cars and missions/readme.txt` |
| Panto and Luton | **qwerty213** | Maru89 pack credits |
| Beamer and Hachura | **Surya386** | Maru89 pack credits |
| School Bus | **X2X123** | Maru89 pack credits |
| Beta Police and Enforcer | **GTA Beta Version Mod team** | Maru89 pack credits |
| Sanny Builder scripting help for the Darkel pack | **ZAZ** | Maru89 acknowledgments |
| PS2 Mod: HUD, radar, pager and crosshairs | **Daser** | Local pack and integrated credits; the entire mod is not used |
| GTA 3 Audio Restoration: Asuka/Catalina dialogue, Double Clef FM and PS2 police radio | **VillageIdiot** (account **ViIIageldiot**); original audio by **Rockstar Games** | [Author page](https://www.nexusmods.com/gta3/mods/233), local `cut audio to restore/GTA3` pack |
| Beta Bobcat | **Nikey Laykov** | [Pack page](https://libertycity.net/files/gta-3/150289-gta-3-beta-bobcat-normal-and-lowered.html), already cited in integration notes |
| Beta Taxi | **v5 voltage, SanAndreasFan1992, Nikey Laykov** | Integrated asset-script credits |
| Beta Cheetah | **Author unverified** | Local `beta cetaah car` pack |
| Beta police officer texture | **Author unverified** | `beta policeman texture/Beta-GTAIII-Characters-COP2Texture.webp`, integrated through a patch to the original TXD |
| Beta Infernus | **Author unverified** | Local `beta infernus car` pack |
| Face of Liberty: Newport sculpture | **B_Smiles** | Local readme and [B_Smiles' Workshop](https://gtaforums.com/topic/892452-b_smiles-workshop/page/2/#comment-1070244611) |
| Street Musicians from Beta Version | **Rockstar Games**, original assets; **Voider Dev**, restoration | [Pack page](https://libertycity.net/files/gta-3/222554-street-musicians-from-beta-version.html), already cited in the notes |
| GTA III BUSKERS MOD for San Andreas: pose reference | **Pack author unverified**; the former single music track is no longer used | Local pack |
| Busker solo flute | **CarlosCarty**, CC BY 4.0 | [Quena Bamboo Flute Latin Loop 05](https://freesound.org/people/CarlosCarty/sounds/463716/) |
| Busker solo charango | **luis_audp**, CC0 | [charanguito.mp3](https://freesound.org/people/luis_audp/sounds/196012/) |
| Busker solo bongos | **MarleneAyni**, CC0 | [bongoes.wav](https://freesound.org/people/MarleneAyni/sounds/89608/) |
| Busker solo saxophone | **MonahanMusic**, CC BY 4.0 | [Sax Clip.wav](https://freesound.org/people/MonahanMusic/sounds/689297/) |
| Beta Timecycle | **Rockstar Games, Filipcreate** | [Pack page](https://gamemodding.com/en/gta-3/others/65395-beta-timecycle.html), already cited in the notes |
| Beta Intro | **Jordan15** | [Pack page](https://pl.libertycity.net/files/gta-3/170130-beta-intro.html), already cited in the notes |
| Promotion Loading Screens | **Author unverified** | Local `beta loading screens` pack |
| Claude Alpha | **Author unverified** | Local `alphaclaude` pack |
| Claude Beta | **Supplied model author unverified** | Local `claudebetatofix` pack; rig adaptation and player/playerp integration |
| Beta Tony and Eightball faces | **Attribution unverified** | Supplied `betaeightandtony` textures, also integrated into cutscene heads |
| Cleo Cheat Menu | **Birds** | Integrated credits and local `cleo` pack; functions adapted to re3 source |
| Destroyable Airtrain 1.0 | **Silent (CookiePLMonster)**; **Vadim M.** brought the beta feature to the author's attention | Supplied `destroyable-airtrain-10/ReadMe.txt` and [author's source](https://github.com/CookiePLMonster/Destroyable-Airtrain/blob/master/Airtrain/dllmain.cpp); native re3 integration, 15m rocket radius |
| Menu logo / `gta3betalogo_real.png`, in-game logo and weapon icons | **Artwork attribution unverified** | Images supplied with local project materials |

Other Darkel pack content, including Dyablo, Buggys, Novy and Xmags, is credited to the pack as a whole: its readme does not identify an individual author for each asset. Presence in the local collection does not imply integration; this list covers assets used by the preparation script and documented in the notes.

## Additional Vehicles.dff Files pack

Credits supplied by FulGerNet for the additional beta vehicle pack:

| Contributor | Role |
| --- | --- |
| **darthvader20011** | Texture editing |
| **Jeansowaty** | Texture editing, model provider |
| **Aztecas_5** | Modelling |
| **CasualSergiu** | Texturing |
| **ToyGT_one** | For video |
| **GeneralSteve93** | Hum Vee handling edit |
| **TheN00ster** | Texturing |
| **Son Of Big Boss** | Modelling |

The supplied folder contains only DFF models. Its texture-editing and handling credits are retained as supplied; no handling file was supplied and no Hum Vee handling edit is applied. Existing textures are preserved, with reconstructed textures appended as described below. Glass, Cabbie lighting and texture corrections are recorded in [the vehicle integration notes](docs/vehicle-pack.md). Original Rockstar assets remain credited above. The existing seven replacements keep their original pack attributions.

The supplied notice is preserved in `beta-assets/credits/Vehicles.dff Files/README.txt`. All eight contributors and roles also appear in the in-game credits.

## Recovered vehicle textures and beta radios

- **Derrick Keno / Derrick_Keno** — beta vehicle texture reconstructions, including matching native Esperanto textures and the Beta Texture Targa Pack. Sources: [TXD post](https://gtaforums.com/topic/709116-wipiii-gta-3-beta-cars/page/54/#comment-1070143836), [TGA post](https://gtaforums.com/topic/709116-wipiii-gta-3-beta-cars/page/55/#comment-1070146055). The integration adds 49 previously unresolved names to 14 dictionaries, preserving existing textures and seven existing vehicle replacements. These are community reconstructions; three Tank/Police Boat references remain unavailable.
- **Pedro Alvarez / Pedro1601 / PedroAlvarez1601** — **GTA 3 Beta Radios (Lite)**: Head Radio and Lips 106. The supplied WAV files are copied without re-encoding. The author's acknowledgments credit **ITRAVIC** (edited Carry Me Off), **ZomBear** (Lips 106 with GTA III Soundtrack Sampler), **Nikey Laykov** (GTA 3 Beta Radiostations V2 inspiration), **Vadim M** (army advertisement) and **Rockstar Games** (radio fragments).

Original notices and source links are preserved under `beta-assets/credits/GTA 3 Beta Radios (Lite)/` and `beta-assets/credits/Beta Vehicle Textures/`. Both authors appear in the in-game credits. Radio modifications apply with Beta On.

## FirstPersonIII and III Passengers

- **GeniusZ** (GitHub **GenisZ**) — *The First Person View for III*, original camera concept/source and supplied animation/configuration pack. [Source](https://github.com/GenisZ/FirstPerssonIII). Native camera and animation adaptation in III Beta.
- **kenking** — GTA III reverse engineering, credited by the FirstPersonIII readme.
- **Shagg_E** — animation framework and demo animations, credited by the FirstPersonIII readme.
- **ilufir** — logo design, credited by the FirstPersonIII readme.
- **DK and other Plugin SDK contributors** — Plugin SDK, credited by the FirstPersonIII readme.
- **Fire_Head** — *III Passengers / IIIPassengers*. Native ambient-passenger adaptation inspired by the supplied plugin; no claim that its exact internal logic was recovered. [Pack listing](https://libertycity.net/files/gta-3/114854-iiipassengers.html).

Original FirstPersonIII readmes and integration notices are preserved under `beta-assets/credits/FirstPersonIII/`; III Passengers attribution is under `beta-assets/credits/IIIPassengers/`. See [native integration notes](docs/native-mods.md) for scope and differences. The original ASIs are archived locally, excluded from Git and not loaded by the x64 engine.

## III Beta adaptations

The integration includes the data-folder selector, Beta On/Off mode, dedicated options, separate saves, engine adaptations and the animated civilian busker system. Musician animations are reconstructions from available references, not recovered official animations. Development was assisted by **ChatGPT**.

Thanks to everyone who believes in the project, tests it and contributes reports and fixes.

## Preserving attribution

Maru89's readme states that its pack's models are used with permission; that statement applies to that pack and does not provide a new general permission for III Beta. Preserve authors' readmes and terms when preparing a distribution. To correct or complete an attribution, open an [issue](https://github.com/FulGerNet/III-beta/issues) with the original source.

## LCS Peds addon

LCS Peds addon: **ForeverL**, author of the supplied **lcs_peds_by_ForeverL** pack. Original Liberty City Stories characters: Rockstar Games. All 128 supplied variants are integrated as additional models with independent IDs 5200–5327. No existing pedestrian model is replaced. Original pack identity and integration notice: `credits/LCS Peds/README.txt`.

## Restored multiplayer maps

Original multiplayer map assets: Rockstar Games. PC conversion/restoration: **Zmey20009**, *Multiplayer Maps / mp_modV2.3*, 26 November 2015. Only the five maps and their asset dependencies are integrated. Original notices: `credits/Multiplayer Maps/`. [Project](https://gtaforums.com/topic/735138-multiplayer-maps/) · [Attribution](https://gta.fandom.com/wiki/Multiplayer_in_GTA_III).


PS2 animations: supplied locally as `ps2 animation/ped.ifp`; original GTA III animation content by Rockstar Games. No additional author or version information was supplied. Integrated under Beta experience, On by default.


## GTA 3D Public Build 1 — Back to the Streets (3 January 2019)

Used for the independently selectable GTA 3D Map and GTA 3D Peds packages and the replacement Claude Alpha outfit appearance.

- Mr. Jago — leader.
- Sergiu — consultant.
- Son Of Big Boss — vehicle modelling.
- The Hero/aap — coding, map design, tool creation and file hosting.
- Fire_Head — particles and miscellaneous coding.
- Jinx, Derrick Keno and Dwaine013 — vehicle model and texture updates/fixes.
- guard3 — scripting and testing; Gamerjman19 — testing.
- //XP// — car colors.
- SpooferJahk — radio mixing and miscellaneous texturing.
- R4gN0r0K — trailer creation and art design.
- HM128 — HUD/frontend code and basic design.
- Kalvin — trailer creation and character/HUD texture help.

Original public-mod credits additionally name Silent (GInput, SilentPatch), Fire_Head (ParticleEx, IIITrainAnnouncement), and The Hero/aap (SkyGfx and related tools/plugins). Those external binaries are not imported by this integration. The full supplied ReadMe is retained and shipped as `credits/GTA3D-ReadMe.txt`. Source attribution: https://gtaforums.com/topic/740638-grand-theft-auto-3d/


## Beta Maria and Luigi

**rebeldavid2010** — **Beta Maria and Luigi** and **BetaCarsInActionWIP**. Author of the supplied Beta Maria and Luigi 3D models and textures (`BetaMariaandLuigi_by_rebeldavid2010`). Integrated as one selectable package in Beta experience. Maria uses the supplied early-beta variant; its alternate TXD is retained as a source alternative.

### BetaCarsInActionWIP

**adv_enture1995** — BetaCarsInActionWIP vehicle pack, with the contributor credited above. Only missing retail replacements and compatible support resources are integrated under the existing Beta vehicles package.

## Next-release package refresh

Updated BetaCarsInActionWIP vehicle assets: adv_enture1995 and rebeldavid2010. The Beta Collection supplies the selected early-beta pedestrian variants; individual source authors remain unverified. The two alpha-styled civilian women are by rebeldavid2010. Beta Stadium, Ammu-Nation, Carson Hospital and Duncans are by AlexMoreau888. Luigi's beta mesh remains credited to rebeldavid2010; its native facial-rig adaptation is an engine integration change.

Classic lighting research: aap's SkyGfx VC (https://github.com/aap/skygfx_vc), with the existing librw PS2 clamp-before-material path. The native ambient-fill mood profile is a new adaptation; it is not the SkyGfx ASI or recovered beta lighting data. See docs/classic-lighting.md for scope and source references.

## Final 0.3.0 map, artwork and Claude update

The seven selected map groups and beta Uzi texture are from darkcenturies' Race'n'Chase / Open Beta, with its GTA 3 E3 2001 Edition, GTA3D, SP:RP and community contributions. Upstream attribution is retained in `credits/Race-n-Chase/CREDITS.md` and `THIRD-PARTY-NOTICES.md`; source URL and integration inventory accompany them. Only selected visual assets and reconstruction metadata were downloaded.

Final Claude head geometry and texture: the maintainer's supplied `Claude_Beta_Final.blend`, including the edited image assigned inside the blend, applied to the existing credited Claude model while preserving its body and native rig. The external PNG is retained as a source reference rather than overriding packed edits. Complete blue loading artwork comes from the supplied SP:RP collection. The textless greyscale startup artwork comes from The Beta Collection's E3 loading-screen variant. Original contributor attribution remains with the respective source collections.

The smaller sculpture beside Face of Liberty is extracted from Open Beta's Portland City kb_scrap_6 variant; B_Smiles' existing large sculpture/building is retained. The integration adds private texture aliases and collision for both sculptures. Upstream and original sculpture notices remain included.

December 30 additions: GTA3D Back to the Streets supplies the beta baseball bat mesh and texture under the existing GTA3D attribution. Selected early tree textures and campus canopy shading come from Race'n'Chase / Open Beta R8 under the notices above. The bank-intro weapon attachments use only the maintainer's local original PLAYERX and colrob hand geometry and misc rasters; the existing Beta Claude and robber body attributions remain unchanged.

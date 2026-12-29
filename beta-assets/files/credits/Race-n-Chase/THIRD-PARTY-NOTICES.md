# Third-party notices

The [MIT license](LICENSE) covers only the original Race'n'Chase work listed there. It does not cover the assembled game. Upstream code, libraries, typefaces and Rockstar-derived artwork retain their own terms. Preserve the original notices when redistributing components.

## Code and assets

- The [dependency manifest](dependencies/dependencies.json) records source versions and SHA-256 checksums. The build downloads upstream archives and two [.NET SDK headers](https://github.com/dotnet/runtime/blob/v8.0.0/LICENSE.TXT), `metahost.h` and `mscoree.h`.
- Players supply their own GTA III data. The [Open Beta asset list](mods/open_beta/additions.json) identifies separately supplied Alpha weapon models and Uzi artwork, Canopy Shadows, Cartel Summer D, Petrol Advertising and the reconstructed magazine title. Original creators retain their rights. Some individual credits and reuse terms remain unconfirmed. Check redistribution rights before publishing.

## Release credits

See `credits.txt` in your download for that release’s notices. The [full credits](docs/credits.txt) preserve the original contributor list, license texts and component notes. For current defaults, see the [player guide](mods/open_beta/Read%20Me.txt).

**techvalkyrie** (darkcenturies) leads Race'n'Chase. The project covers engine integration, mod profiles, E3 mission reconstruction, campaign and interface changes, conversions, testing and packaging.

## Open Beta

| Contributor | Work |
| --- | --- |
| Norbi (restoredguy) | Portland, northern Staunton, zones, water, distant scenery and garage placement. |
| rebeldavid2010 (rebeldavid, RomanianDavid) | Beta Recreations, early Maria and Luigi, heads and hair, the trailer robber, Claude variants and props. |

## Community contributions

### Models and scenery

**Alex Moreau (AlexMoreau888)** contributed Beta Claude, the blue radar, the Ammu-Nation frontage, E3 research, southwest Staunton streets and culling work.

**Mr. Jago and the GTA3D team** created [*Back to the Streets*, Public Build 1 (2019)](https://www.moddb.com/mods/grand-theft-auto-3d/downloads/build-1-back-to-the-streets). Open Beta uses their Portland scenery and pedestrian models. The Hero, Fire_Head, Kalvin, guard3, DimZet, Derrick Keno, Dwaine013, Jinx, Son Of Big Boss and the rest of the team worked on the world, code, textures, pedestrians, vehicles and scripts.

**FulGerNet (FulGer)** selected and packaged GTA3D pedestrians for [Beta III v0.2.0](https://github.com/FulGerNet/III-beta/releases/tag/v0.2.0). See [Beta III’s credits](https://github.com/FulGerNet/III-beta/blob/v0.2.0/CREDITS.md).

**GrimRipper** created the 2010 Beta Player Model. The authors and dates of some other character models remain unconfirmed.

### Sound and weather

- **Filip454 (Filipcreate)** contributed weather, water, particle, handling and sound work.
- **VillageIdiot (ViIIageldiot)** created *GTA 3 Audio Restoration*, including the PS2 police scanner and dialogue for Asuka and Catalina.
- **Pedro Alvarez (Pedro1601)** created *GTA 3 Beta Radios Lite*. **ITRAVIC** and **ZomBear** contributed radio edits.
- The original GTA III credits list **Bill Fiore** as Darkel. Open Beta’s new Darkel lines use Qwen3-TTS.
- **Fission9** recorded two thunder samples on Freesound, [534023](https://freesound.org/people/Fission9/sounds/534023/) and [581125](https://freesound.org/people/Fission9/sounds/581125/), both under CC0-1.0.

## Engine and tools

| Project | Contribution |
| --- | --- |
| [Hezkore’s hez-gta-re3](https://github.com/Hezkore/hez-gta-re3/tree/5f84f8d3f1ee1c7a81f82dd0b325726a69c96aaf) | Direct3D 9 engine base by Hezkore and the re3 team, including aap, erorcun, Fire_Head, Nick007J and Serge. |
| [x87’s GTA Extended](https://github.com/x87/gta-extended-2025/tree/f8142f1a7cefcfd6bcd778ed8802e21c93b97c91) | Engine changes since the [common ancestor with Hezkore’s branch](https://github.com/Hezkore/hez-gta-re3/tree/3233ffe1c4b99e8efb4c41c6794b4fce880cf503). Cowboy69 contributed Liberty Extended gameplay, camera, audio, input and photo mode changes. |
| [aap’s librw](https://github.com/aap/librw/tree/5501c4fdc7425ff926be59369a13593bb6c81b54) and [Hezkore’s librw](https://github.com/Hezkore/librw/tree/e5e485b345b34557d5a4ae6020eaf848503edea4) | Rendering and the Direct3D backend. |
| [LINK/2012’s Mod Loader](https://github.com/thelink2012/modloader) and [Cowboy-69’s port](https://github.com/Cowboy-69/modloader/tree/76c127e983069bcb1308b198c11ce8b81147b0bc) | Loader, plugins and the foundation for the in-game menu. |
| [GTA III FusionFix](https://github.com/ThirteenAG/WidescreenFixesPack/tree/35ba25ecf47c81332fdbd2c60e3facf5a7cb2c08/source/GTA3.FusionFix) | ThirteenAG and contributors’ fixes informed the native re3 adaptation. |
| [gta-reversed contributors](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Weather.cpp) | San Andreas weather and wind interpolation, plus the [heat haze reference](https://github.com/gta-reversed/gta-reversed-modern/blob/master/source/game_sa/PostEffects.cpp) for local fire distortion. |
| [aap’s PortableGTA](https://www.mixmods.com.br/2021/06/iii-vc-sa-portablegta-change-saves-folder-mudar-pasta-user-files/) | Reference for keeping player files beside the executable. Each game mode has its own save folder. |
| [OpenAL Soft](https://github.com/kcat/openal-soft), [mpg123](https://www.mpg123.de/) and [Microsoft’s .NET hosting interfaces](https://github.com/dotnet/runtime/tree/v8.0.0/src/coreclr/pal/prebuilt/inc) | Audio playback, decoding and the managed profile host. |
| [CLEO team](https://github.com/cleolibrary/CLEO-Redux/releases/tag/1.6.0) | CLEO Redux 1.6.0 for re3 x64. See the [installation guide](https://re.cleo.li/docs/en/installation.html) and bundled license. |
| [Sanny Builder Library](https://github.com/sannybuilder/library/tree/871aaf55ce3fe2cdaa8ed25029270bdefe5186e4) | GTA III and x64 command definitions. The re3 adaptation removes an unsupported retail version tag from 13 commands. |

Race'n'Chase Collection supplied the engine integration and changes to combat, movement, lighting, vehicles and props. [GTA Workshop](https://github.com/darkcenturies/gta-workshop/pull/204) documents how the project measured and compared map features.

The [Windows icon](src/platform/race-n-chase.ico) adapts GTA III artwork supplied by the project owner. The close-up uses OpenAI image editing with the re3 icon as a framing reference. The original artwork remains the property of its rights holders.

## Special thanks

Thanks to **DMA Design**, **Rockstar Games** and the artists, engineers, writers, actors, musicians and testers who made Liberty City, and to the **GTA3 Alpha Version** and **Alpha Edition** teams.

Thanks to **GameReactor** and **PSX Nation** for the E3 recordings, and to everyone who preserved footage, compared screenshots, identified buildings and tested reconstructions. The [teaser](https://www.youtube.com/watch?v=ygdtkkCFxkE) and [sound reference](https://youtu.be/UlBsw1huQtM) guided the presentation and effects.

Please report missing or incorrect credits with the affected component and a source.

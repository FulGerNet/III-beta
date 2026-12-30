#include <windows.h>
#include <cstdio>
#include <cstring>
#include <string>
#include <filesystem>
#include <fstream>
#include <algorithm>
#include <cstdint>
using uint32 = uint32_t;
#define nil nullptr
#include "Re3Paths.h"
static bool multiplayerActive;
namespace BetaMultiplayer { bool IsActive() { return multiplayerActive; } }
namespace BetaDarkelStory { bool legacy; bool UseLegacyCampaign(){return legacy;} }
#include "ProductionOptions.inc"
static void check(bool result, const char *description) {
 if (!result) { fprintf(stderr, "FAIL: %s\n", description); exit(1); }
}
static void write(const std::filesystem::path &path, const std::string &text) {
 std::filesystem::create_directories(path.parent_path());
 std::ofstream(path, std::ios::binary) << text;
}
int main(int argc, char **argv) {
 check(argc == 2, "scratch directory provided");
 namespace fs = std::filesystem;
 auto scratch = fs::absolute(argv[1]);
 fs::create_directories(scratch / "game");fs::create_directories(scratch / "package");
 strcpy(packageDirectory, (scratch.string()+"\\package\\").c_str());
 strcpy(gameDirectory, (scratch.string()+"\\game\\").c_str());
 settingsPath = (scratch / "preferences.ini").wstring();
 DeleteFileW(settingsPath.c_str());
 DeleteFileW((scratch / "package/beta-defaults.ini").wstring().c_str());
 fs::current_path(scratch / "game");
 LoadBetaFeaturePreferences();
 for (int i=0;i<BETA_FEATURE_COUNT;++i) {
  bool expected=i!=BETA_FirstPerson && i!=BETA_TrainWindowLights && i!=BETA_Reserved09;
  check(Re3FeatureSelected((Re3BetaFeature)i)==expected && Re3FeatureEnabled((Re3BetaFeature)i)==expected, "beta packages and GTA 3D map and peds default On");
 }
 check(Re3SaveFeaturePreference(BETA_TrainWindowLights,true), "save train addon On");
 check(Re3FeatureEnabled(BETA_TrainWindowLights), "train addon applies immediately");
 check(GetPrivateProfileIntW(L"ExtraAddons",L"TrainWindowLights",0,settingsPath.c_str())==1,"train lights stored under Extra addons");
 betaEnabled=false;check(!Re3FeatureEnabled(BETA_TrainWindowLights),"master Off suspends train lights");betaEnabled=true;
 LoadBetaFeaturePreferences();check(Re3FeatureEnabled(BETA_TrainWindowLights), "train addon persists");
 check(Re3SaveFeaturePreference(BETA_TrainWindowLights,false), "save train addon Off");
 check(!Re3FeatureEnabled(BETA_TrainWindowLights), "train addon disables immediately");
 // SP:RP additions must follow the same package gates as their parent assets.
 struct AddedResource { const char *path; Re3BetaFeature owner; };
 const AddedResource added[] = {
  {"DATA\\RE3BETA-SPRP.DAT",BETA_Darkel}, {"DATA\\RE3BETA-SPRP.IDE",BETA_Darkel},
  {"ANIM\\BETA-DARKEL\\DK01.IFP",BETA_Darkel}, {"ANIM\\BETA-DARKEL\\DK03.WAV",BETA_Darkel},
  {"DATA\\RE3BETA-SPRP.COL",BETA_Darkel}, {"MODELS\\RE3BETA\\SPRPDK.IMG",BETA_Darkel},
  {"MODELS\\GENERIC\\WHEELS.DFF",BETA_VehiclePack},
  {"MODELS\\RE3BETA\\SPRP\\ART.TXD",BETA_PS2Hud}, {"MODELS\\RE3BETA\\HUD.TXD",BETA_PS2Hud},
  {"MODELS\\RE3BETA\\PS2MENU.TXD",BETA_PS2Menu}, {"DATA\\GTA3DMAP\\SPRP\\COMNTOP.IDE",BETA_GTA3DMap},
  {"DATA\\GTA3DMAP\\SPRP\\COMNTOP.IPL",BETA_GTA3DMap}, {"DATA\\GTA3DMAP\\SPRP\\COMROAD.COL",BETA_GTA3DMap},
  {"TXD\\LOADSC25.TXD",BETA_Intro}, {"DATA\\TIMECYC.DAT",BETA_Timecycle}
 };
 for(const auto &item:added) {
  check(FeatureFileEnabled(item.path),"new resource follows package On");
  featureActive[item.owner]=false;
  check(!FeatureFileEnabled(item.path),"new resource is excluded when its package is Off");
  featureActive[item.owner]=true;
 }
 for(const char *name:{"cat.dff","cath.dff","colrob.dff","colrob.txd"}) {
  featureActive[BETA_Faces]=false;
  check(!Re3BetaArchiveMemberEnabled("MODELS\\RE3BETA\\BETA.DIR",name),"SP:RP story actors follow Faces Off");
  check(Re3BetaArchiveMemberEnabled("MODELS\\GTA3.DIR",name),"retail story actors remain available");
  featureActive[BETA_Faces]=true;
 }
 check(!Re3BetaArchiveMemberEnabled("MODELS\\RE3BETA\\GTA3DMAP.DIR","generic.txd"),"map archive cannot replace global generic");
 check(Re3BetaArchiveMemberEnabled("MODELS\\RE3BETA\\GTA3DMAP.DIR","sprpgen.txd"),"private map dictionary remains available");
 check(Re3BetaArchiveMemberEnabled("MODELS\\GTA3.DIR","generic.txd"),"retail generic remains available");
 check(!Re3BetaArchiveMemberEnabled("MODELS\\NEWPORTBETA\\TOWERS.DIR","block4_scraperl0.dff"),"E3 map tower wins over legacy Newport archive");
 featureActive[BETA_GTA3DMap]=false;
 check(Re3BetaArchiveMemberEnabled("MODELS\\NEWPORTBETA\\TOWERS.DIR","block4_scraperl0.dff"),"legacy Newport tower remains available with map Off");
 featureActive[BETA_GTA3DMap]=true;
 // Package changes must affect every owned component without unrelated effects.
 for (auto owner : { BETA_Faces, BETA_Sculpture, BETA_Intro, BETA_RoadCrimes, BETA_MultiplayerMaps, BETA_PS2Hud, BETA_PS2Menu, BETA_ClassicLighting }) {
  check(Re3SaveFeaturePreference(owner,false), "save reorganized package Off");
  LoadBetaFeaturePreferences();
  for (int i=0;i<BETA_FEATURE_COUNT;++i)
   if (Re3FeaturePackage((Re3BetaFeature)i)==owner)
    check(!Re3FeatureEnabled((Re3BetaFeature)i), "all grouped components follow owner");
  check(Re3FeatureEnabled(BETA_Gesture) && Re3FeatureEnabled(BETA_Noclip), "gesture and noclip remain independent");
  if (owner==BETA_RoadCrimes) check(Re3FeatureEnabled(BETA_Newport), "crime settings preserve landmarks");
  Re3SaveFeaturePreference(owner,true);LoadBetaFeaturePreferences();
 }
 check(Re3FeaturePackage(BETA_Red3DArrow)==BETA_PS2Hud,"red mission arrows belong to HUD and markers package");
 check(Re3FeaturePackage(BETA_MariaLuigi)==BETA_Faces && Re3FeaturePackage(BETA_PoliceTexture)==BETA_Faces, "beta characters share a package");
 check(Re3FeaturePackage(BETA_Newport)==BETA_Sculpture, "landmarks share a package");
 check(Re3FeaturePackage(BETA_LoadingScreens)==BETA_Intro, "intro and loading screens share a package");
 check(Re3SaveFeaturePreference(BETA_GTA3DPeds,true), "enable GTA 3D Peds explicitly");
 check(!Re3PassengersEnabled(), "passengers default Off");
 check(strcmp(Re3SaveDirectoryName(),"userfiles-darkel")==0,"Darkel saves use their shared directory regardless of map");
 featureActive[BETA_Darkel]=false;
 check(strcmp(Re3SaveDirectoryName(),"userfiles")==0,"classic saves use their shared directory regardless of map");
 featureActive[BETA_GTA3DMap]=false;
 check(strcmp(Re3SaveDirectoryName(),"userfiles")==0,"original classic save directory preserved");
 featureActive[BETA_Darkel]=true;
 check(strcmp(Re3SaveDirectoryName(),"userfiles-darkel")==0,"original Darkel save directory preserved");
 featureActive[BETA_GTA3DMap]=true;

 check(Re3SaveFeaturePreference(BETA_GTA3DMap,false), "save GTA 3D Map Off");
 LoadBetaFeaturePreferences();
 check(!Re3FeatureEnabled(BETA_GTA3DMap) && Re3FeatureEnabled(BETA_GTA3DPeds), "GTA 3D Map Off preserves Peds On");
 check(Re3SaveFeaturePreference(BETA_GTA3DPeds,false) && Re3SaveFeaturePreference(BETA_GTA3DMap,true), "save independent GTA 3D choices");
 LoadBetaFeaturePreferences();
 check(Re3FeatureEnabled(BETA_GTA3DMap) && !Re3FeatureEnabled(BETA_GTA3DPeds), "GTA 3D Peds Off preserves Map On");
 check(FeatureFileEnabled("DATA\\GTA3DMAP.DAT") && !FeatureFileEnabled("MODELS\\RE3BETA\\GTA3DPEDS.IMG"), "GTA 3D file routing respects independent switches");
 Re3SaveFeaturePreference(BETA_GTA3DPeds,true);LoadBetaFeaturePreferences();
 multiplayerActive=true;
 check(!Re3FeatureEnabled(BETA_GTA3DMap) && !Re3FeatureEnabled(BETA_GTA3DPeds), "multiplayer does not inherit GTA 3D geometry, routes or peds");
 check(Re3FeatureSelected(BETA_GTA3DMap) && Re3FeatureSelected(BETA_GTA3DPeds), "multiplayer preserves GTA 3D selections");
 multiplayerActive=false;
 check(GetPrivateProfileIntW(L"Beta",L"LCSPedsAddon",0,settingsPath.c_str()) == 0,"LCS default Off");
 check(Re3SavePassengersPreference(true) && Re3PassengersEnabled(), "passenger live On");
 check(Re3SavePassengersPreference(false) && !Re3PassengersEnabled(), "passenger live Off");
 check(Re3SaveFeaturePreference(BETA_PS2Animations,false), "save PS2 Off");
 check(!Re3FeatureSelected(BETA_PS2Animations) && Re3FeatureEnabled(BETA_PS2Animations), "assets remain active until restart");
 LoadBetaFeaturePreferences();check(!Re3FeatureEnabled(BETA_PS2Animations), "PS2 Off persisted on restart");
 check(Re3SaveLcsPedsPreference(true) && Re3LcsPedsEnabled(), "LCS saves separately");
 char buffer[MAX_PATH];
 write(scratch/"package/data/main.scm","new-story");write(scratch/"package/data/re3beta-story-legacy.scm","legacy-story");
 featureActive[BETA_Darkel]=true;BetaDarkelStory::legacy=true;
 check(std::string(Re3ResourcePath("data/main.scm",buffer,sizeof(buffer))).find("re3beta-story-legacy.scm")!=std::string::npos,"old saves resolve the exact legacy campaign");
 BetaDarkelStory::legacy=false;
 check(std::string(Re3ResourcePath("data/main.scm",buffer,sizeof(buffer))).find("re3beta-story-legacy.scm")==std::string::npos,"new games resolve the merged story");
 const char *ped="ANIM\\PED.IFP";
 write(scratch/"package/anim/ped.ifp","PS2");
 check(Re3ResourcePath(ped,buffer,sizeof(buffer)) == ped, "disabled PS2 resolves original PC file");
 Re3SaveFeaturePreference(BETA_PS2Animations,true);LoadBetaFeaturePreferences();
 check(Re3ResourcePath(ped,buffer,sizeof(buffer)) == buffer, "enabled PS2 resolves packaged file");
 // One package switch owns all its components, ignoring obsolete per-car settings.
 Re3SaveFeaturePreference(BETA_Darkel, false);LoadBetaFeaturePreferences();
 for (auto feature : { BETA_Darkel, BETA_SchoolBus, BETA_PantoLuton, BETA_BeamerHachura, BETA_PoliceEnforcer })
  check(!Re3FeatureEnabled(feature), "Darkel package disables missions and all bundled vehicles");
 check(Re3FeatureEnabled(BETA_VehiclePack), "Darkel Off preserves separate beta vehicle pack");
 Re3SaveFeaturePreference(BETA_Darkel, true);LoadBetaFeaturePreferences();
 Re3SaveFeaturePreference(BETA_VehiclePack, false);LoadBetaFeaturePreferences();
 for (auto feature : { BETA_VehiclePack, BETA_Bobcat, BETA_Taxi, BETA_Cheetah, BETA_Infernus, BETA_VehicleTextures, BETA_VehicleNames })
  check(!Re3FeatureEnabled(feature), "vehicle package disables every model, texture and name");
 check(Re3FeatureEnabled(BETA_Darkel), "vehicle pack Off preserves complete Darkel package");
 Re3SaveFeaturePreference(BETA_VehiclePack, true);LoadBetaFeaturePreferences();
 check(Re3BetaArchiveMemberEnabled("MODELS\\RE3BETA\\BETA.DIR","bobcat.dff"), "beta bobcat available");
 featureActive[BETA_VehiclePack]=false;
 check(!Re3BetaArchiveMemberEnabled("MODELS\\RE3BETA\\BETA.DIR","bobcat.dff"), "disabled bobcat excluded");
 check(Re3BetaArchiveMemberEnabled("MODELS\\GTA3.DIR","bobcat.dff"), "retail bobcat preserved");
 featureActive[BETA_VehiclePack]=false;
 write(scratch/"package/features/text-01/TEXT/american.gxt","retail names");
 check(Re3ResourcePath("TEXT\\american.gxt",buffer,sizeof(buffer)) == buffer && strstr(buffer,"text-01"), "names variant retains restored audio text");
 featureActive[BETA_AudioRestoration]=false;
 write(scratch/"package/features/text-00/TEXT/american.gxt","retail names and subtitle");
 check(Re3ResourcePath("TEXT\\american.gxt",buffer,sizeof(buffer)) == buffer && strstr(buffer,"text-00"), "independent audio/name variant");
 // The actual composer selects each span independently, including zero-length insertions.
 // Independent weapon and vehicle rasters share misc.txd without cross-gating.
 const char *misc="MODELS\\MISC.TXD";
 bool savedVehicles=featureActive[BETA_VehiclePack],savedWeapons=featureActive[BETA_WeaponTextures];
 for(int cars=0;cars<2;cars++)for(int weapons=0;weapons<2;weapons++) {
  featureActive[BETA_VehiclePack]=cars!=0;featureActive[BETA_WeaponTextures]=weapons!=0;
  char variant[80];snprintf(variant,sizeof(variant),"features/misc-%d%d/models/misc.txd",cars,weapons);
  write(scratch/"package"/variant,"mixed dictionary fixture");
  const char *resolved=Re3ResourcePath(misc,buffer,sizeof(buffer));
  if(!cars&&!weapons)check(resolved==misc,"both packages Off restore retail misc");
  else {char expected[32];snprintf(expected,sizeof(expected),"misc-%d%d",cars,weapons);
   check(resolved==buffer&&strstr(buffer,expected),"misc selects independent car/weapon variant");}
  const char *models="MODELS\\GENERIC\\WEAPONS.DFF";
  write(scratch/"package/models/generic/weapons.dff","bat geometry fixture");
  check((Re3ResourcePath(models,buffer,sizeof(buffer))==buffer)==bool(weapons),"bat geometry follows weapons independently of vehicles");
 }
 featureActive[BETA_VehiclePack]=savedVehicles;featureActive[BETA_WeaponTextures]=savedWeapons;
 bool savedFaces=featureActive[BETA_Faces];featureActive[BETA_Faces]=false;
 check(!Re3BetaArchiveMemberEnabled("MODELS\\RE3BETA\\BETA.DIR","betrob.dff"),"bank robber geometry follows characters Off");
 check(!Re3BetaArchiveMemberEnabled("MODELS\\RE3BETA\\BETA.DIR","betrob.txd"),"bank robber textures follow characters Off");
 featureActive[BETA_Faces]=true;
 check(Re3BetaArchiveMemberEnabled("MODELS\\RE3BETA\\BETA.DIR","betrob.dff"),"bank robber available with characters On");
 featureActive[BETA_Faces]=savedFaces;
 // Statue collision inside BetaMap keeps its independent Sculpture owner.
 std::string statue="BFT1";uint32 statueHeader[]={uint32(BETA_Sculpture),4,6};
 statue.append((char*)statueHeader,sizeof(statueHeader));statue+="bothretail";
 write(scratch/"package/features/templates/data/gta3dmap/sprp/comnbtm.col.bin",statue);
 featureActive[BETA_Sculpture]=false;
 check(FeatureDataPath("DATA\\GTA3DMAP\\SPRP\\COMNBTM.COL",buffer,sizeof(buffer)),"compose map-local sculpture collision Off");
 {std::ifstream input(buffer,std::ios::binary);std::string value((std::istreambuf_iterator<char>(input)),{});check(value=="retail","sculpture Off retains retail collision in the beta map");}
 featureActive[BETA_Sculpture]=true;++featureDataGeneration;
 check(FeatureDataPath("DATA\\GTA3DMAP\\SPRP\\COMNBTM.COL",buffer,sizeof(buffer)),"compose map-local sculpture collision On");
 {std::ifstream input(buffer,std::ios::binary);std::string value((std::istreambuf_iterator<char>(input)),{});check(value=="both","sculpture On loads collision for both statues");}
 // Loading artwork and HUD artwork must remain independently selectable.
 const char *menu="MODELS\\MENU.TXD";
 write(scratch/"package/features/menu-11/models/menu.txd","complete intro presentation");
 for (int screens=0;screens<2;screens++) for (int hud=0;hud<2;hud++) {
  featureActive[BETA_Intro]=screens!=0;featureActive[BETA_PS2Hud]=hud!=0;
  char variant[64];snprintf(variant,sizeof(variant),"features/menu-%d%d/models/menu.txd",screens,hud);
  write(scratch/"package"/variant,"menu variant");
  const char *resolved=Re3ResourcePath(menu,buffer,sizeof(buffer));
  if (!screens) check(resolved==menu,"intro Off restores original menu regardless of HUD");
  else { char expected[32];snprintf(expected,sizeof(expected),"menu-11");
   check(resolved==buffer && strstr(buffer,expected),"menu background follows loading package independently of HUD"); }
  check(FeatureFileEnabled("TXD\\MAINSC1.TXD")==bool(screens),"mainsc follows loading package");
  check(FeatureFileEnabled("TXD\\LOADSC0.TXD")==bool(screens),"loadsc0 follows loading package");
 }
 featureActive[BETA_Intro]=featureActive[BETA_PS2Hud]=true;
 std::string data="BFT1";
 auto span=[&](Re3BetaFeature f,std::string on,std::string off) {
  uint32 h[]={uint32(f),uint32(on.size()),uint32(off.size())};data.append((char*)h,sizeof(h));data+=on;data+=off;
 };
 span(BETA_Bobcat,"beta bobcat\n","retail bobcat\n");span(BETA_SchoolBus,"Darkel school bus\n","retail bus\n");
 write(scratch/"package/features/templates/data/default.ide.bin",data);
 check(FeatureDataPath("DATA\\DEFAULT.IDE",buffer,sizeof(buffer)),"compose mixed feature data");
 std::ifstream input(buffer,std::ios::binary);std::string composed((std::istreambuf_iterator<char>(input)),{});
 check(composed=="retail bobcat\nDarkel school bus\n","only disabled mod data restored");
 check(Re3ApplySaveProfile(0),"apply normal save profile before restart");
 check(FeatureDataPath("DATA\\DEFAULT.IDE",buffer,sizeof(buffer)),"regenerate cached data for loaded profile");
 std::ifstream fresh(buffer,std::ios::binary);std::string regenerated((std::istreambuf_iterator<char>(fresh)),{});
 check(regenerated=="retail bobcat\nretail bus\n","save profile changes invalidate previously composed script/model data");
 for(unsigned flags=0;flags<4;flags++) {
  check(Re3ApplySaveProfile(flags),"apply recognized save profile");
  check(Re3FeatureEnabled(BETA_GTA3DMap) && Re3FeatureEnabled(BETA_Darkel)==bool(flags&2),"loaded save selects scripts and preserves the chosen map");
 }

 Re3SavePassengersPreference(true);Re3SaveLcsPedsPreference(true);
 Re3SaveTrafficEnhancedPreference(true);Re3SavePedestriansEnhancedPreference(true);
 Re3SaveOnScreenLogoPreference(true);Re3SaveGraphicStylePreference(2);
 betaEnabled=false;
 check(!Re3PassengersEnabled() && !Re3LcsPedsEnabled(), "master Off disables both extra addons");
 check(Re3PassengersSelected() && Re3LcsPedsSelected(), "master Off preserves addon selections");
 check(!Re3TrafficEnhancedEnabled() && !Re3PedestriansEnhancedEnabled() && !Re3OnScreenLogoEnabled() && !Re3RemasterGraphicsEnabled(), "master Off disables enhancement and presentation mods");
 check(!Re3FeatureEnabled(BETA_Taxi), "master Off gates native features");
 check(!Re3FeatureEnabled(BETA_GTA3DMap) && !Re3FeatureEnabled(BETA_GTA3DPeds), "master Off gates both GTA 3D packages");
 check(Re3ResourcePath(ped,buffer,sizeof(buffer))==ped,"master Off resolves original animations");
 // Distributed defaults apply per key; personal preferences always win.
 betaEnabled=true;
 auto shipped=scratch/"package/beta-defaults.ini";
 write(shipped,"[BetaExperience]\nDarkel=0\nGraphicStyle=Classic\nSkin=Alpha\nE3Hud=1\n[ExtraAddons]\nPassengers=1\nTrafficEnhanced=0\n");
 DeleteFileW(settingsPath.c_str());LoadBetaFeaturePreferences();
 check(!Re3FeatureEnabled(BETA_Darkel) && Re3PassengersEnabled(), "shipped Beta defaults seed new settings");
 check(BetaPreferenceInt(L"Beta",L"TrafficEnhanced",1)==0,"shipped integer default");
 wchar_t style[32];BetaPreferenceString(L"Beta",L"GraphicStyle",L"Modern",style,32);
 check(wcscmp(style,L"Classic")==0,"shipped string default");
 Re3SaveFeaturePreference(BETA_Darkel,true);Re3SavePassengersPreference(false);LoadBetaFeaturePreferences();
 check(Re3FeatureEnabled(BETA_Darkel) && !Re3PassengersEnabled(), "personal package and addon choices override shipped defaults");
 Re3SaveGraphicStylePreference(2);BetaPreferenceString(L"Beta",L"GraphicStyle",L"Modern",style,32);
 check(wcscmp(style,L"Remaster")==0,"personal string overrides shipped default");
 // Legacy personal settings override the new shipped preset until migrated.
 DeleteFileW(settingsPath.c_str());
 write(scratch/"preferences.ini", "[BetaPackages]\nPS2Hud=0\nDarkel=1\n[Beta]\nGraphicStyle=Remaster\n");
 LoadBetaFeaturePreferences();
 check(!Re3FeatureEnabled(BETA_PS2Hud) && Re3FeatureEnabled(BETA_Darkel), "legacy personal package preferences survive section migration");
 Re3SaveFeaturePreference(BETA_PS2Hud,true);LoadBetaFeaturePreferences();
 check(Re3FeatureEnabled(BETA_PS2Hud), "new E3Hud preference overrides obsolete PS2Hud key");
 check(!Re3FeatureSelected(BETA_FirstPerson), "first person is Off by default");
 Re3SaveFeaturePreference(BETA_GTA3DMap,false);Re3SaveFeaturePreference(BETA_GTA3DPeds,false);LoadBetaFeaturePreferences();
 check(!Re3FeatureEnabled(BETA_GTA3DMap) && !Re3FeatureEnabled(BETA_GTA3DPeds), "renamed map and peds preferences survive reload");
 check(GetPrivateProfileIntW(L"BetaExperience",L"BetaMap",1,settingsPath.c_str())==0 && GetPrivateProfileIntW(L"BetaExperience",L"BetaPeds",1,settingsPath.c_str())==0,"map and peds are stored under Beta experience");
 Re3SaveFeaturePreference(BETA_FirstPerson,true);LoadBetaFeaturePreferences();
 check(Re3FeatureEnabled(BETA_FirstPerson) && GetPrivateProfileIntW(L"ExtraAddons",L"FirstPerson",0,settingsPath.c_str())==1,"first person persists as an extra addon");
 puts("PASS: defaults, persistence, live addons, restart semantics, archives, resource routing, shared-data composition, complete packages, master addon gate and classic mode");
}

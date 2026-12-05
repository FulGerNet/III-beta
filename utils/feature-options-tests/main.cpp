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
 for (int i=0;i<BETA_FEATURE_COUNT;++i) check(Re3FeatureSelected((Re3BetaFeature)i) && Re3FeatureEnabled((Re3BetaFeature)i), "all beta features default On");
 check(!Re3PassengersEnabled(), "passengers default Off");
 check(GetPrivateProfileIntW(L"Beta",L"LCSPedsAddon",0,settingsPath.c_str()) == 0,"LCS default Off");
 check(Re3SavePassengersPreference(true) && Re3PassengersEnabled(), "passenger live On");
 check(Re3SavePassengersPreference(false) && !Re3PassengersEnabled(), "passenger live Off");
 check(Re3SaveFeaturePreference(BETA_PS2Animations,false), "save PS2 Off");
 check(!Re3FeatureSelected(BETA_PS2Animations) && Re3FeatureEnabled(BETA_PS2Animations), "assets remain active until restart");
 LoadBetaFeaturePreferences();check(!Re3FeatureEnabled(BETA_PS2Animations), "PS2 Off persisted on restart");
 check(Re3SaveLcsPedsPreference(true) && Re3LcsPedsEnabled(), "LCS saves separately");
 char buffer[MAX_PATH];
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
 for (auto feature : { BETA_VehiclePack, BETA_Bobcat, BETA_Taxi, BETA_Cheetah, BETA_Infernus, BETA_Bug, BETA_VehicleTextures, BETA_VehicleNames })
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
 std::string data="BFT1";
 auto span=[&](Re3BetaFeature f,std::string on,std::string off) {
  uint32 h[]={uint32(f),uint32(on.size()),uint32(off.size())};data.append((char*)h,sizeof(h));data+=on;data+=off;
 };
 span(BETA_Bobcat,"beta bobcat\n","retail bobcat\n");span(BETA_SchoolBus,"Darkel school bus\n","retail bus\n");
 write(scratch/"package/features/templates/data/default.ide.bin",data);
 check(FeatureDataPath("DATA\\DEFAULT.IDE",buffer,sizeof(buffer)),"compose mixed feature data");
 std::ifstream input(buffer,std::ios::binary);std::string composed((std::istreambuf_iterator<char>(input)),{});
 check(composed=="retail bobcat\nDarkel school bus\n","only disabled mod data restored");
 Re3SavePassengersPreference(true);Re3SaveLcsPedsPreference(true);
 Re3SaveTrafficEnhancedPreference(true);Re3SavePedestriansEnhancedPreference(true);
 Re3SaveOnScreenLogoPreference(true);Re3SaveGraphicStylePreference(2);
 betaEnabled=false;
 check(!Re3PassengersEnabled() && !Re3LcsPedsEnabled(), "master Off disables both extra addons");
 check(Re3PassengersSelected() && Re3LcsPedsSelected(), "master Off preserves addon selections");
 check(!Re3TrafficEnhancedEnabled() && !Re3PedestriansEnhancedEnabled() && !Re3OnScreenLogoEnabled() && !Re3RemasterGraphicsEnabled(), "master Off disables enhancement and presentation mods");
 check(!Re3FeatureEnabled(BETA_Taxi), "master Off gates native features");
 check(Re3ResourcePath(ped,buffer,sizeof(buffer))==ped,"master Off resolves original animations");
 // Distributed defaults apply per key; personal preferences always win.
 betaEnabled=true;
 auto shipped=scratch/"package/beta-defaults.ini";
 write(shipped,"[BetaPackages]\nDarkel=0\n[ExtraAddons]\nPassengers=1\n[Beta]\nTrafficEnhanced=0\nGraphicStyle=Classic\n[Player]\nSkin=Alpha\n");
 DeleteFileW(settingsPath.c_str());LoadBetaFeaturePreferences();
 check(!Re3FeatureEnabled(BETA_Darkel) && Re3PassengersEnabled(), "shipped Beta defaults seed new settings");
 check(BetaPreferenceInt(L"Beta",L"TrafficEnhanced",1)==0,"shipped integer default");
 wchar_t style[32];BetaPreferenceString(L"Beta",L"GraphicStyle",L"Modern",style,32);
 check(wcscmp(style,L"Classic")==0,"shipped string default");
 Re3SaveFeaturePreference(BETA_Darkel,true);Re3SavePassengersPreference(false);LoadBetaFeaturePreferences();
 check(Re3FeatureEnabled(BETA_Darkel) && !Re3PassengersEnabled(), "personal package and addon choices override shipped defaults");
 Re3SaveGraphicStylePreference(2);BetaPreferenceString(L"Beta",L"GraphicStyle",L"Modern",style,32);
 check(wcscmp(style,L"Remaster")==0,"personal string overrides shipped default");
 puts("PASS: defaults, persistence, live addons, restart semantics, archives, resource routing, shared-data composition, complete packages, master addon gate and classic mode");
}

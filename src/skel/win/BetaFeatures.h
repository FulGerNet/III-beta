#pragma once

// Stable IDs are also used by the installed feature data templates. Append new entries.
// Reserved09 is retired and permanently inactive; do not reuse it or emit a menu label.
#define RE3_BETA_FEATURES(X) \
 X(Darkel, "RBX00", "Beta missions and vehicles") \
 X(SchoolBus, "RBX01", "School Bus") \
 X(PantoLuton, "RBX02", "Panto and Luton") \
 X(BeamerHachura, "RBX03", "Beamer and Hachura") \
 X(PoliceEnforcer, "RBX04", "Beta Police and Enforcer") \
 X(Bobcat, "RBX05", "Beta Bobcat") \
 X(Taxi, "RBX06", "Beta Taxi") \
 X(Cheetah, "RBX07", "Beta Cheetah") \
 X(Infernus, "RBX08", "Beta Infernus") \
 X(Reserved09, "RBX09", "Unused") \
 X(VehiclePack, "RBX10", "Beta vehicles and names") \
 X(Faces, "RBX11", "Beta characters and police") \
 X(Claude, "RBX12", "Claude beta and alpha outfits") \
 X(Buskers, "RBX13", "Street musicians") \
 X(Sculpture, "RBX14", "Beta landmarks and sculpture") \
 X(Timecycle, "RBX15", "Beta weather and lighting") \
 X(Intro, "RBX16", "Beta intro and loading screens") \
 X(LoadingScreens, "RBX17", "Promotion Loading Screens") \
 X(PS2Hud, "RBX18", "E3 HUD and mission markers") \
 X(RedMoney, "RBX19", "Red money counter") \
 X(AudioRestoration, "RBX20", "Restored dialogue and sounds") \
 X(BetaRadios, "RBX21", "Beta radio stations") \
 X(VehicleNames, "RBX22", "Beta vehicle names") \
 X(FirstPerson, "RBX23", "First person camera") \
 X(BirdsMenu, "RBX24", "Cheats and tools menu") \
 X(Gesture, "RBX25", "Middle finger gesture") \
 X(RoadCrimes, "RBX26", "Traffic crimes and police reports") \
 X(Airtrain, "RBX27", "Destructible aircraft") \
 X(Newport, "RBX28", "Newport beta towers") \
 X(Radar, "RBX29", "Prerelease radar") \
 X(PS2Animations, "RBX30", "PS2 character animations") \
 X(PhoneReports, "RBX31", "Pedestrian crime reports") \
 X(MultiplayerMaps, "RBX32", "Explore multiplayer maps") \
 X(Noclip, "RBX33", "Free flight (noclip)") \
 X(PoliceTexture, "RBX34", "Beta Police Officer Texture") \
 X(VehicleTextures, "RBX35", "Beta vehicle textures") \
 X(GTA3DMap, "RBX36", "Beta map") \
 X(GTA3DPeds, "RBX37", "Beta peds") \
 X(Red3DArrow, "RBX38", "Red mission arrows") \
 X(MariaLuigi, "RBX39", "Beta Maria and Luigi") \
 X(PS2Menu, "RBX40", "PS2-style menus") \
 X(ClassicLighting, "RBX41", "Classic PS2 lighting") \
 X(TrainWindowLights, "RBX42", "Train night lights") \
 X(WeaponTextures, "RBX43", "Beta weapon textures")

enum Re3BetaFeature {
#define BETA_ENUM(name, key, label) BETA_##name,
 RE3_BETA_FEATURES(BETA_ENUM)
#undef BETA_ENUM
 BETA_FEATURE_COUNT
};
bool Re3FeatureEnabled(Re3BetaFeature feature);
bool Re3FeatureSelected(Re3BetaFeature feature);
bool Re3SaveFeaturePreference(Re3BetaFeature feature, bool enabled);
bool Re3PassengersEnabled();
bool Re3SavePassengersPreference(bool enabled);
bool Re3BetaArchiveMemberEnabled(const char *archive, const char *member);

// User-facing switches represent complete mod packages. Internal feature IDs
// remain stable for installed templates, but always resolve to their owner.
#define RE3_BETA_PACKAGES(X) \
 X(Darkel, "RBX00", "Beta missions and vehicles") \
 X(RoadCrimes, "RBX26", "Traffic crimes and police reports") \
 X(VehiclePack, "RBX10", "Beta vehicles and names") \
 X(WeaponTextures, "RBX43", "Beta weapon textures") \
 X(GTA3DPeds, "RBX37", "Beta peds") \
 X(GTA3DMap, "RBX36", "Beta map") \
 X(Faces, "RBX11", "Beta characters and police") \
 X(Claude, "RBX12", "Claude beta and alpha outfits") \
 X(PS2Animations, "RBX30", "PS2 character animations") \
 X(AudioRestoration, "RBX20", "Restored dialogue and sounds") \
 X(BetaRadios, "RBX21", "Beta radio stations") \
 X(Buskers, "RBX13", "Street musicians") \
 X(Timecycle, "RBX15", "Beta weather and lighting") \
 X(ClassicLighting, "RBX41", "Classic PS2 lighting") \
 X(PS2Hud, "RBX18", "E3 HUD and mission markers") \
 X(PS2Menu, "RBX40", "PS2-style menus") \
 X(Sculpture, "RBX14", "Beta landmarks and sculpture") \
 X(Intro, "RBX16", "Beta intro and loading screens") \
 X(MultiplayerMaps, "RBX32", "Explore multiplayer maps") \
 X(Noclip, "RBX33", "Free flight (noclip)") \
 X(BirdsMenu, "RBX24", "Cheats and tools menu") \
 X(Airtrain, "RBX27", "Destructible aircraft") \
 X(Gesture, "RBX25", "Middle finger gesture")

Re3BetaFeature Re3FeaturePackage(Re3BetaFeature feature);
bool Re3PassengersSelected();

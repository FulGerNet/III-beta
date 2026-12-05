#pragma once

// Stable IDs are also used by the installed feature data templates. Append new entries.
#define RE3_BETA_FEATURES(X) \
 X(Darkel, "RBX00", "GTA 3 - Beta Cars in Action") \
 X(SchoolBus, "RBX01", "School Bus") \
 X(PantoLuton, "RBX02", "Panto and Luton") \
 X(BeamerHachura, "RBX03", "Beamer and Hachura") \
 X(PoliceEnforcer, "RBX04", "Beta Police and Enforcer") \
 X(Bobcat, "RBX05", "Beta Bobcat") \
 X(Taxi, "RBX06", "Beta Taxi") \
 X(Cheetah, "RBX07", "Beta Cheetah") \
 X(Infernus, "RBX08", "Beta Infernus") \
 X(Bug, "RBX09", "Beta Bug") \
 X(VehiclePack, "RBX10", "Vehicles.dff Files") \
 X(Faces, "RBX11", "Beta Tony and Eightball") \
 X(Claude, "RBX12", "Claude Beta / Claude Alpha") \
 X(Buskers, "RBX13", "Street Musicians from Beta Version") \
 X(Sculpture, "RBX14", "Face of Liberty") \
 X(Timecycle, "RBX15", "Beta Timecycle") \
 X(Intro, "RBX16", "Beta Intro") \
 X(LoadingScreens, "RBX17", "Promotion Loading Screens") \
 X(PS2Hud, "RBX18", "PS2 Mod") \
 X(RedMoney, "RBX19", "Red money counter") \
 X(AudioRestoration, "RBX20", "GTA 3 Audio Restoration") \
 X(BetaRadios, "RBX21", "GTA 3 Beta Radios (Lite)") \
 X(VehicleNames, "RBX22", "Beta vehicle names") \
 X(FirstPerson, "RBX23", "The First Person View for III") \
 X(BirdsMenu, "RBX24", "Cleo Cheat Menu - Birds") \
 X(Gesture, "RBX25", "Middle finger gesture") \
 X(RoadCrimes, "RBX26", "Restored Beta Features") \
 X(Airtrain, "RBX27", "Destroyable Airtrain 1.0") \
 X(Newport, "RBX28", "Newport beta towers") \
 X(Radar, "RBX29", "Prerelease radar") \
 X(PS2Animations, "RBX30", "PS2 Animations") \
 X(PhoneReports, "RBX31", "Pedestrian crime reports") \
 X(MultiplayerMaps, "RBX32", "Multiplayer Maps v2.3") \
 X(Noclip, "RBX33", "Noclip") \
 X(PoliceTexture, "RBX34", "Beta Police Officer Texture") \
 X(VehicleTextures, "RBX35", "Beta vehicle textures")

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
 X(Darkel, "RBX00", "GTA 3 - Beta Cars in Action") \
 X(VehiclePack, "RBX10", "Vehicles.dff Files") \
 X(Faces, "RBX11", "Beta Tony and Eightball") \
 X(Claude, "RBX12", "Claude Beta / Claude Alpha") \
 X(Buskers, "RBX13", "Street Musicians from Beta Version") \
 X(Sculpture, "RBX14", "Face of Liberty") \
 X(Timecycle, "RBX15", "Beta Timecycle") \
 X(Intro, "RBX16", "Beta Intro") \
 X(LoadingScreens, "RBX17", "Promotion Loading Screens") \
 X(PS2Hud, "RBX18", "PS2 Mod") \
 X(AudioRestoration, "RBX20", "GTA 3 Audio Restoration") \
 X(BetaRadios, "RBX21", "GTA 3 Beta Radios (Lite)") \
 X(FirstPerson, "RBX23", "The First Person View for III") \
 X(BirdsMenu, "RBX24", "Cleo Cheat Menu - Birds") \
 X(RoadCrimes, "RBX26", "Restored Beta Features") \
 X(Airtrain, "RBX27", "Destroyable Airtrain 1.0") \
 X(PS2Animations, "RBX30", "PS2 Animations") \
 X(MultiplayerMaps, "RBX32", "Multiplayer Maps v2.3") \
 X(PoliceTexture, "RBX34", "Beta Police Officer Texture")

Re3BetaFeature Re3FeaturePackage(Re3BetaFeature feature);
bool Re3PassengersSelected();

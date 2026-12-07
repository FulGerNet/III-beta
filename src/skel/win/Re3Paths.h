#pragma once

// Resolve a read against the packaged assets before opening the selected game's file.
const char *Re3ResourcePath(const char *path, char *buffer, unsigned int capacity);
bool Re3BetaEnabled();
bool Re3BetaSelected();
bool Re3SaveBetaPreference(bool enabled);
const char *Re3SaveDirectoryName();
bool Re3ApplySaveProfile(unsigned int flags);
int Re3LoadClaudePreference();
bool Re3SaveClaudePreference(int skin);

int Re3GraphicStyle();
bool Re3RemasterGraphicsEnabled();
bool Re3SaveGraphicStylePreference(int style);
bool Re3PedestriansEnhancedEnabled();
bool Re3SavePedestriansEnhancedPreference(bool enabled);
bool Re3TrafficEnhancedEnabled();
bool Re3SaveTrafficEnhancedPreference(bool enabled);
bool Re3LcsPedsEnabled();
bool Re3SaveLcsPedsPreference(bool enabled);
bool Re3ClassicGraphicsEnabled();
bool Re3SaveClassicGraphicsPreference(bool classic);
bool Re3OnScreenLogoEnabled();
bool Re3SaveOnScreenLogoPreference(bool enabled);
const char *Re3DefaultSettingsPath(char *buffer, unsigned int capacity);

#include "BetaFeatures.h"

bool Re3LcsPedsSelected();
bool Re3PedestriansEnhancedSelected();
bool Re3TrafficEnhancedSelected();
bool Re3OnScreenLogoSelected();
int Re3GraphicStyleSelected();

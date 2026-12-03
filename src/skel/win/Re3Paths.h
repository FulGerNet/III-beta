#pragma once

// Resolve a read against the packaged assets before opening the selected game's file.
const char *Re3ResourcePath(const char *path, char *buffer, unsigned int capacity);
bool Re3BetaEnabled();
bool Re3BetaSelected();
bool Re3SaveBetaPreference(bool enabled);
int Re3LoadClaudePreference();
bool Re3SaveClaudePreference(int skin);

bool Re3ClassicGraphicsEnabled();
bool Re3SaveClassicGraphicsPreference(bool classic);
bool Re3OnScreenLogoEnabled();
bool Re3SaveOnScreenLogoPreference(bool enabled);
const char *Re3DefaultSettingsPath(char *buffer, unsigned int capacity);

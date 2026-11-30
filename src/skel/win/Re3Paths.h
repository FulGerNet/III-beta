#pragma once

// Resolve a read against the packaged assets before opening the selected game's file.
const char *Re3ResourcePath(const char *path, char *buffer, unsigned int capacity);
bool Re3BetaEnabled();
bool Re3BetaSelected();
bool Re3SaveBetaPreference(bool enabled);
bool Re3LoadAlphaClaudePreference();
bool Re3SaveAlphaClaudePreference(bool alpha);

bool Re3OnScreenLogoEnabled();
bool Re3SaveOnScreenLogoPreference(bool enabled);

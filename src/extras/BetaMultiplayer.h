#pragma once

namespace BetaMultiplayer {
// Selection is committed only when the world is rebuilt, never while a menu is browsed.
extern int selectedMap;
extern int activeMap;
const char *BeginSession(const char *normalDat);
bool IsActive();
void CreatePlayer();
}

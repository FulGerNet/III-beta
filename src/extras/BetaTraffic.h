#pragma once
#include <algorithm>

namespace BetaTraffic {
bool Enabled();
// Zone density supplies district variation; clock adds commuter peaks.
// Zero density/road multiplier continues to suppress traffic for scripts.
inline int Target(int zoneDensity, int hour, float roadDensity, float slider) {
 if (zoneDensity <= 0 || roadDensity <= 0 || slider <= 0) return 0;
 float demand = std::min(360.0f, 180.0f + zoneDensity * 5.0f);
 if ((hour >= 7 && hour < 10) || (hour >= 16 && hour < 20)) demand *= 1.18f;
 else if (hour < 6) demand *= 0.68f;
 demand *= std::min(1.5f, roadDensity) * std::min(1.25f, slider);
 return std::min(420, std::max(0, int(demand)));
}
}

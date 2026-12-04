#include "common.h"
#include "BetaTraffic.h"
#include "BetaMultiplayer.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif
namespace BetaTraffic {
bool Enabled() {
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
 return Re3TrafficEnhancedEnabled() && !BetaMultiplayer::IsActive();
#else
 return false;
#endif
}
}

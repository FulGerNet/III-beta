#include "common.h"
#include "BetaPopulation.h"
#include "BetaTraffic.h"
#include "BetaMultiplayer.h"
#include "IniFile.h"
#include "Population.h"
#include "CarCtrl.h"
#include "Pools.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif
void SaveINISettings();
namespace BetaPopulation {
bool Enabled() {
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
 return Re3PedestriansEnhancedEnabled() && !BetaMultiplayer::IsActive();
#else
 return false;
#endif
}
void ApplyDensityPreferences(bool persist) {
 bool changed = false;
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
 if (Re3TrafficEnhancedEnabled() && CIniFile::CarNumberMultiplier != 3.4f) {
  CIniFile::CarNumberMultiplier = 3.4f;
  CCarCtrl::MaxNumberOfCarsInUse = DEFAULT_MAX_NUMBER_OF_CARS * 3.4f;
  changed = true;
 }
 if (Re3PedestriansEnhancedEnabled() && CIniFile::PedNumberMultiplier != 3.4f) {
  CIniFile::PedNumberMultiplier = 3.4f;
  CPopulation::MaxNumberOfPedsInUse = DEFAULT_MAX_NUMBER_OF_PEDS * 3.4f;
  changed = true;
 }
#endif
 if (changed && persist) SaveINISettings();
}
int Target(int density, int hour, float roadDensity) {
 if (density <= 0 || roadDensity <= 0) return 0;
 float demand = Min(420.0f, 160.0f + density * 5.0f);
 if (hour < 6) demand *= 0.7f;
 return Min(450, int(demand * Min(roadDensity, 1.5f)));
}
bool ReplaySafe() {
 // Retail replay packets contain one-byte pool indices. Do not truncate high
 // population handles; recording resumes once the larger slots are unused.
 if (Enabled() || BetaTraffic::Enabled()) return false;
 if (!CPools::GetPedPool() || !CPools::GetVehiclePool()) return true;
 for (int i = 256; i < CPools::GetPedPool()->GetSize(); i++)
  if (CPools::GetPedPool()->GetSlot(i)) return false;
 for (int i = 255; i < CPools::GetVehiclePool()->GetSize(); i++)
  if (CPools::GetVehiclePool()->GetSlot(i)) return false;
 return true;
}
}

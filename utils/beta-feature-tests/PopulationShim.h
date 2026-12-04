#pragma once
#include <algorithm>
#include <vector>
#include <cstdio>
#include <cstdlib>
inline void Check(bool value){if(!value)std::abort();}
template<class T>T Min(T a,T b){return std::min(a,b);}
inline bool pedOption,trafficOption,mapActive;
inline int saves;
inline bool Re3PedestriansEnhancedEnabled(){return pedOption;}
inline bool Re3TrafficEnhancedEnabled(){return trafficOption;}
inline void SaveINISettings(){saves++;}
namespace BetaMultiplayer {inline bool IsActive(){return mapActive;}}
namespace BetaTraffic {inline bool Enabled(){return trafficOption&&!mapActive;}}
constexpr float DEFAULT_MAX_NUMBER_OF_CARS=12,DEFAULT_MAX_NUMBER_OF_PEDS=25;
struct CIniFile {inline static float CarNumberMultiplier=1,PedNumberMultiplier=1;};
struct CCarCtrl {inline static int MaxNumberOfCarsInUse=12;};
struct CPopulation {inline static float MaxNumberOfPedsInUse=25;};
struct TestPool {
 std::vector<bool> slots;
 int GetSize(){return int(slots.size());}
 void *GetSlot(int i){return slots[i]?this:nullptr;}
};
struct CPools {
 inline static TestPool peds{std::vector<bool>(1024)},cars{std::vector<bool>(512)};
 static TestPool *GetPedPool(){return &peds;}
 static TestPool *GetVehiclePool(){return &cars;}
};
namespace BetaPopulation {
bool Enabled();void ApplyDensityPreferences(bool persist=true);int Target(int,int,float);bool ReplaySafe();
}

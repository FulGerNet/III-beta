#pragma once
#include "BetaTraffic.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
using int32=int;
constexpr int NUMVEHICLES=512;
inline void Check(bool value) {if(!value) std::abort();}
template<class T>T Min(T a,T b){return std::min(a,b);}
template<class T>T Max(T a,T b){return std::max(a,b);}
namespace BetaTraffic {inline bool enabled=true;inline bool Enabled(){return enabled;}}
struct CVector {};
struct CCutsceneMgr {inline static bool running=false;static bool IsRunning(){return running;}};
struct Pool {int free=240;int GetNoOfFreeSpaces(){return free;}};
struct CPools {
 inline static Pool cars,peds;
 static Pool *GetVehiclePool(){return &cars;}
 static Pool *GetPedPool(){return &peds;}
};
struct Player {float m_fRoadDensity=1;};
struct CWorld {inline static int PlayerInFocus=0;inline static Player Players[1];};
inline CVector FindPlayerCentreOfWorld(int){return {};}
struct CZoneInfo {int carDensity;};
struct CTheZones {
 inline static int density=30;
 static void GetZoneInfoForTimeOfDay(const CVector*,CZoneInfo *zone){zone->carDensity=density;}
};
struct CClock {inline static int hour=12;static int GetHours(){return hour;}};
struct CIniFile {inline static float CarNumberMultiplier=1;};
struct CTheCarGenerators {inline static int GenerateEvenIfPlayerIsCloseCounter=0;};
struct CTimer {static int GetTimeInMilliseconds(){return 0;}static int GetPreviousTimeInMilliseconds(){return 0;}};
struct CCarCtrl {
 inline static int NumRandomCars=0,CountDownToCarsAtStart=0,attempts=0;
 inline static float CarDensityMultiplier=1;
 static void GenerateRandomCars();
 static void GenerateOneRandomCar(){attempts++;NumRandomCars++;CPools::cars.free--;CPools::peds.free--;}
 static void GenerateEmergencyServicesCar(){}
};

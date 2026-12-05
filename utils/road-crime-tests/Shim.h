#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <vector>
using uint32=uint32_t;
using int32=int32_t;
constexpr auto nil=nullptr;
template<class T> T Max(T a,T b){return std::max(a,b);}
template<class T> T Min(T a,T b){return std::min(a,b);}
inline float Abs(float x){return std::abs(x);}
#include "BetaRoadCrimes.h"
struct CVector {
 float x=0,y=0,z=0;
 CVector()=default; CVector(float a,float b,float c):x(a),y(b),z(c){}
 CVector operator-(CVector b)const{return {x-b.x,y-b.y,z-b.z};}
 CVector operator+(CVector b)const{return {x+b.x,y+b.y,z+b.z};}
 CVector operator*(float t)const{return {x*t,y*t,z*t};}
 float MagnitudeSqr()const{return x*x+y*y+z*z;}
 float Magnitude()const{return std::sqrt(MagnitudeSqr());}
 float Magnitude2D()const{return std::sqrt(x*x+y*y);}
};
#include "Crime.h"
struct CVector2D {
 float x=0,y=0;
 CVector2D()=default; CVector2D(float a,float b):x(a),y(b){}
 CVector2D(CVector v):x(v.x),y(v.y){}
 CVector2D operator-(CVector2D b)const{return {x-b.x,y-b.y};}
 float MagnitudeSqr()const{return x*x+y*y;}
};
inline float DotProduct2D(CVector2D a,CVector2D b){return a.x*b.x+a.y*b.y;}
struct CEntity { int kind=0; bool IsVehicle(){return kind==1;} bool IsObject(){return kind==2;} };
class CPlayerPed;
constexpr int STATUS_PLAYER=1;
struct CVehicle:CEntity {
 CPlayerPed *pDriver=nullptr; CVector position, m_vecMoveSpeed,up{0,0,1};
 bool bIsInWater=false,car=true; int status=STATUS_PLAYER;
 CVector GetPosition(){return position;} CVector GetUp(){return up;}
 int GetStatus(){return status;} bool IsCar(){return car;}
};
class CAutomobile:public CVehicle {public:int m_nWheelsOnGround=4;};
class CWanted {
public:
 int m_nChaos=0,level=0; float m_fCrimeSensitivity=1; bool ignored=false;
 bool IsIgnored(){return ignored;}
 void UpdateWantedLevel(){level=m_nChaos>=40?1:0;}
 void ReportCrimeNow(eCrimeType,const CVector&,bool);
 void RegisterCrime_Immediately(eCrimeType t,const CVector &p,uint32,bool b){ReportCrimeNow(t,p,b);}
};
class CPlayerPed {
public: CWanted *m_pWanted; float m_fHealth=100; bool bInVehicle=true; CVehicle *m_pMyVehicle;
};
extern CPlayerPed *player;
inline CPlayerPed *FindPlayerPed(){return player;}
inline bool beta=true,multiplayer=false,disabled=false,replay=false,cutscene=false;
#include "../../src/skel/win/BetaFeatures.h"
inline bool roadsEnabled=true,airtrainEnabled=true;
inline bool Re3FeatureEnabled(Re3BetaFeature feature){return beta && (feature==BETA_Airtrain ? airtrainEnabled : roadsEnabled);}
namespace BetaMultiplayer { inline bool IsActive(){return multiplayer;} }
struct CTimer { inline static uint32 now=100; static uint32 GetTimeInMilliseconds(){return now;} static uint32 GetFrameCounter(){return now/20;} };
struct CReplay {static bool IsPlayingBack(){return replay;} };
struct CCutsceneMgr {static bool IsCutsceneProcessing(){return cutscene;} };
struct CPad {static CPad *GetPad(int){static CPad p;return &p;} bool ArePlayerControlsDisabled(){return disabled;} };
struct CDarkel {static bool FrenzyOnGoing(){return false;} };
struct CCullZones {static int GetWantedLevelDrop(){return 0;} };
inline void Error(const char*){throw std::runtime_error("Unexpected crime");}
struct Audio { std::vector<eCrimeType> crimes; std::vector<int> levels;
 void ReportCrime(eCrimeType t,const CVector&){crimes.push_back(t);levels.push_back(player->m_pWanted->level);}
};
inline Audio DMAudio;
constexpr int CAR_LIGHTS_RED=2;
struct CTrafficLights {inline static int light1=2,light2=2;static int LightForCars1(){return light1;}static int LightForCars2(){return light2;} };
struct CCarPathLink {CVector2D pos,dir{0,1};int pathNodeIndex=0,numLeftLanes=1,numRightLanes=1;uint32 trafficLightType=1;};
struct PathNode {CVector pos{0,10,0};CVector GetPosition(){return pos;} };
struct Paths {int m_numCarPathLinks=1;CCarPathLink m_carPathLinks[1];PathNode m_pathNodes[1];};
inline Paths ThePaths;
constexpr int MI_AIRTRAIN=147,MI_DEADDODO=141;
class CPlane:public CVehicle {
public: int model=MI_AIRTRAIN; bool m_bHasBeenHit=false;uint32 m_nFrameWhenHit=0;
 int GetModelIndex(){return model;} static bool TestRocketCollision(CVector*);
};
struct VehiclePool {std::vector<CVehicle*> slots; int GetSize(){return int(slots.size());} CVehicle *GetSlot(int i){return slots[i];} };
struct CPools {inline static VehiclePool pool;static VehiclePool *GetVehiclePool(){return &pool;} };
struct PlayerInfo {CPlayerPed *m_pPed=nullptr;};
struct CWorld {inline static PlayerInfo Players[1];inline static int PlayerInFocus=0;};

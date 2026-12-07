#pragma once
#ifdef NDEBUG
#undef NDEBUG
#endif
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <vector>
using uint32=uint32_t;using int32=int32_t;
#define nil nullptr
#define SQR(x) ((x)*(x))
template<class T>T Clamp(T x,T a,T b){return std::max(a,std::min(b,x));}
inline float Abs(float x){return std::abs(x);}inline float Sqrt(float x){return std::sqrt(x);}
struct CVector {
 float x=0,y=0,z=0;
 CVector()=default;CVector(float a,float b,float c):x(a),y(b),z(c){}
 CVector operator+(CVector v)const{return {x+v.x,y+v.y,z+v.z};}
 CVector operator-(CVector v)const{return {x-v.x,y-v.y,z-v.z};}
 CVector operator-()const{return {-x,-y,-z};}
 CVector operator*(float f)const{return {x*f,y*f,z*f};}
 float MagnitudeSqr()const{return x*x+y*y+z*z;}
 float Magnitude2D()const{return std::sqrt(x*x+y*y);}
 void Normalise(){float l=std::sqrt(MagnitudeSqr());x/=l;y/=l;z/=l;}
 float Heading()const{return std::atan2(-x,y);}
};
inline CVector CVector2D(float x,float y){return {x,y,0};}
inline float DotProduct(CVector a,CVector b){return a.x*b.x+a.y*b.y+a.z*b.z;}
struct CEntity{};struct CColPoint{CVector point,normal;};
enum {PED_IDLE,PEDMOVE_STILL,COUNT=4,MI_BUSKER1=85};
struct CPed {
 CVector position,m_vecMoveSpeed,m_moved;float m_fHealth=100;bool dead=false;int state=PED_IDLE;
 CVector &GetPosition(){return position;}bool DyingOrDead(){return dead;}int GetPedState(){return state;}
 void SetMoveState(int){}
};
struct Performer{bool playing=false;};
inline Performer performers[COUNT];inline CPed player,actor;
inline bool activeActor=false,available=true,pending=false,audioAttempted=false,paused=false,loaded=true;
inline int groupSize=0,variants[COUNT]={},stopCalls=0,requestCalls=0,createCalls=0,resetCalls=0;
inline CVector pitches[COUNT],groupCentre;
inline float groupHeading=0;inline uint32 requestTime=0,nextAttempt=0,interruptedAt=0,lastTime=0,nowTime=10000;
struct CPathNode{CVector pos;int firstLink=0,numLinks=1;};
struct Paths {
 int m_numCarPathNodes=0,m_numPathNodes=2;
 CPathNode m_pathNodes[2]={{{40,-1.5f,0},0,1},{{40,1.5f,0},1,1}};
 int ConnectedNode(int n){return n==0?1:0;}bool ConnectionCrossesRoad(int){return false;}
};
inline Paths ThePaths;
struct Camera{bool IsSphereVisible(CVector,float){return false;}};inline Camera TheCamera;
struct CWorld {
 static constexpr int PlayerInFocus=0;
 template<class... T>static bool ProcessLineOfSight(CVector start,CVector end,CColPoint &hit,CEntity *&,T...){
  CVector delta=end-start;
  if(delta.MagnitudeSqr()<9)return false;
  delta.Normalise();hit.point=start+delta*2;hit.normal=delta*-1;return true;
 }
};
struct CGeneral{static int GetRandomNumberInRange(int a,int b){assert(b>a);return b-1;}};
struct CTimer{static bool GetIsPaused(){return paused;}static uint32 GetTimeInMilliseconds(){return nowTime;}};
struct CReplay{static bool IsPlayingBack(){return false;}};
struct CCutsceneMgr{static bool IsCutsceneProcessing(){return false;}};
struct Frontend{bool m_bMenuActive=false;};inline Frontend FrontEndMenuManager;
struct CPools{static void *GetPedPool(){return &actor;}};
inline CPed *FindPlayerPed(){return &player;}inline CVector FindPlayerCentreOfWorld(int){return {};}
inline CPed *GetActor(int i){return i==0&&activeActor?&actor:nullptr;}
inline bool NearSafehouse(CVector){return false;}
inline bool GroundPitch(CVector &){return true;}inline bool BackedByWall(CVector,CVector){return true;}
inline bool FacesRoad(CVector,CVector){return true;}
inline void Log(const char*){}inline void UpdateAudio(bool){}
inline void ReleaseModels(){pending=false;}
inline void Reset(){resetCalls++;activeActor=false;pending=false;groupSize=0;interruptedAt=0;lastTime=0;nextAttempt=nowTime+2000;for(auto &p:performers)p.playing=false;}
inline void StopBand(CEntity*){stopCalls++;for(auto &p:performers)p.playing=false;}
inline void RequestGroup(){assert(groupSize==1);requestCalls++;pending=true;requestTime=nowTime;}
inline int CreateGroup(){assert(groupSize==1);createCalls++;actor.position=pitches[0];actor.dead=false;actor.state=PED_IDLE;activeActor=true;performers[0].playing=true;pending=false;return 1;}
struct CStreaming {
 static void LoadAllRequestedModels(bool){loaded=true;}
 static bool HasModelLoaded(int id){assert(id==MI_BUSKER1+variants[0]);return loaded;}
};
bool FindSoloPitch(bool manual);int SpawnNearby();void Process();

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <initializer_list>
struct CVector { float x,y,z; };
struct List { void InsertItem(void*) {} };
struct CEntity {
 CVector pos{1035.5625f,-700.75f,15.3125f};
 int model=1386,m_level=0; bool object=true,bIsBIGBuilding=false;
 bool bIsVisible=true,bUsesCollision=true;
 bool IsObject(){return object;} bool IsVehicle(){return false;}
 bool IsPed(){return false;} bool IsBuilding(){return false;}
 bool IsDummy(){return false;} bool GetIsStatic(){return true;}
 int GetModelIndex(){return model;} CVector &GetPosition(){return pos;}
 void Add(){}
};
struct CPhysical:CEntity {int m_audioEntityId;void AddToMovingList(){}};
struct Audio {void SetEntityStatus(int,bool){}} DMAudio;
struct CWorld {static List ms_bigBuildingsList[4];static void Add(CEntity*);};
List CWorld::ms_bigBuildingsList[4];
enum {BETA_GTA3DMap}; bool betaMap=true;
bool Re3FeatureEnabled(int){return betaMap;}
float Abs(float f){return std::fabs(f);}
#define TRUE true
#include "ProductionWorldAdd.inc"
void check(bool ok){if(!ok)std::abort();}
int main(){
 for(float y:{-700.75f,-699.375f}){
  CEntity door;door.pos.y=y;CWorld::Add(&door);
  check(!door.bIsVisible&&!door.bUsesCollision);
  betaMap=false;CWorld::Add(&door);
  check(door.bIsVisible&&door.bUsesCollision);betaMap=true;
 }
 CEntity other;other.model=395;CWorld::Add(&other);check(other.bIsVisible&&other.bUsesCollision);
 other.model=1386;other.pos.x+=1;CWorld::Add(&other);check(other.bIsVisible&&other.bUsesCollision);
 other.pos.x-=1;other.pos.z+=1;CWorld::Add(&other);check(other.bIsVisible&&other.bUsesCollision);
 other.pos.z-=1;other.object=false;CWorld::Add(&other);check(other.bIsVisible&&other.bUsesCollision);
 puts("PASS: production World::Add removes both obsolete bank-door leaves and collisions only on the beta map; retail reload and unrelated objects preserved.");
}

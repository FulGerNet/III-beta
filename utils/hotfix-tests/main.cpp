#undef NDEBUG
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <limits>
#include <initializer_list>
#define nil nullptr
using uint32=unsigned int;
using int32=int;
constexpr uint32 rpATOMICRENDER=4;
constexpr int BETA_GTA3DMap=0;
bool gta3d=true;
bool Re3FeatureEnabled(int){return gta3d;}
struct RwFrame {};
struct RpAtomic { RwFrame *frame;uint32 flags; };
struct RpClump { RpAtomic atomics[3]; };
RwFrame *RpAtomicGetFrame(RpAtomic *a){return a->frame;}
uint32 RpAtomicGetFlags(RpAtomic *a){return a->flags;}
void RpAtomicSetFlags(RpAtomic *a,uint32 f){a->flags=f;}
void RpClumpForAllAtomics(RpClump *c,RpAtomic*(*callback)(RpAtomic*,void*),void *d){for(auto &a:c->atomics)callback(&a,d);}
struct InstrumentVisibility { RwFrame *frame;bool visible; };
struct CBuilding { int model;int GetModelIndex(){return model;} };
struct CVector { float x,y,z; CVector(float a,float b,float c):x(a),y(b),z(c){} };
struct CColPoint {};
struct CEntity { bool bUsesCollision=true,bIsVisible=true,bDoNotRender=false; };
struct CStoredCollPoly {};
struct CColLine { CColLine(const CVector&,const CVector&){} };
struct CSector {};
constexpr float WORLD_MIN_X=-2000,WORLD_MIN_Y=-2000,WORLD_MAX_X=2000,WORLD_MAX_Y=2000;
constexpr int NUMSECTORS_X=100,NUMSECTORS_Y=100;
int gridAccesses=0;
struct CWorld {
 static void AdvanceCurrentScanCode(){}
 static int GetSectorIndexX(float x){return int((x+2000)/40);}
 static int GetSectorIndexY(float y){return int((y+2000)/40);}
 static CSector *GetSector(int x,int y){assert(x>=0&&x<100&&y>=0&&y<100);gridAccesses++;static CSector s;return &s;}
 static bool ProcessVerticalLineSector(CSector&,const CColLine&,CColPoint&,CEntity*&,bool,bool,bool,bool,bool,bool,CStoredCollPoly*){return true;}
 static bool ProcessVerticalLine(const CVector&,float,CColPoint&,CEntity*&,bool,bool,bool,bool,bool,bool,CStoredCollPoly*);
};
#include "ProductionHotfix.inc"
int main() {
 CColPoint point;CEntity *entity=nullptr;
 auto probe=[&](float x,float y){return CWorld::ProcessVerticalLine({x,y,45},-1000,point,entity,true,false,false,false,false,false,nullptr);};
 for(float x:{-2001.f,2000.f,1e30f,std::numeric_limits<float>::quiet_NaN(),std::numeric_limits<float>::infinity()}){
  assert(!probe(x,0));assert(!probe(0,x));
 }
 assert(gridAccesses==0);
 probe(std::nextafter(2000.f,0.f),0); // Float rounding at the last sector must also be safe.
 for(int x=400;x<=1000;x+=5)assert(probe(float(x),-930));
 RwFrame body,prop;RpClump clump{{{&body,5},{&prop,5},{&body,5}}};
 for(int i=0;i<200;i++){
  SetInstrumentVisibility(&clump,&prop,false);
  assert(clump.atomics[1].flags==1&&clump.atomics[0].flags==5&&clump.atomics[2].flags==5);
  SetInstrumentVisibility(&clump,&prop,true);assert(clump.atomics[1].flags==5);
 }
 SetInstrumentVisibility(nullptr,&prop,false);SetInstrumentVisibility(&clump,nullptr,false);
 CEntity blocker,ordinary;DisableGTA3DBridgeBlocker(&blocker,"sorry");DisableGTA3DBridgeBlocker(&ordinary,"nbbridgerda");
 assert(!blocker.bUsesCollision&&!blocker.bIsVisible&&blocker.bDoNotRender);
 assert(ordinary.bUsesCollision&&ordinary.bIsVisible&&!ordinary.bDoNotRender);
 CBuilding correct{1143},wrong{250};
 assert(ValidateSavedBuildingSwap(&correct,1143)==&correct);
 assert(ValidateSavedBuildingSwap(&wrong,1143)==nullptr);
 assert(ValidateSavedBuildingSwap(nullptr,1143)==nullptr);
 gta3d=false;CEntity classic;DisableGTA3DBridgeBlocker(&classic,"sorry");
 assert(classic.bUsesCollision&&classic.bIsVisible&&!classic.bDoNotRender);
 assert(ValidateSavedBuildingSwap(&wrong,1143)==&wrong);
 puts("PASS: invalid ground sectors rejected; instrument-only visibility; blocker disabled without deleting its slot; saved model swaps validated; classic mode preserved.");

}

#include <cstdio>
#include <cstdlib>
#include <vector>
using uint8=unsigned char;
struct RwRGBA {uint8 red,green,blue,alpha;};
struct RwSurfaceProperties {float ambient,specular,diffuse;};
struct RpMaterial {void *texture=nullptr;RwRGBA color;RwSurfaceProperties surfaceProps;};
struct RpGeometry {std::vector<RpMaterial*> materials;};
struct RpAtomic {RpGeometry *geometry;};
struct RpClump {std::vector<RpAtomic*> atomics;};
static RpGeometry *RpAtomicGetGeometry(RpAtomic *a){return a->geometry;}
static void RpGeometryForAllMaterials(RpGeometry *g,RpMaterial *(*f)(RpMaterial*,void*),void *c){for(auto *m:g->materials)f(m,c);}
static void RpClumpForAllAtomics(RpClump *clump,RpAtomic *(*f)(RpAtomic*,void*),void *c){for(auto *a:clump->atomics)f(a,c);}
enum {BETA_VehiclePack,TRACK_ELTRAIN,TRACK_SUBWAY};
bool enabled=true;bool Re3FeatureEnabled(int){return enabled;}
struct CClock {static unsigned hour;static unsigned GetHours(){return hour;}};unsigned CClock::hour;
RpMaterial glass{nullptr,{0,0,0,76},{1,0,1}},body{nullptr,{120,120,120,255},{1,0,1}};
RpGeometry geo{{&glass,&body}};RpAtomic atomic{&geo};RpClump clump{{&atomic}};
RwRGBA drawn;float ambient;
struct CEntity {void Render(){drawn=glass.color;ambient=glass.surfaceProps.ambient;if(body.color.red!=120)std::abort();}};
struct CTrain:CEntity {int m_nTrackId=TRACK_ELTRAIN;void *m_rwObject=&clump;RpClump *GetClump(){return &clump;}void Render();};
#include "ProductionTrainWindows.inc"
static void check(bool result){if(!result)std::abort();}
int main(){
 CTrain a,b;
 for(unsigned hour:{0u,5u,6u,12u,19u,20u,23u}) {
  CClock::hour=hour;a.Render();bool night=hour>=20 || hour<6;
  check((drawn.red==245 && drawn.alpha==255 && ambient==4)==night);
  check(glass.color.red==0 && glass.color.alpha==76 && glass.surfaceProps.ambient==1);
  b.m_nTrackId=TRACK_SUBWAY;b.Render();check(drawn.alpha==76 && drawn.red==0);
 }
 CClock::hour=23;enabled=false;a.Render();check(drawn.red==0 && drawn.alpha==76);
 puts("PASS: production train window lighting at night/day boundaries; shared materials restored; subway and package Off preserved");
}

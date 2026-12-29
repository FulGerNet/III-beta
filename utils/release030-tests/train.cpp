#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <cstdint>
#include <cmath>
#include <set>
using uint32=unsigned;
using uint8=unsigned char;using uintptr=uintptr_t;using RwUInt32=unsigned;using RwImVertexIndex=unsigned short;
#define nil nullptr
#define TRUE 1
#define FALSE 0
struct RwRGBA{uint8 red,green,blue,alpha;};struct RwV3d{float x,y,z;};
struct RwIm3DVertex{RwV3d p;RwRGBA c;};struct RwMatrix{};
struct RpMaterial{void *texture;RwRGBA color;};struct Triangle{unsigned short v[3],matId;};
struct MorphTarget{RwV3d *vertices;};struct Materials{RpMaterial **materials;};
struct RpGeometry{MorphTarget *morphTargets;int numTriangles;Triangle *triangles;Materials matList;};
struct RpAtomic{RpGeometry *geometry;};struct RpClump{std::vector<RpAtomic*> atomics;};
static RpGeometry *RpAtomicGetGeometry(RpAtomic *a){return a->geometry;}
RwMatrix frame;static RwMatrix *RpAtomicGetFrame(RpAtomic*){return &frame;}
static RwMatrix *RwFrameGetLTM(RwMatrix *f){return f;}
static void RpClumpForAllAtomics(RpClump *c,RpAtomic *(*f)(RpAtomic*,void*),void *p){for(auto *a:c->atomics)f(a,p);}
static void RwIm3DVertexSetPos(RwIm3DVertex *v,float x,float y,float z){v->p={x,y,z};}
static void RwIm3DVertexSetRGBA(RwIm3DVertex *v,int r,int g,int b,int a){v->c={(uint8)r,(uint8)g,(uint8)b,(uint8)a};}
enum{rwRENDERSTATEZWRITEENABLE,rwRENDERSTATEZTESTENABLE,rwRENDERSTATEVERTEXALPHAENABLE,rwRENDERSTATESRCBLEND,rwRENDERSTATEDESTBLEND,rwRENDERSTATECULLMODE,rwRENDERSTATETEXTURERASTER};
enum{rwCULLMODECULLNONE=1,rwIM3D_VERTEXXYZ=2,rwIM3D_VERTEXRGBA=4,rwPRIMTYPETRILIST=3};
std::array<uintptr,7> states;bool alphaFinished;int draws,drawnVertices;std::vector<RwIm3DVertex> submitted;
void check(bool x){if(!x)std::abort();}
static void RwRenderStateGet(int key,void *out){if(key==rwRENDERSTATETEXTURERASTER)*(void**)out=(void*)states[key];else *(RwUInt32*)out=(RwUInt32)states[key];}
static void RwRenderStateSet(int key,void *value){states[key]=(uintptr)value;}
static bool RwIm3DTransform(RwIm3DVertex *v,unsigned n,RwMatrix *m,unsigned flags){check(m==&frame);check(flags==(rwIM3D_VERTEXXYZ|rwIM3D_VERTEXRGBA));submitted.assign(v,v+n);return true;}
static void RwIm3DRenderIndexedPrimitive(int type,RwImVertexIndex *idx,unsigned n){
 check(alphaFinished);check(type==rwPRIMTYPETRILIST);check(n==144);check(states[rwRENDERSTATETEXTURERASTER]==0);check(states[rwRENDERSTATEZTESTENABLE]==TRUE);
 for(unsigned i=0;i<n;i++){check(idx[i]==i);auto c=submitted[i].c;check(c.red==255&&c.green==255&&c.blue==255&&c.alpha==255);}
 draws++;drawnVertices+=n;
}
static void RwIm3DEnd(){}
enum{BETA_VehiclePack,BETA_TrainWindowLights,TRACK_ELTRAIN,TRACK_SUBWAY};bool enabled=true,nightLights=true;bool Re3FeatureEnabled(int feature){return enabled && (feature!=BETA_TrainWindowLights || nightLights);}
struct CClock{static unsigned hour;static unsigned GetHours(){return hour;}};unsigned CClock::hour;
#include "BetaTrainFixture.inc"
// Reproduce CVehicleModelInfo::SetEnvironmentMapCB assigning gpWhiteTexture.
int whiteTexture;RpMaterial glass{&whiteTexture,{0,0,0,76}};RpMaterial *materials[]={&glass};
MorphTarget morph{fixtureVertices};RpGeometry geo{&morph,48,fixtureTriangles,{materials}};RpAtomic atomic{&geo};RpClump clump{{&atomic}};
struct CVector {
 float x,y,z;CVector(float a=0,float b=0,float c=0):x(a),y(b),z(c){}
 CVector operator-(const CVector &b)const{return {x-b.x,y-b.y,z-b.z};}
 CVector operator+(const CVector &b)const{return {x+b.x,y+b.y,z+b.z};}
 CVector operator*(float f)const{return {x*f,y*f,z*f};}
 CVector &operator+=(const CVector &b){x+=b.x;y+=b.y;z+=b.z;return *this;}
 CVector &operator-=(const CVector &b){x-=b.x;y-=b.y;z-=b.z;return *this;}
 CVector &operator*=(float f){x*=f;y*=f;z*=f;return *this;}
 float MagnitudeSqr()const{return x*x+y*y+z*z;}
 void Normalise(){float l=std::sqrt(MagnitudeSqr());if(l>0)*this*=1/l;}
};
CVector CrossProduct(CVector a,CVector b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float DotProduct(CVector a,CVector b){return a.x*b.x+a.y*b.y+a.z*b.z;}
struct TestMatrix{CVector operator*(CVector p){return p;}};
struct Camera{CVector pos;CVector GetPosition(){return pos;}}TheCamera;
static void RwV3dTransformPoints(RwV3d *o,RwV3d *i,int,RwMatrix*){*o=*i;}
std::set<uint32> coronaIds;int pointCount;
struct CCoronas{
 enum{TYPE_NORMAL,FLARE_NONE,REFLECTION_ON,LOSCHECK_ON,STREAK_OFF};
 static void RegisterCorona(uint32 id,int r,int g,int b,int a,CVector p,float size,float range,int,int,int,int,int,float){
  check(r==255&&g==255&&b==255&&a>0&&size>0&&range>0);coronaIds.insert(id);
 }
};
struct CPointLights{
 enum{LIGHT_POINT,FOG_NONE};
 static void AddLight(int,CVector p,CVector,float radius,float r,float g,float b,int,bool){check(radius==7&&r==1.35f&&g==1.35f&&b==1.35f);pointCount++;}
};
struct CTrain{int m_nTrackId=TRACK_ELTRAIN;void *m_rwObject=&clump;RpClump *GetClump(){return &clump;}CVector GetPosition(){return {};}TestMatrix GetMatrix(){return {};}void RenderWindowLights();void RegisterWindowGlow();};
#include "ProductionTrainWindows.inc"
#include "ProductionTrainGlow.inc"
int main(){
 CTrain train;alphaFinished=true;
 for(unsigned hour:{0u,6u,7u,12u,18u,19u,23u}){
  CClock::hour=hour;draws=drawnVertices=0;states={1,1,1,5,6,2,(uintptr)&whiteTexture};auto saved=states;
  train.RenderWindowLights();bool night=hour>=19||hour<7;
  check(draws==(night?1:0));check(drawnVertices==(night?144:0));check(states==saved);
  check(glass.texture==&whiteTexture&&glass.color.alpha==76&&glass.color.red==0);
 }
 CClock::hour=23;draws=0;train.m_nTrackId=TRACK_SUBWAY;train.RenderWindowLights();check(draws==0);
 train.m_nTrackId=TRACK_ELTRAIN;enabled=false;train.RenderWindowLights();check(draws==0);
 enabled=true;nightLights=false;train.RenderWindowLights();check(draws==0);
 pointCount=0;coronaIds.clear();train.RegisterWindowGlow();check(coronaIds.empty()&&pointCount==0);
 nightLights=true;pointCount=0;coronaIds.clear();
 for(CVector camera:{CVector(20,0,3),CVector(-20,0,3),CVector(0,20,3),CVector(0,-20,3)}){TheCamera.pos=camera;train.RegisterWindowGlow();}
 check(coronaIds.size()==24);check(pointCount==16);
 coronaIds.clear();pointCount=0;CClock::hour=12;train.RegisterWindowGlow();check(coronaIds.empty()&&pointCount==0);
 CClock::hour=23;train.m_nTrackId=TRACK_SUBWAY;train.RegisterWindowGlow();check(coronaIds.empty()&&pointCount==0);
 train.m_nTrackId=TRACK_ELTRAIN;enabled=false;train.RegisterWindowGlow();check(coronaIds.empty()&&pointCount==0);
 puts("PASS: production glow finds 24 beta window panes, registers white lamp halos and four point lights per wagon; day, subway and package Off stay dark.");
 puts("PASS: all 48 actual beta-train glass triangles emit white with runtime white texture; night/day bounds, subway, package Off and render-state restoration verified.");
}

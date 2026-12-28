#pragma once
#include <cassert>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <vector>
#define nil nullptr
constexpr int MI_PLAYER=0,rpCLUMP=16,rpATOMICRENDER=4;
constexpr int BETA_MariaLuigi=39;
inline bool Re3FeatureEnabled(int) { return true; }
constexpr float PI=3.14159265f;
inline void Check(bool value){if(!value)std::abort();}
struct RwMatrix{float marker=0;};
struct RwFrame{RwMatrix matrix;const char *name="Shead";};
struct RpAtomic{RwFrame *frame=nullptr;int flags=0;};
struct RpClump{std::vector<RpAtomic*> atomics;RwFrame root;};
struct RpHAnimHierarchy{};
inline int clones=0,destroyed=0,framesDestroyed=0,betaRenders=0,retailRenders=0;
inline float renderedMarker;
inline RpHAnimHierarchy hierarchy;
inline RpClump retail,player;
inline RwFrame *RpAtomicGetFrame(RpAtomic *a){return a->frame;}
inline const char *GetFrameNodeName(RwFrame *f){return f->name;}
inline RwFrame *RwFrameCreate(){return new RwFrame;}
inline void RwFrameDestroy(RwFrame *f){delete f;framesDestroyed++;}
inline void RpAtomicDestroy(RpAtomic *a){delete a;destroyed++;}
inline RpAtomic *RpAtomicClone(RpAtomic*){clones++;return new RpAtomic;}
inline void RpAtomicSetFrame(RpAtomic *a,RwFrame *f){a->frame=f;}
inline void RpAtomicSetFlags(RpAtomic *a,int flags){a->flags=flags;}
inline void RpAtomicSetRenderCallBack(RpAtomic*,void*){}
inline void RpClumpForAllAtomics(RpClump *c,RpAtomic*(*cb)(RpAtomic*,void*),void *data){for(auto *a:c->atomics)cb(a,data);}
inline int RwObjectGetType(void*){return rpCLUMP;}
inline RpAtomic *GetFirstAtomic(RpClump *c){return c->atomics[0];}
inline RwFrame *RpClumpGetFrame(RpClump *c){return &c->root;}
inline RwFrame *GetFirstChild(RwFrame *f){return f;}
inline RpHAnimHierarchy *RpHAnimFrameGetHierarchy(RwFrame*){return &hierarchy;}
inline void RpSkinAtomicSetHAnimHierarchy(RpAtomic*,RpHAnimHierarchy*){}
inline RpHAnimHierarchy *RpSkinAtomicGetHAnimHierarchy(RpAtomic*){return &hierarchy;}
inline void RpHAnimHierarchyUpdateMatrices(RpHAnimHierarchy*){}
inline const RwMatrix *RwFrameGetLTM(RwFrame *f){return &f->matrix;}
inline RwMatrix *RwFrameGetMatrix(RwFrame *f){return &f->matrix;}
inline void RwFrameUpdateObjects(RwFrame*){}
inline void RpAtomicRender(RpAtomic *a){Check(a->flags==rpATOMICRENDER);betaRenders++;renderedMarker=a->frame->matrix.marker;}
struct CGeneral{static int faststricmp(const char *a,const char *b){return _stricmp(a,b);}};
struct CPlayerSkin{inline static bool beta=true;static bool IsBetaActive(){return beta;}};
struct CBaseModelInfo{
 const char *name;void *object;
 const char *GetModelName(){return name;}
 void *GetRwObject(){return object;}
};
struct CModelInfo{
 inline static CBaseModelInfo playerModel={"player",&player},headModel={"playerh",&retail};
 static CBaseModelInfo *GetModelInfo(int id){return id==MI_PLAYER?&playerModel:&headModel;}
};
struct CMatrix{
 CMatrix(){} CMatrix(const RwMatrix*){}
 void SetRotateY(float){}
 CMatrix operator*(const CMatrix&){return {};}
};
struct CEntity{
 void *m_rwObject=nullptr;int id=1;CMatrix m_matrix;
 int GetModelIndex(){return id;}
 void CreateRwObject(){m_rwObject=&retail;}
 void DeleteRwObject(){m_rwObject=nullptr;}
 void UpdateRwFrame(){}
};
struct CObject:CEntity{void Render(){retailRenders++;}};
struct CCutsceneHead:CObject{
 RwFrame *m_pHeadNode=nullptr;RpAtomic *m_betaHead=nullptr;
 ~CCutsceneHead();void DeleteBetaHead();void CreateRwObject();void DeleteRwObject();void Render();
};

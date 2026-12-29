#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cmath>
#include <initializer_list>
#include <cstring>
#include "../../src/renderer/SpriteProjection.h"
using uint32=uint32_t;
constexpr int MODELINFOSIZE=5500;
struct CSimpleModelInfo {
 char name[24];int count,m_firstDamaged;float distances[3];uint32 flags;
 void SetModelName(const char *n){strcpy(name,n);}
 void SetNumAtomics(int n){count=n;}
 void SetLodDistances(const float *v){for(int i=0;i<3;i++)distances[i]=v[i];}
 void SetTexDictionary(const char*){}
};
struct CModelInfo {static CSimpleModelInfo model;static int calls;static CSimpleModelInfo *AddSimpleModel(int){++calls;return &model;}};
CSimpleModelInfo CModelInfo::model;int CModelInfo::calls;
void SetModelInfoFlags(CSimpleModelInfo *m,uint32 flags){m->flags=flags;}
void MatchModelString(const char*,int){}
struct CFileLoader {static void LoadObject(const char*);};
#include "ProductionObjectParser.inc"
static void check(bool result){if(!result)std::abort();}
int main() {
 for(int i=0;i<200;i++) {
  CFileLoader::LoadObject("1402 parktable1 benches 2 47 47 72");check(CModelInfo::model.flags==72);
  CFileLoader::LoadObject("1402 parktable1 benches 2 47 47");check(CModelInfo::model.flags==0);
  CFileLoader::LoadObject("1393 lamppost1 dynsigns 2 59 58");check(CModelInfo::model.flags==0);
  CFileLoader::LoadObject("1335 phonebooth1 dynphn 1 42");check(CModelInfo::model.flags==0);
  CFileLoader::LoadObject("400 ground generic 3 100 180 250");check(CModelInfo::model.flags==0);
 }
 int calls=CModelInfo::calls;CFileLoader::LoadObject("400 bad generic 4 100 0");check(calls==CModelInfo::calls);
 CFileLoader::LoadObject("5500 bad generic 1 100 0");check(calls==CModelInfo::calls);
 for(float aspect:{4.f/3.f,16.f/9.f})for(float width:{640.f,1920.f}) {
  float height=width/(16.f/9.f),x,y;
  SpriteProjection::Scale(width,height,.7f,.7f/aspect,100.f,x,y);
  float presentationX=aspect/(width/height);
  check(std::abs(x*presentationX/y-1.f)<1e-5f);
  float a,b;SpriteProjection::Scale(width,height,1.4f,1.4f/aspect,100.f,a,b);
  check(std::abs(a/x-.5f)<1e-5f && std::abs(b/y-.5f)<1e-5f);
 }
 puts("PASS: production IDE parser defaults, invalid records, 4:3/16:9 sprite projection and zoom");
}

#include <rw.h>
#include <cstdio>
#include <cmath>
using namespace rw;
int main(int argc,char **argv){
 setbuf(stdout,nullptr);Engine::init();registerHAnimPlugin();registerSkinPlugin();registerMatFXPlugin();Engine::open(nullptr);Engine::start();Texture::setLoadTextures(false);
 for(int f=1;f<argc;f++){
  StreamFile stream;if(!stream.open(argv[f],"rb"))return 2;
  if(!findChunk(&stream,ID_CLUMP,nullptr,nullptr))return 3;
  Clump *c=Clump::streamRead(&stream);if(!c){printf("FAIL loading %s\n",argv[f]);return 4;}
  int count=0;
  FORLIST(lnk,c->atomics){
   Atomic *a=Atomic::fromClump(lnk);Geometry *g=a->geometry;if(!g||g->numVertices<=0)return 5;
   for(int i=0;i<g->numTriangles;i++)for(int j=0;j<3;j++)if(g->triangles[i].v[j]>=g->numVertices)return 6;
   for(int i=0;i<g->numVertices;i++){
    auto v=g->morphTargets[0].vertices[i];if(!std::isfinite(v.x)||!std::isfinite(v.y)||!std::isfinite(v.z))return 7;
   }
   count++;
  }
  Clump *copy=c->clone();if(!copy||copy->countAtomics()!=count)return 8;
  copy->destroy();c->destroy();stream.close();printf("PASS native librw load/clone/destroy: %s (%d atomics)\n",argv[f],count);
 }
 return 0;
}

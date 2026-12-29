// Resolve actual weapon/street-furniture materials with the native librw reader.
#include <rw.h>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>
static int missing,lookups;
static rw::Texture *Find(const char *name) {
 ++lookups;auto *texture=rw::TexDictionary::getCurrent()->find(name);
 if(!texture) {fprintf(stderr,"Missing texture: %s\n",name);++missing;}
 return texture;
}
static rw::Texture *NoExternalTexture(const char*,const char*) {return nullptr;}
int main(int argc,char **argv) {
 if(argc<3)return 2;
 rw::Engine::init();rw::Engine::open(nullptr);rw::Engine::start();
 rw::Texture::setLoadTextures(true);rw::Texture::setCreateDummies(false);
 rw::Texture::findCB=Find;rw::Texture::readCB=NoExternalTexture;
 auto *dictionary=rw::TexDictionary::create();rw::TexDictionary::setCurrent(dictionary);
 std::ifstream names(argv[1]);std::string name;
 while(std::getline(names,name)) {
  if(name.empty() || name.size()>31)return 2;
  auto *texture=rw::Texture::create(rw::Raster::create(1,1,32,rw::Raster::DONTALLOCATE));
  strcpy(texture->name,name.c_str());dictionary->add(texture);
 }
 int clumps=0;
 for(int i=2;i<argc;i++) {
  std::ifstream input(argv[i],std::ios::binary);
  std::vector<char> bytes((std::istreambuf_iterator<char>(input)),{});
  if(bytes.empty())return 2;
  rw::StreamMemory stream;stream.open((rw::uint8*)bytes.data(),(rw::uint32)bytes.size());
  while(rw::findChunk(&stream,rw::ID_CLUMP,nullptr,nullptr)) {
   auto *clump=rw::Clump::streamRead(&stream);
   if(!clump || !clump->countAtomics())return 3;
   clump->destroy();++clumps;
  }
 }
 printf("Parsed %d clumps; %d native texture lookups; %d unresolved materials\n",clumps,lookups,missing);
 return clumps && lookups && !missing?0:1;
}

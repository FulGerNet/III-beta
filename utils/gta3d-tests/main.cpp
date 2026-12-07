// Read the installed DFFs with the same librw parser used by the game.
#include <rw.h>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <fstream>
#include <set>
struct Entry { uint32_t offset, sectors; char name[24]; };
int main(int argc, char **argv) {
 if (argc < 2) return 2;
 std::string stem=argv[1];
 std::set<std::string> wanted;
 if (argc > 2) { std::ifstream input(argv[2]);std::string line;while(std::getline(input,line)) wanted.insert(line); }
 rw::Engine::init();
 rw::Engine::open(nullptr);rw::Engine::start();
 rw::Texture::setLoadTextures(false);rw::Texture::setCreateDummies(true);
 FILE *directory=fopen((stem+".dir").c_str(),"rb"),*image=fopen((stem+".img").c_str(),"rb");
 if (!directory || !image) return 2;
 Entry entry;int count=0;
 while (fread(&entry,sizeof(entry),1,directory)==1) {
  std::string name(entry.name);
  if (name.size()<4 || name.substr(name.size()-4)!=".dff" || (!wanted.empty() && !wanted.count(name))) continue;
  std::vector<uint8_t> data(entry.sectors*2048);
  fseek(image,entry.offset*2048L,SEEK_SET);
  if(fread(data.data(),1,data.size(),image)!=data.size()) return 3;
  rw::StreamMemory stream;stream.open(data.data(),(uint32_t)data.size());
  if(!rw::findChunk(&stream,rw::ID_CLUMP,nullptr,nullptr)) { fprintf(stderr,"FAIL header: %s\n",entry.name);return 1; }
  printf("Reading %s\n",entry.name);fflush(stdout);
  rw::Clump *clump=rw::Clump::streamRead(&stream);
  printf("Parsed %s: %p\n",entry.name,(void*)clump);fflush(stdout);
  if(!clump || clump->countAtomics()==0) { fprintf(stderr,"FAIL clump: %s\n",entry.name);return 1; }
  clump->destroy();count++;
 }
 fclose(directory);fclose(image);
 printf("PASS: %d installed DFFs parsed by librw\n",count);
 return count>0 ? 0 : 1;
}

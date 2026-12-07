#include "../../src/extras/BetaPedCatalog.h"
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <set>
int main(int argc,char **argv) {
 using namespace BetaPedCatalog;
 // Categories are exclusive, including story aliases allocated above base slots.
 if(CategoryFor(3,82,false,false)!=COMMON_PEDS ||
    CategoryFor(82,82,false,false)!=COMMON_PEDS ||
    CategoryFor(0,82,false,true)!=STORY_PEDS ||
    CategoryFor(2000,82,true,false)!=STORY_PEDS ||
    CategoryFor(83,82,false,false)!=EXTRA_PEDS ||
    CategoryFor(85,82,false,false)!=EXTRA_PEDS ||
    CategoryFor(3000,82,false,false)!=EXTRA_PEDS)return 9;
 if(argc==2 && std::string(argv[1])=="--categories") {
  std::cout<<"PASS: common peds, story characters and extras are separate.\n";return 0;
 }
 if(argc>2 && std::string(argv[1])=="--peds") {
  for(int i=2;i<argc;i++) {
   std::ifstream file(argv[i],std::ios::binary);
   std::vector<uint8_t> data((std::istreambuf_iterator<char>(file)),{});
   if(!file || !BetaPedCatalog::IsPedClump(data.data(),data.size())) {
    std::cerr<<"Invalid pedestrian hierarchy: "<<argv[i]<<"\n";return 8;
   }
  }
  std::cout<<"Verified "<<argc-2<<" native pedestrian hierarchies.\n";return 0;
 }
 if(argc!=2)return 2;
 std::ifstream dir(std::string(argv[1])+"/models/gta3.dir",std::ios::binary),img(std::string(argv[1])+"/models/gta3.img",std::ios::binary);
 if(!dir||!img)return 3;
 struct Entry {uint32_t offset,size;char name[24];} entry;
 std::set<std::string> bodies;int rejected=0;
 while(dir.read((char*)&entry,sizeof(entry))) {
  std::string name(entry.name);for(char &c:name)if(c>='A'&&c<='Z')c+='a'-'A';if(name.size()<4||name.substr(name.size()-4)!=".dff")continue;
  std::vector<uint8_t> data(entry.size*2048);img.seekg(uint64_t(entry.offset)*2048);img.read((char*)data.data(),data.size());if(!img)return 4;
  bool valid=BetaPedCatalog::IsPedClump(data.data(),data.size());
  if(valid) {bodies.insert(name); std::cout<<name<<"\n";if(BetaPedCatalog::IsPedClump(data.data(),11))return 5;}
  else rejected++;
 }
 for(auto name:{"fbi.dff","asuka.dff","cat.dff","eight.dff"})if(!bodies.count(name)){std::cerr<<"Missing "<<name;return 6;}
 for(auto name:{"asukah.dff","cath.dff","eight_h.dff","landstal.dff"})if(bodies.count(name))return 7;
 std::cout<<"Verified "<<bodies.size()<<" complete pedestrian bodies; excluded "<<rejected<<" non-pedestrian clumps.\n";
}

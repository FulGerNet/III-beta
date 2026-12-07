#include <cstdio>
#include <cstring>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>
using uint32=uint32_t;
using wchar=char16_t;
constexpr int SLOT_COUNT=8;
enum Feature { BETA_GTA3DMap, BETA_Darkel };
unsigned profileFlags;
bool Re3FeatureEnabled(Feature feature){return profileFlags & (feature==BETA_GTA3DMap?1:2);}
void AsciiToUnicode(const char *text,wchar *out){while(*text)*out++=*text++;*out=0;}
#include "ProductionSaveProfiles.inc"
int main(int argc,char **argv){
 if(argc!=2)return 2;
 auto root=std::filesystem::absolute(argv[1]);std::filesystem::create_directories(root);std::filesystem::current_path(root);
 for(unsigned flags=0;flags<4;flags++){
  std::filesystem::create_directories(saveFolders[flags]);
  std::string file=std::string(saveFolders[flags])+"/GTA3sf1.b";
  {std::ofstream stream(file,std::ios::binary);int size=100;wchar name[24]={u'T',u'e',u's',u't'};stream.write((char*)&size,4);stream.write((char*)name,sizeof(name));stream<<"original checksum data";}
  auto before=std::filesystem::file_size(file);
  if(ReadProfile(file.c_str(),flags)!=(flags&2) || FolderProfile(file.c_str())!=(flags&2))return 3;
  profileFlags=flags;WriteProfile(file.c_str());
  if(std::filesystem::file_size(file)!=before+sizeof(ProfileFooter) || ReadProfile(file.c_str(),3-flags)!=(flags&2))return 4;
  // Embedded metadata wins even when a file is copied into another profile.
  std::filesystem::copy_file(file,"copied.b",std::filesystem::copy_options::overwrite_existing);
  if(ReadProfile("copied.b",3-flags)!=(flags&2))return 5;
 }
 ScanSaveChoices();if(saveChoiceCount!=4)return 7;
 for(int i=0;i<4;i++)if(saveChoices[i].slot!=0 || saveChoices[i].flags!=(unsigned(i)&2))return 8;
 puts("PASS: two script profiles, legacy folder discovery, copied saves and map-independent metadata.");
}

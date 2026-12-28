#include <vector>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <string>
#include <algorithm>
using uint8=uint8_t;using uint32=uint32_t;using int32=int32_t;
#define nil nullptr
#define PUSH_MEMID(x)
#define POP_MEMID()
#define debug(...) ((void)0)
struct ColHeader { uint32 ident,size; };
static uint8 work_buff[55000];
static std::vector<uint8> fileData;
static size_t cursor;
static int closed,calls;
static std::vector<uint8> parsed;
static size_t expectedPayload;
static bool existing;
static std::string parsedName;
struct CColModel {};
struct CBaseModelInfo {
 CColModel model;
 CColModel *GetColModel(){ return existing?&model:nullptr; }
 void SetColModel(CColModel *m,bool){delete m;}
};
static CBaseModelInfo info;
struct CModelInfo {static CBaseModelInfo *GetModelInfo(const char *n,void*) {parsedName=n;return &info;}};
struct CFileMgr {
 static int OpenFile(const char*,const char*) {cursor=0;return 1;}
 static int32 Read(int,char *out,size_t count) {auto n=std::min(count,fileData.size()-cursor);std::memcpy(out,fileData.data()+cursor,n);cursor+=n;return (int32)n;}
 static void CloseFile(int){closed++;}
};
struct CFileLoader {
 static void LoadCollisionFile(const char*);
 static void LoadCollisionModel(uint8 *data,CColModel&,char*) {calls++;parsed.assign(data,data+expectedPayload);}
};
#include "ProductionCollision.inc"
static void check(bool result,const char *label) {if(!result){fprintf(stderr,"FAIL: %s\n",label);exit(1);}}
int main(int argc,char **argv) {
 check(argc==2,"stadium collision input provided");
 std::ifstream input(argv[1],std::ios::binary);check(input.good(),"stadium collision source exists");
 std::vector<uint8> record((std::istreambuf_iterator<char>(input)),{});
 check(record.size()>sizeof(work_buff),"real stadium exceeds the legacy buffer");
 ColHeader header;std::memcpy(&header,record.data(),sizeof(header));
 check(header.size+8==record.size(),"complete single stadium record");expectedPayload=header.size-24;
 for(bool reuse:{false,true}) {
  existing=reuse;fileData=record;calls=closed=0;std::memset(work_buff,0xA7,sizeof(work_buff));
  CFileLoader::LoadCollisionFile("stadium.col");
  check(calls==1&&closed==1,"large collision loads once and closes");
  check(std::equal(parsed.begin(),parsed.end(),record.begin()+32),"all stadium payload bytes reach the parser intact");
  check(std::all_of(std::begin(work_buff),std::end(work_buff),[](uint8 b){return b==0xA7;}),"global scratch buffer remains unchanged");
 }
 fileData=record;fileData.resize(record.size()-1);calls=closed=0;CFileLoader::LoadCollisionFile("truncated.col");
 check(calls==0&&closed==1,"truncated payload is rejected");
 fileData.assign(record.begin(),record.begin()+7);calls=closed=0;CFileLoader::LoadCollisionFile("header.col");
 check(calls==0&&closed==1,"partial header is rejected");
 fileData=record;uint32 huge=0xFFFFFFFF;std::memcpy(fileData.data()+4,&huge,4);calls=closed=0;CFileLoader::LoadCollisionFile("oversized.col");
 check(calls==0&&closed==1,"unreasonable allocation is rejected");
 puts("PASS: production loader reads the actual 60 KB stadium collision without touching global scratch memory; rejects truncated headers/payloads and unreasonable sizes.");
}

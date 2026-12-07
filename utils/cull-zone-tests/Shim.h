#pragma once
#include <cstdint>
#include <cstdio>
#include <cmath>
inline float Sqrt(float value){return std::sqrt(value);}
inline int Max(int a,int b){return a>b?a:b;}
using int32=int32_t;
using int16=int16_t;
using uint16=uint16_t;
#define nil nullptr
constexpr int NUMBUILDINGS=5500, NUMTREADABLES=1536, NUMCULLZONES=512, NUMATTRIBZONES=288, NUMZONEINDICES=55000;
struct CVector { float x=0,y=0,z=0; CVector()=default; CVector(float a,float b,float c):x(a),y(b),z(c){} };
#include "ZoneCull.h"
namespace BetaMultiplayer {
 inline int map=-1;
 inline bool IsActive(){return map>=0;}
}
enum Re3BetaFeature { BETA_GTA3DMap };
inline bool gta3dMapActive=false;
inline bool Re3FeatureEnabled(Re3BetaFeature) { return gta3dMapActive; }
inline CVector cameraPosition;
inline int frameCounter=0, zoneEntries=0, zoneExits=0, subwayChanges=0;
struct Camera { CVector GetGameCamPosition(){return cameraPosition;} };
inline Camera TheCamera;
struct CTimer { static int GetFrameCounter(){return frameCounter;} };
inline CVector FindPlayerCoors(){return cameraPosition;}
class CFileMgr {
public:
 inline static const char *fixture=nullptr;
 inline static FILE *file=nullptr;
 inline static int opens=0;
 static void SetDir(const char*){}
 static int OpenFile(const char*,const char*) { opens++; fopen_s(&file,fixture,"rb");return file?1:0; }
 static size_t Read(int,char *buffer,size_t bytes) { return fread(buffer,1,bytes,file); }
 static int CloseFile(int){return fclose(file);}
};

#include "Shim.h"
void CCullZone::DoStuffEnteringZone(){zoneEntries++;}
void CCullZone::DoStuffLeavingZone(){zoneExits++;}
void CCullZones::MarkSubwayAsInvisible(bool){subwayChanges++;}

static bool LoadRetail()
{
 BetaMultiplayer::map=-1;
 gta3dMapActive=false;
 CCullZones::Init();
 CCullZones::ResolveVisibilities();
 return CCullZones::NumCullZones>0 && CCullZones::NumCullZones<=NUMCULLZONES;
}
int main(int argc,char **argv)
{
 if(argc!=2)return 2;
 CFileMgr::fixture=argv[1];
 CVector spawns[]={CVector(983.0706f,-446.9351f,14.9673f),CVector(907.8178f,-682.0280f,14.9727f),CVector(475.9239f,-334.5844f,153.0719f),CVector(1179.4832f,-750.8001f,40.3488f),CVector(-1216.9498f,165.4958f,66.5847f)};
 if(!LoadRetail())return 3;
 for(int i=0;i<5;i++) {
  bool inside=CCullZones::FindCullZoneForCoors(spawns[i])>=0;
  if(inside!=(i!=2))return 4;
 }
 if(CCullZones::FindCullZoneForCoors(CVector(475.9239f,-334.5844f,30))<0)return 5;
 for(int map=0;map<5;map++) {
  if(!LoadRetail())return 6;
  CCullZones::ForceCullZoneCoors(spawns[0]);
  if(CCullZones::OldCullZone<0)return 7;
  int oldEntries=zoneEntries,oldExits=zoneExits,oldOpens=CFileMgr::opens,oldSubway=subwayChanges;
  BetaMultiplayer::map=map;
  CCullZones::ResolveVisibilities();
  if(CCullZones::NumCullZones || CCullZones::NumAttributeZones || CCullZones::OldCullZone!=-1)return 8;
  for(auto p:spawns)CCullZones::ForceCullZoneCoors(p);
  for(int z=160;z>=-80;z--) {
   cameraPosition=CVector(475.9239f,-334.5844f,float(z));
   CCullZones::ForceCullZoneCoors(cameraPosition);
   for(frameCounter=0;frameCounter<8;frameCounter++)CCullZones::Update();
  }
  if(zoneEntries!=oldEntries || zoneExits!=oldExits || CFileMgr::opens!=oldOpens || subwayChanges!=oldSubway)return 9;
  if(CCullZones::bCurrentSubwayIsInvisible)return 10;
 }
 // Reproduce the reported GTA 3D crash path with the actual retail cache:
 // entering a zone before changing to a city with different building pools.
 if(!LoadRetail())return 13;
 CCullZones::ForceCullZoneCoors(spawns[0]);
 int entriesBefore=zoneEntries,exitsBefore=zoneExits,opensBefore=CFileMgr::opens;
 gta3dMapActive=true;
 CCullZones::ResolveVisibilities();
 if(CCullZones::NumCullZones || CCullZones::NumAttributeZones || CCullZones::OldCullZone!=-1)return 14;
 for(auto p:spawns)CCullZones::ForceCullZoneCoors(p);
 for(frameCounter=0;frameCounter<16;frameCounter++)CCullZones::Update();
 if(zoneEntries!=entriesBefore || zoneExits!=exitsBefore || CFileMgr::opens!=opensBefore)return 15;
 gta3dMapActive=false;
 if(!LoadRetail())return 11;
 int entries=zoneEntries;
 CCullZones::ForceCullZoneCoors(spawns[0]);
 if(zoneEntries!=entries+1)return 12;
 puts("PASS: real retail cache reproduces four spawn-zone hits and Tower descent at z=30; production multiplayer and GTA 3D setup reject stale indices, all five spawns and 160-to-minus80 descent stay safe, normal-game culling resumes. No game launched.");
}

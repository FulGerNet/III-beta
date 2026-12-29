#pragma once
#include <cstdio>
#include <cstdlib>
#include <cstring>
inline void Check(bool ok) { if(!ok) std::abort(); }
inline int rebuilds, shutdowns, clears;
namespace BetaMultiplayer {
inline int activeMap=-1,selectedMap=-1;
inline bool IsActive() {return activeMap>=0;}
}
struct Menu {
 bool m_bWantToLoad=false;
 void UnloadTextures() {}
};
inline Menu FrontEndMenuManager;
namespace BetaNoclip {inline void Reset(){}}
namespace BetaBuskers {inline void Reset(){}}
namespace BetaLcsPeds {inline void Reset(){}}
namespace BirdsMenu {inline void Reset(){}}
struct CReplay {static void FinishPlayback(){} static void EmptyReplayBuffer(){}};
struct Audio {void DestroyAllGameCreatedEntities(){}};
inline Audio DMAudio;
struct Player {void Clear(){clears++;}};
struct CWorld {
 inline static Player Players[1];
 static void ClearForRestart() {
  if(FrontEndMenuManager.m_bWantToLoad) Check(!BetaMultiplayer::IsActive());
 }
};
struct CGarages {static void SetAllDoorsBackToOriginalHeight(){}};
struct CTheScripts {static void UndoBuildingSwaps(){} static void UndoEntityInvisibilitySettings(){}};
struct CTimer {static void Shutdown(){}};
struct CStreaming {
 inline static bool ms_disableStreaming=true;
 static void FlushRequestList(){} static void DeleteAllRwObjects(){} static void RemoveAllUnusedModels(){}
};
struct CRadar {static void RemoveRadarSections(){}};
struct CParticleObject {static void RemoveAllParticleObjects(){}};
struct CPedType {static void Shutdown(){}};
struct CSpecialFX {static void Shutdown(){}};
struct CGame {
 static void ShutDownForRestart();
 static bool ShutDown() {Check(BetaMultiplayer::IsActive());shutdowns++;return true;}
 static bool Initialise(const char *dat) {
  Check(!std::strcmp(dat,"DATA\\GTA3.DAT"));
  Check(BetaMultiplayer::selectedMap==-1 && FrontEndMenuManager.m_bWantToLoad);
  Check(shutdowns==rebuilds+1);
  BetaMultiplayer::activeMap=-1;rebuilds++;return true;
 }
 static void TidyUpMemory(bool,bool){}
};

namespace BetaDarkelStory {inline void Reset(){} inline void NewGame(){}}

#include "Shim.h"
int main() {
 for(int cycle=0;cycle<3;cycle++) for(int map=0;map<5;map++) {
  BetaMultiplayer::activeMap=BetaMultiplayer::selectedMap=map;
  FrontEndMenuManager.m_bWantToLoad=true;
  int before=rebuilds;
  CGame::ShutDownForRestart();
  Check(rebuilds==before+1 && shutdowns==rebuilds && !CStreaming::ms_disableStreaming);
  // Loading another save in Liberty City must retain its static world.
  CGame::ShutDownForRestart();
  Check(rebuilds==before+1);
 }
 FrontEndMenuManager.m_bWantToLoad=false;
 BetaMultiplayer::activeMap=BetaMultiplayer::selectedMap=2;
 int before=rebuilds;
 CGame::ShutDownForRestart();
 Check(rebuilds==before && BetaMultiplayer::IsActive());
 Check(clears==31);
 puts("PASS: production restart path rebuilds all five arenas before a story load; repeated loads and ordinary restarts checked. No game launched.");
}

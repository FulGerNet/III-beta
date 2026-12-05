#include "common.h"
#include "BetaMultiplayer.h"
#include "Camera.h"
#include "Clock.h"
#include "Frontend.h"
#include "ModelIndices.h"
#include "Pad.h"
#include "PlayerPed.h"
#include "PlayerInfo.h"
#include "Restart.h"
#include "Streaming.h"
#include "Wanted.h"
#include "Weather.h"
#include "World.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif

namespace BetaMultiplayer {
int selectedMap = -1;
int activeMap = -1;
static const CVector spawns[] = {
 CVector(983.0706f, -446.9351f, 14.9673f),
 CVector(907.8178f, -682.0280f, 14.9727f),
 CVector(475.9239f, -334.5844f, 153.0719f),
 CVector(1179.4832f, -750.8001f, 40.3488f),
 CVector(-1216.9498f, 165.4958f, 66.5847f)
};
bool IsActive() { return activeMap >= 0; }
const char *BeginSession(const char *normalDat)
{
 if (IsActive()) CWanted::SetMaximumWantedLevel(6);
 activeMap = selectedMap >= 0 && selectedMap < 5 && !FrontEndMenuManager.m_bWantToLoad ? selectedMap : -1;
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
 if (!Re3FeatureEnabled(BETA_MultiplayerMaps)) activeMap = -1;
#endif
 static char dat[32];
 if (!IsActive()) return normalDat;
 snprintf(dat, sizeof(dat), "DATA\\MPBETA\\MULTI%d.DAT", activeMap + 1);
 return dat;
}
void CreatePlayer()
{
 if (!IsActive()) return;
 CStreaming::RequestSpecialModel(MI_PLAYER, "player", STREAMFLAGS_DONT_REMOVE | STREAMFLAGS_DEPENDENCY);
 CStreaming::LoadAllRequestedModels(false);
 CPlayerPed::SetupPlayerPed(0);
 CPlayerPed::DeactivatePlayerPed(0);
 CPlayerPed *ped = FindPlayerPed();
 ped->CharCreatedBy = MISSION_CHAR;
 ped->SetPosition(spawns[activeMap]);
 ped->SetInitialState();
 CPlayerPed::ReactivatePlayerPed(0);
 CPad::GetPad(0)->DisablePlayerControls = PLAYERCONTROL_ENABLED;
 CRestart::AddHospitalRestartPoint(spawns[activeMap], 0.0f);
 CRestart::AddPoliceRestartPoint(spawns[activeMap], 0.0f);
 CWanted::SetMaximumWantedLevel(0);
 CClock::SetGameClock(12, 0);
 CWeather::ForceWeatherNow(WEATHER_SUNNY);
 CStreaming::LoadScene(spawns[activeMap]);
 TheCamera.RestoreWithJumpCut();
 TheCamera.SetFadeColour(0, 0, 0);
 TheCamera.Fade(0.0f, FADE_IN);
}
}

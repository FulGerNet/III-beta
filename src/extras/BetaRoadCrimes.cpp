#include "common.h"
#include "BetaRoadCrimes.h"
#include "BetaMultiplayer.h"
#include "PlayerPed.h"
#include "Automobile.h"
#include "Wanted.h"
#include "PathFind.h"
#include "TrafficLights.h"
#include "Timer.h"
#include "World.h"
#include "Replay.h"
#include "CutsceneMgr.h"
#include "Pad.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif

namespace BetaRoadCrimes {
static CVehicle *vehicle;
static CVector previous;
static uint32 lastUpdate, speedingSince, lastImpact, impactWindow;
static uint32 lastReport[3];
static int impacts;
bool Enabled() {
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
 return Re3FeatureEnabled(BETA_RoadCrimes) && !BetaMultiplayer::IsActive();
#else
 return false;
#endif
}
void Reset() {
 vehicle = nil;
 lastUpdate = speedingSince = lastImpact = impactWindow = 0;
 impacts = 0;
 for (int i = 0; i < 3; i++) lastReport[i] = 0;
}
static bool CanReport(CPlayerPed *player) {
 return Enabled() && player && player == FindPlayerPed() && player->m_pWanted &&
  !player->m_pWanted->IsIgnored() && player->m_fHealth > 0 &&
  !CReplay::IsPlayingBack() && !CCutsceneMgr::IsCutsceneProcessing() &&
  !CPad::GetPad(0)->ArePlayerControlsDisabled() && player->bInVehicle &&
  player->m_pMyVehicle && player->m_pMyVehicle->IsCar() &&
  player->m_pMyVehicle->pDriver == player && player->m_pMyVehicle->GetStatus() == STATUS_PLAYER;
}
static void Report(CPlayerPed *player, eCrimeType crime, int slot) {
 uint32 now = CTimer::GetTimeInMilliseconds();
 if (lastReport[slot] && now - lastReport[slot] < 15000) return;
 lastReport[slot] = now;
 player->m_pWanted->RegisterCrime_Immediately(crime, player->m_pMyVehicle->GetPosition(), now, false);
}
void Update(CPlayerPed *player) {
 if (!CanReport(player)) { Reset(); return; }
 CVehicle *car = player->m_pMyVehicle;
 uint32 now = CTimer::GetTimeInMilliseconds();
 CVector position = car->GetPosition();
 if (vehicle != car || now < lastUpdate || now - lastUpdate > 1000 ||
     (position - previous).MagnitudeSqr() > 900.0f) {
  Reset(); vehicle = car; previous = position; lastUpdate = now; return;
 }
 // MoveSpeed is metres per 1/50 second: 50 * 3.6 converts to km/h.
 float speed = car->m_vecMoveSpeed.Magnitude2D() * 180.0f;
 bool onRoad = ((CAutomobile*)car)->m_nWheelsOnGround > 0 && car->GetUp().z > 0.5f && !car->bIsInWater;
 if (speed > 80.0f && onRoad) {
  if (!speedingSince) speedingSince = now;
  if (now - speedingSince >= 2000) Report(player, CRIME_SPEEDING, 1);
 } else speedingSince = 0;
 if (speed > 5.0f && onRoad) {
  for (int i = 0; i < ThePaths.m_numCarPathLinks; i++) {
   CCarPathLink &link = ThePaths.m_carPathLinks[i];
   int type = link.trafficLightType & 0x7f;
   if ((type != 1 && type != 2) || link.pathNodeIndex < 0) continue;
   if ((type == 1 ? CTrafficLights::LightForCars1() : CTrafficLights::LightForCars2()) != CAR_LIGHTS_RED) continue;
   CVector node = ThePaths.m_pathNodes[link.pathNodeIndex].GetPosition();
   if (Abs(position.z - node.z) > 4.0f) continue;
   CVector2D offset = CVector2D(position) - link.pos;
   if (offset.MagnitudeSqr() > 900.0f) continue;
   float direction = DotProduct2D(CVector2D(node) - link.pos, link.dir) >= 0 ? 1.0f : -1.0f;
   if (link.trafficLightType & 0x80) direction = -direction;
   float before = DotProduct2D(CVector2D(previous) - link.pos, link.dir) * direction;
   float after = DotProduct2D(offset, link.dir) * direction;
   if (before >= 0 || after < 0 || after - before < 0.01f) continue;
   float fraction = -before / (after - before);
   CVector crossing = previous + (position - previous) * fraction;
   float lateral = (crossing.x - link.pos.x) * link.dir.y - (crossing.y - link.pos.y) * link.dir.x;
   float width = Max(1, int(link.numLeftLanes) + int(link.numRightLanes)) * 2.5f;
   if (Abs(lateral) <= width) { Report(player, CRIME_RUN_REDLIGHT, 0); break; }
  }
 }
 previous = position; lastUpdate = now;
}
void Collision(CAutomobile *car, CEntity *other, float impulse) {
 CPlayerPed *player = FindPlayerPed();
 if (!CanReport(player) || car != vehicle || car != player->m_pMyVehicle ||
     !other || (!other->IsVehicle() && !other->IsObject()) || impulse <= 25.0f) return;
 uint32 now = CTimer::GetTimeInMilliseconds();
 // A sustained scrape is one impact, not one crime per physics frame.
 if (lastImpact && now - lastImpact < 750) return;
 lastImpact = now;
 if (!impacts || now - impactWindow > 10000) { impacts = 0; impactWindow = now; }
 if (++impacts >= 3) { Report(player, CRIME_RECKLESS_DRIVING, 2); impacts = 0; }
}
}

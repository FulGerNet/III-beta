#include "common.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif
#include "BetaNoclip.h"
#include "BirdsMenu.h"
#include "CutsceneMgr.h"
#include "Camera.h"
#include "Font.h"
#include "Hud.h"
#include "Pad.h"
#include "PlayerPed.h"
#include "Timer.h"
#include "World.h"

namespace BetaNoclip {
static CPlayerPed *owner;
static bool collision, gravity, damage;
static CVector entry;
bool IsActive() { return owner != nil; }
static void Message(const char *text) {
 wchar message[160];
 AsciiToUnicode(text, message);
 CHud::SetHelpMessage(message, true);
}
void Reset() {
 if (!owner) return;
 owner->bUsesCollision = collision;
 owner->bAffectedByGravity = gravity;
 owner->m_bCanBeDamaged = damage;
 owner->m_vecMoveSpeed = CVector(0, 0, 0);
 owner->m_vecTurnSpeed = CVector(0, 0, 0);
 owner = nil;
}
void Toggle() {
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
 if (!Re3FeatureEnabled(BETA_Noclip)) return;
#endif
 if (owner) {
  // A solid destination would trap the player. Return to the entry point instead.
  if (CWorld::TestSphereAgainstWorld(owner->GetPosition(), 0.4f, owner, true, true, false, true, false, false))
   owner->Teleport(entry);
  Reset();
  Message("Noclip OFF");
  return;
 }
 CPlayerPed *ped = FindPlayerPed();
 if (!ped || ped->bInVehicle || ped->EnteringCar() || CPad::GetPad(0)->ArePlayerControlsDisabled()) {
  Message("Noclip: exit the vehicle and regain player control first.");
  return;
 }
 owner = ped;
 entry = ped->GetPosition();
 collision = ped->bUsesCollision;
 gravity = ped->bAffectedByGravity;
 damage = ped->m_bCanBeDamaged;
 ped->bUsesCollision = false;
 ped->bAffectedByGravity = false;
 ped->m_bCanBeDamaged = false;
 Message("Noclip ON: WASD / left stick, E-Q / RB-LB up-down, Shift / RT fast. F6 / Back+A off.");
}
bool Update(CPlayerPed *ped) {
 if (ped != owner) return false;
 if (ped->m_fHealth <= 0.0f || ped->bInVehicle || CCutsceneMgr::IsCutsceneProcessing()) { Reset(); return false; }
 CPad &pad = *CPad::GetPad(0);
 if (pad.ArePlayerControlsDisabled() || BirdsMenu::IsOpen()) return true;
 CVector forward = TheCamera.GetForward();
 forward.z = 0;
 if (forward.MagnitudeSqr() < 0.001f) forward = CVector(0, 1, 0);
 forward.Normalise();
 CVector right(forward.y, -forward.x, 0);
 float x = pad.NewState.LeftStickX / 128.0f;
 float y = -pad.NewState.LeftStickY / 128.0f;
 x += float(pad.GetChar('D')) - float(pad.GetChar('A'));
 y += float(pad.GetChar('W')) - float(pad.GetChar('S'));
 float z = float(pad.GetChar('E') || pad.NewState.RightShoulder1) - float(pad.GetChar('Q') || pad.NewState.LeftShoulder1);
 CVector direction = right * x + forward * y + CVector(0, 0, z);
 if (direction.MagnitudeSqr() > 1.0f) direction.Normalise();
 float speed = pad.GetShift() || pad.NewState.RightShoulder2 ? 1.5f : 0.3f;
 CVector position = ped->GetPosition() + direction * speed * CTimer::GetTimeStep();
 position.x = Clamp(position.x, -1950.0f, 1950.0f);
 position.y = Clamp(position.y, -1950.0f, 1950.0f);
 position.z = Clamp(position.z, -80.0f, 1000.0f);
 ped->SetPosition(position);
 ped->RemoveAndAdd();
 ped->m_vecMoveSpeed = ped->m_vecTurnSpeed = CVector(0, 0, 0);
 ped->bIsStanding = false;
 return true;
}
}

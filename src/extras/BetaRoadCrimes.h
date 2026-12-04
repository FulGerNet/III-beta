#pragma once
class CPlayerPed;
class CAutomobile;
class CEntity;
namespace BetaRoadCrimes {
bool Enabled();
void Reset();
void Update(CPlayerPed *player);
void Collision(CAutomobile *car, CEntity *other, float impulse);
}

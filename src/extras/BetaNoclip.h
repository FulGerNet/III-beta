#pragma once
class CPlayerPed;
namespace BetaNoclip {
void Toggle();
void Reset();
bool Update(CPlayerPed *ped);
bool IsActive();
}

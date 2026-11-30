#pragma once
class CPed;
class CEntity;
namespace BetaBuskers {
void LoadModels();
void Process();
int SpawnNearby();
bool OwnsPed(CPed *ped);
bool IsPerforming(CPed *ped);
void OnPedDamaged(CPed *ped, CEntity *attacker);
void OnPedDeleted(CPed *ped);
void Reset();
void Shutdown();
}

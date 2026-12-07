#pragma once
class CPed;
class CEntity;
namespace BetaBuskers {
void LoadModels();
void Process();
void UpdateInstrument(RpClump *clump);
void StoreInstrumentFrames(RpClump *clump);
void InterpolateInstrument(RpClump *clump, float t);
void RestoreInstrument(RpClump *clump);
int SpawnNearby();
bool OwnsPed(CPed *ped);
bool IsPerforming(CPed *ped);
void RefreshInstrumentVisibility(CPed *ped);
void OnPedDamaged(CPed *ped, CEntity *attacker);
void OnPedDeleted(CPed *ped);
void Reset();
void Shutdown();
}

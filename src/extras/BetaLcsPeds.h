#pragma once
namespace BetaLcsPeds {
enum { FIRST = 5200, COUNT = 128 };
// jd_shot and salboot are static cutscene/corpse variants weighted only to
// the root. Keep their IDs in the catalog, but never use them as walkers.
inline bool IsAmbientModel(int id) { return id >= FIRST && id < FIRST + COUNT && id != 5307 && id != 5323; }
void LoadModels();
void Reset();
void Process();
int ChooseCivilian();
}

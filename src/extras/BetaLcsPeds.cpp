#include "common.h"
#include "BetaLcsPeds.h"
#include "BetaMultiplayer.h"
#include "CdStream.h"
#include "FileLoader.h"
#include "FileMgr.h"
#include "General.h"
#include "ModelInfo.h"
#include "Streaming.h"
#include "Timer.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif

namespace BetaLcsPeds {
namespace {
bool registered;
int resident[8] = { -1,-1,-1,-1,-1,-1,-1,-1 };
uint32 nextRotation;
int slot, cursor;
bool Enabled() {
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
 return registered && Re3LcsPedsEnabled() && !BetaMultiplayer::IsActive();
#else
 return false;
#endif
}
void Release(int id) {
 if (id < 0) return;
 CStreaming::SetModelIsDeletable(id);
 CStreaming::SetModelTxdIsDeletable(id);
}
}
void Reset() {
 for (int &id : resident) { Release(id); id = -1; }
 slot = cursor = 0;
 nextRotation = 0;
}
void LoadModels() {
 registered = false;
 for (int &id : resident) id = -1;
 slot = cursor = 0; nextRotation = 0;
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
 // The addon is independent from Beta On/Off. Its paths are explicitly routed.
 int file = CFileMgr::OpenFile("MODELS\\LCSPEDS\\LCS.DIR", "rb");
 if (file <= 0) return;
 CFileMgr::CloseFile(file);
 if (CdStreamGetNumImages() >= MAX_CDIMAGES - 1) return;
 // Never overwrite another IDE's model IDs.
 for (int i = 0; i < COUNT; i++)
  if (CModelInfo::GetModelInfo(FIRST + i)) return;
 CFileLoader::LoadObjectTypes("DATA\\LCSPEDS.IDE");
 for (int i = 0; i < COUNT; i++) {
  CBaseModelInfo *mi = CModelInfo::GetModelInfo(FIRST + i);
  if (!mi || mi->GetModelType() != MITYPE_PED) return;
 }
 registered = CdStreamAddImage("MODELS\\LCSPEDS\\LCS.IMG") != 0;
#endif
}
void Process() {
 if (!Enabled()) { Reset(); return; }
 uint32 now = CTimer::GetTimeInMilliseconds();
 if (now < nextRotation) return;
 Release(resident[slot]);
 while (!IsAmbientModel(FIRST + cursor)) cursor = (cursor + 1) % COUNT;
 resident[slot] = FIRST + cursor;
 CStreaming::RequestModel(resident[slot], STREAMFLAGS_DONT_REMOVE);
 slot = (slot + 1) % ARRAY_SIZE(resident);
 cursor = (cursor + 1) % COUNT;
 // Fill the initial window quickly; rotate gradually without blocking a frame.
 nextRotation = now + (resident[slot] < 0 ? 250 : 4000);
}
int ChooseCivilian() {
 if (!Enabled() || CGeneral::GetRandomNumberInRange(0, 100) >= 30) return -1;
 int start = CGeneral::GetRandomNumberInRange(0, ARRAY_SIZE(resident));
 for (int i = 0; i < ARRAY_SIZE(resident); i++) {
  int id = resident[(start + i) % ARRAY_SIZE(resident)];
  if (id >= 0 && CStreaming::HasModelLoaded(id)) return id;
 }
 return -1;
}
}

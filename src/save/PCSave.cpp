#define WITHWINDOWS
#include "common.h"
#include "BetaDarkelStory.h"
#include "BetaMultiplayer.h"
#include "crossplatform.h"

#include "FileMgr.h"
#include "Font.h"
#ifdef MORE_LANGUAGES
#include "Game.h"
#endif
#include "GenericGameStorage.h"
#include "Messages.h"
#include "PCSave.h"
#include "Text.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#include "Frontend.h"
#include "frontendoption.h"
#include "Timer.h"

namespace {
const char *saveFolders[] = { "userfiles", "userfiles-gta3d", "userfiles-darkel", "userfiles-gta3d-darkel" };
bool classicSaveSlots[SLOT_COUNT];
struct ProfileFooter { char magic[8]; uint32 version, flags; };
struct SaveChoice { char folder[64]; int slot; unsigned int flags; wchar name[25]; };
SaveChoice saveChoices[32];
int saveChoiceCount, saveChoiceIndex, pendingSaveChoice = -1;

unsigned int ReadProfile(const char *filename, unsigned int fallback) {
 FILE *file = fopen(filename, "rb");
 if (!file) return fallback & 2;
 ProfileFooter footer = {};
 if (fseek(file, -(long)sizeof(footer), SEEK_END) == 0 && fread(&footer, sizeof(footer), 1, file) == 1 &&
     memcmp(footer.magic, "R3PROFIL", 8) == 0 && footer.version == 1 && footer.flags < 4)
  fallback = footer.flags;
 fclose(file);
 return fallback & 2;
}
unsigned int FolderProfile(const char *filename) {
 // Match the longest names first: all four profiles have overlapping prefixes.
 for (int i = 3; i >= 0; --i)
  if (strstr(filename, saveFolders[i])) return i & 2;
 return 0;
}
void ScanSaveChoices() {
 saveChoiceCount = 0;
 for (int profile = 0; profile < 4; ++profile) for (int slot = 0; slot < SLOT_COUNT; ++slot) {
  char path[260]; snprintf(path, sizeof(path), "%s\\GTA3sf%d.b", saveFolders[profile], slot+1);
  FILE *file = fopen(path, "rb"); if (!file) continue;
  int size; wchar name[24];
  bool valid = fread(&size, sizeof(size), 1, file) == 1 && size > 0 && size < 1024*1024 && fread(name, sizeof(name), 1, file) == 1;
  fclose(file); if (!valid) continue;
  SaveChoice &choice = saveChoices[saveChoiceCount++];
  strcpy(choice.folder, saveFolders[profile]); choice.slot = slot;
  choice.flags = ReadProfile(path, profile);
  memcpy(choice.name, name, sizeof(name)); choice.name[24] = 0;
 }
 if (saveChoiceIndex >= saveChoiceCount) saveChoiceIndex = 0;
}
void WriteProfile(const char *filename) {
 ProfileFooter footer = { {'R','3','P','R','O','F','I','L'}, 1,
  (Re3FeatureEnabled(BETA_Darkel) ? 2u : 0u) };
 FILE *file = fopen(filename, "ab");
 if (file) { fwrite(&footer, sizeof(footer), 1, file); fclose(file); }
}
}

wchar *C_PcSave::DrawAllSaveFiles(bool *disabled, bool) {
 static wchar label[260];
 *disabled = saveChoiceCount == 0;
 if (*disabled) return TheText.Get("RB_NA");
 SaveChoice &choice = saveChoices[saveChoiceIndex];
 char prefix[24]; snprintf(prefix,sizeof(prefix),"%d/%d - %d: ",saveChoiceIndex+1,saveChoiceCount,choice.slot+1);
 AsciiToUnicode(prefix,label);
 int n=0;while(label[n])n++;
 for(int i=0;i<24 && choice.name[i];i++)label[n++]=choice.name[i];label[n]=0;

 return label;
}
void C_PcSave::SelectAllSaveFiles(int8 action) {
 if (!saveChoiceCount) return;
 if (action == FEOPTION_ACTION_LEFT) saveChoiceIndex = (saveChoiceIndex+saveChoiceCount-1)%saveChoiceCount;
 if (action == FEOPTION_ACTION_RIGHT) saveChoiceIndex = (saveChoiceIndex+1)%saveChoiceCount;
 if (action != FEOPTION_ACTION_SELECT) return;
 pendingSaveChoice=saveChoiceIndex;
 FrontEndMenuManager.m_nCurrSaveSlot=saveChoices[saveChoiceIndex].slot;
 FrontEndMenuManager.m_nPrevScreen=FrontEndMenuManager.m_nCurrScreen;
 FrontEndMenuManager.m_nCurrScreen=MENUPAGE_LOAD_SLOT_CONFIRM;
 FrontEndMenuManager.m_nCurrOption=1;
 FrontEndMenuManager.m_nMenuFadeAlpha=0;
 FrontEndMenuManager.m_nScreenChangeDelayTimer=CTimer::GetTimeInMillisecondsPauseMode();
}
bool C_PcSave::IsClassicSave(int slot) { return slot >= 0 && slot < SLOT_COUNT && classicSaveSlots[slot]; }
bool C_PcSave::IsClassicSelectedSave() { return saveChoiceCount && !(saveChoices[saveChoiceIndex].flags & 2); }
void C_PcSave::ResetLoadSelection() { pendingSaveChoice=-1; }
void C_PcSave::PrepareLoadSlot() {
 SetSaveDirectory(pendingSaveChoice >= 0 ? saveChoices[pendingSaveChoice].folder : Re3SaveDirectoryName());
}
bool C_PcSave::ApplyLoadedProfile() {
 unsigned int flags = ReadProfile(LoadFileName, FolderProfile(LoadFileName));
 if (!Re3ApplySaveProfile(flags)) return false;
 BetaDarkelStory::PrepareLoad(LoadFileName);
 BetaMultiplayer::selectedMap=-1;
 BetaMultiplayer::activeMap=-1;
 SetSaveDirectory(Re3SaveDirectoryName());
 pendingSaveChoice=-1;
 return true;
}
#endif

const char* _psGetUserFilesFolder();

C_PcSave PcSaveHelper;

void
C_PcSave::SetSaveDirectory(const char *path)
{
	sprintf(DefaultPCSaveFileName, "%s\\%s", path, "GTA3sf");
}

bool
C_PcSave::DeleteSlot(int32 slot)
{
#ifdef FIX_BUGS
	char FileName[MAX_PATH];
#else
	char FileName[200];
#endif

	PcSaveHelper.nErrorCode = SAVESTATUS_SUCCESSFUL;
	sprintf(FileName, "%s%i.b", DefaultPCSaveFileName, slot + 1);
	DeleteFile(FileName);
	SlotSaveDate[slot][0] = '\0';
	return true;
}

bool
C_PcSave::SaveSlot(int32 slot)
{
	// Never open/truncate a story save from the map exploration session.
	if (BetaMultiplayer::IsActive() || BetaDarkelStory::IsActive()) {
		nErrorCode = SAVESTATUS_ERR_SAVE_CREATE;
		return false;
	}
	MakeValidSaveName(slot);
	PcSaveHelper.nErrorCode = SAVESTATUS_SUCCESSFUL;
	_psGetUserFilesFolder();
	int file = CFileMgr::OpenFile(ValidSaveName, "wb");
	if (file != 0) {
#ifdef MISSION_REPLAY
		if (!IsQuickSave)
#endif
			DoGameSpecificStuffBeforeSave();
		if (GenericSave(file)) {
			if (!!CFileMgr::CloseFile(file))
				nErrorCode = SAVESTATUS_ERR_SAVE_CLOSE;
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
			else { BetaDarkelStory::WriteProgress(ValidSaveName); WriteProfile(ValidSaveName); }
#endif
			return true;
		}

		return false;
	}
	PcSaveHelper.nErrorCode = SAVESTATUS_ERR_SAVE_CREATE;
	return false;
}

bool
C_PcSave::PcClassSaveRoutine(int32 file, uint8 *data, uint32 size)
{
	CFileMgr::Write(file, (const char*)&size, sizeof(size));
	if (CFileMgr::GetErrorReadWrite(file)) {
		nErrorCode = SAVESTATUS_ERR_SAVE_WRITE;
		strncpy(SaveFileNameJustSaved, ValidSaveName, sizeof(ValidSaveName) - 1);
		return false;
	}

	CFileMgr::Write(file, (const char*)data, align4bytes(size));
	CheckSum += (uint8) size;
	CheckSum += (uint8) (size >> 8);
	CheckSum += (uint8) (size >> 16);
	CheckSum += (uint8) (size >> 24);
	for (int i = 0; i < align4bytes(size); i++) {
		CheckSum += *data++;
	}
	if (CFileMgr::GetErrorReadWrite(file)) {
		nErrorCode = SAVESTATUS_ERR_SAVE_WRITE;
		strncpy(SaveFileNameJustSaved, ValidSaveName, sizeof(ValidSaveName) - 1);
		return false;
	}

	return true;
}

void
C_PcSave::PopulateSlotInfo()
{
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	SetSaveDirectory(Re3SaveDirectoryName());
	ScanSaveChoices();
#endif
	for (int i = 0; i < SLOT_COUNT; i++) {
		Slots[i + 1] = SLOT_EMPTY;
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
        classicSaveSlots[i] = false;
#endif
		SlotFileName[i][0] = '\0';
		SlotSaveDate[i][0] = '\0';
	}
	for (int i = 0; i < SLOT_COUNT; i++) {
#ifdef FIX_BUGS
		char savename[MAX_PATH];
#else
		char savename[52];
#endif
		struct {
			int size;
			wchar FileName[24];
			SYSTEMTIME SaveDateTime;
		} header;
		sprintf(savename, "%s%i%s", DefaultPCSaveFileName, i + 1, ".b");
		int file = CFileMgr::OpenFile(savename, "rb");
		if (file != 0) {
			CFileMgr::Read(file, (char*)&header, sizeof(header));
			if (strncmp((char*)&header, TopLineEmptyFile, sizeof(TopLineEmptyFile)-1) != 0) {
				Slots[i + 1] = SLOT_OK;
				memcpy(SlotFileName[i], &header.FileName, sizeof(header.FileName));
				
				SlotFileName[i][24] = '\0';
			}
			CFileMgr::CloseFile(file);
		}
		if (Slots[i + 1] == SLOT_OK) {
			if (CheckDataNotCorrupt(i, savename)) {
#ifdef FIX_INCOMPATIBLE_SAVES
				if (!FixSave(i, GetSaveType(savename))) {
					CMessages::InsertNumberInString(TheText.Get("FEC_SLC"), i + 1, -1, -1, -1, -1, -1, SlotFileName[i]);
					Slots[i + 1] = SLOT_CORRUPTED;
					continue;
				}
#endif
				SYSTEMTIME st;
				memcpy(&st, &header.SaveDateTime, sizeof(SYSTEMTIME));
				const char *month;
				switch (st.wMonth)
				{
				case 1: month = "JAN"; break;
				case 2: month = "FEB"; break;
				case 3: month = "MAR"; break;
				case 4: month = "APR"; break;
				case 5: month = "MAY"; break;
				case 6: month = "JUN"; break;
				case 7: month = "JUL"; break;
				case 8: month = "AUG"; break;
				case 9: month = "SEP"; break;
				case 10: month = "OCT"; break;
				case 11: month = "NOV"; break;
				case 12: month = "DEC"; break;
				default: assert(0);
				}
				char date[70];
#ifdef MORE_LANGUAGES
				if (CGame::japaneseGame)
					sprintf(date, "%02d %02d %04d %02d:%02d:%02d", st.wDay, st.wMonth, st.wYear, st.wHour, st.wMinute, st.wSecond);
				else
#endif // MORE_LANGUAGES
					sprintf(date, "%02d %s %04d %02d:%02d:%02d", st.wDay, UnicodeToAsciiForSaveLoad(TheText.Get(month)), st.wYear, st.wHour, st.wMinute, st.wSecond);
				AsciiToUnicode(date, SlotSaveDate[i]);
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
				classicSaveSlots[i] = (ReadProfile(savename, FolderProfile(savename)) & 2) == 0;
#endif

			} else {
				CMessages::InsertNumberInString(TheText.Get("FEC_SLC"), i + 1, -1, -1, -1, -1, -1, SlotFileName[i]);
				Slots[i + 1] = SLOT_CORRUPTED;
			}
		}
	}
}

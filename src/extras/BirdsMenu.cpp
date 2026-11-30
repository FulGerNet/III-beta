#include "common.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif

#include "Automobile.h"
#include "BirdsMenu.h"
#include "skeleton.h"
#include "BetaBuskers.h"
#include "Clock.h"
#include "CutsceneMgr.h"
#include "Directory.h"
#include "Font.h"
#include "Frontend.h"
#include "IniFile.h"
#include "ModelInfo.h"
#include "ModelIndices.h"
#include "VehicleModelInfo.h"
#include "Pad.h"
#include "PlayerPed.h"
#include "Pools.h"
#include "Sprite2d.h"
#include "Script.h"
#include "Streaming.h"
#include "Timer.h"
#include "Wanted.h"
#include "WeaponInfo.h"
#include "Weather.h"
#include "World.h"
#include "startoptions.h"

void WeaponCheat();
void BlowUpCarsCheat();
void ChangePlayerCheat();
void MayhemCheat();
void EverybodyAttacksPlayerCheat();
void WeaponsForAllCheat();
void FastWeatherCheat();
void OnlyRenderWheelsCheat();
void ChittyChittyBangBangCheat();
void StrongGripCheat();
extern bool gbFastTime;

namespace
{
	enum Page {
		CLOSED, MAIN, PLAYER, VEHICLE, WEAPONS, TIME_WEATHER, GAME_OPTIONS, PEDS,
		CHARACTERS1, CHEATS, TELEPORTS, WANTED, MONEY, CHARACTERS2, CHARACTERS3,
		CHARACTERS4, SPAWNER, RESTART_OPTIONS, MISSION_SELECT
	};

	struct Menu {
		const char *title;
		const char *items[10];
		Page parent;
	};

	const Menu pages[] = {
		{},
		{ "Birds' Cheat Menu", { "Player", "Vehicle", "Weapons", "Time and Weather", "Game Options",
			"Pedestrians", "Characters", "Cheats", "Teleports" }, CLOSED },
		{ "Player", { "Invincibility", "Restore health and armour", "Never tired", "Wanted level",
			"Money", "Random skin", "Suicide" }, MAIN },
		{ "Vehicle", { "Paint", "Repair", "Invincibility", "Unflip", "Lock or unlock",
			"Arm with timed bomb", "Spawner", "Warp in or out" }, MAIN },
		{ "Weapons", { "All weapons", "Add ammunition", "Remove all", "Infinite ammo", "Fast reload" }, MAIN },
		{ "Time and Weather", { "Change hour", "Change weather", "Freeze clock", "Fast clock" }, MAIN },
		{ "Game Options", { "Game speed", "Traffic density", "Pedestrian density",
#ifdef MISSION_SWITCHER
			"Mission select",
#else
			nil,
#endif
			"Restart options" }, MAIN },
		{ "Pedestrians", { "Everyone ignores player", "Everyone attacks player", "Weapons for all",
			"Remove nearby weapons", "Nearby peds invincible", "Nearby peds vulnerable", "Riot mode", "Spawn buskers" }, MAIN },
		{ "Characters", { "Asuka", "Bomber", "Catalina", "Chunky", "Colombian 1", "Colombian 2",
			"Colombian 3", "Colombian Robbery", "Curly", "Next page" }, MAIN },
		{ "Cheats", { "Super sprint", "Flying vehicles", "Perfect handling", "Wheels only",
			"Explode all vehicles", "Save game" }, MAIN },
		{ "Teleports", { "Portland", "Staunton Island", "Shoreside Vale", "Airport", "Crusher", "Beach",
			"Donald's roof", "Joey's garage", "Pier", "Face of Liberty" }, MAIN },
		{ "Wanted level", { "Change maximum", "Change current", "Lock current" }, PLAYER },
		{ "Money", { "Add $1", "Add $100", "Add $10,000", "Add $1,000,000", "Remove $1",
			"Remove $100", "Remove $10,000", "Remove $1,000,000", "Maximum", "Minimum" }, PLAYER },
		{ "Characters 2", { "Phil", "Eight Ball (prison)", "Eight Ball", "Salvatore", "Goon", "Joey",
			"Joey (suit)", "Keeper", "Kenji", "Next page" }, CHARACTERS1 },
		{ "Characters 3", { "Lips", "Donald (suit)", "Donald", "Luigi", "Maria", "Micky", "Miguel", "Misty",
			"OJG", "Next page" }, CHARACTERS2 },
		{ "Characters 4", { "OJG 2", "OJG (prison)", "Claude", "Claude (prison)", "Claude (cutscene)", "Ray",
			"Robber", "Sam", "Guard", "Tanner" }, CHARACTERS3 },
		{ "Vehicle spawner", { "Previous vehicle", "Next vehicle", "Spawn selected vehicle" }, VEHICLE },
		{ "Restart options", { "No hospital fee", "No arrest fee" }, GAME_OPTIONS },
		{ "Mission select", { "Previous mission", "Next mission", "Start selected mission" }, GAME_OPTIONS },
	};
	static_assert(ARRAY_SIZE(pages) == MISSION_SELECT + 1, "Birds menu pages and IDs differ");

	const char *const characters[][10] = {
		{ "asuka", "bomber", "cat", "chunky", "col1", "col2", "col3", "colrob", "curly" },
		{ "dealer", "eight", "eight2", "frankie", "goon", "joey", "joey2", "keeper", "kenji" },
		{ "lips", "love", "love2", "luigi", "maria", "micky", "miguel", "misty", "ojg" },
		{ "ojg2", "ojg_p", "player", "playerp", "playerx", "ray", "robber", "sam", "s_guard", "tanner" },
	};

	const CVector destinations[] = {
		{ 888.5625f, -308.375f, 7.6157f }, { 103.0f, -478.5f, 14.9322f },
		{ -666.75f, -1.75f, 17.8614f }, { -742.8692f, -444.3759f, 7.8759f },
		{ 1138.2971f, 38.2577f, -1.5352f }, { 1460.5654f, -342.0643f, 11.9069f },
		{ 98.0308f, -1570.0043f, 243.592f }, { 1188.6901f, -866.4303f, 14.1845f },
		{ 528.8584f, -642.6459f, 15.1363f },
		// West of the sculpture/plaque at Newport, clear of its collision.
		{ 280.8f, -656.2f, 26.13f },
	};

	Page page = CLOSED;
	int selected;
	int keyQueue[16], keyRead, keyWrite, keyCount;
	char status[96];
	int lockedWanted = -1;
	bool frozenClock;
	bool infiniteAmmo;
	int spawnModel;
	int missionIndex;

	void SetStatus(const char *message)
	{
		snprintf(status, sizeof(status), "%s", message);
	}

	void SelectPage(Page next)
	{
		page = next;
		if (next == CLOSED) keyRead = keyWrite = keyCount = 0;
		selected = 0;
		status[0] = '\0';
	}

	void SetProofs(CEntity &entity, bool enabled)
	{
		entity.bBulletProof = entity.bFireProof = entity.bExplosionProof =
			entity.bCollisionProof = entity.bMeleeProof = enabled;
		SetStatus(enabled ? "Enabled" : "Disabled");
	}

	void PrepareAmmo(CWeapon &weapon)
	{
		const eWeaponType type = weapon.m_eWeaponType;
		if (type <= WEAPONTYPE_BASEBALLBAT || type > WEAPONTYPE_DETONATOR)
			return;
		const uint32 clipSize = CWeaponInfo::GetWeaponInfo(type)->m_nAmountofAmmunition;
		weapon.m_nAmmoTotal = Max(weapon.m_nAmmoTotal, 999u);
		weapon.m_nAmmoInClip = Max(weapon.m_nAmmoInClip, clipSize);
	}

	void ChangeCharacter(CPlayerPed &ped, const char *model)
	{
		if (!ped.IsPedInControl() || ped.bInVehicle || CTheScripts::IsPlayerOnAMission()) {
			SetStatus("Available on foot, outside missions");
			return;
		}
		uint32 offset, size;
		if (!CStreaming::ms_pExtraObjectsDir->FindItem(model, offset, size)) {
			SetStatus("Character model unavailable");
			return;
		}
		const AssocGroupId animation = ped.m_animGroup;
		ped.DeleteRwObject();
		CStreaming::RequestSpecialModel(MI_PLAYER, model, STREAMFLAGS_DONT_REMOVE);
		CStreaming::LoadAllRequestedModels(false);
		ped.m_modelIndex = -1;
		ped.SetModelIndex(MI_PLAYER);
		ped.m_animGroup = animation;
	}

	void SelectSpawnModel(int step)
	{
		for (int i = 0; i < 70; ++i) {
			spawnModel = 90 + (spawnModel - 90 + step + 70) % 70;
			CBaseModelInfo *model = CModelInfo::GetModelInfo(spawnModel);
			if (!model || model->GetModelType() != MITYPE_VEHICLE)
				continue;
			const CVehicleModelInfo *vehicle = static_cast<const CVehicleModelInfo *>(model);
			if (vehicle->m_vehicleType == VEHICLE_TYPE_CAR || vehicle->m_vehicleType == VEHICLE_TYPE_BOAT) {
				snprintf(status, sizeof(status), "%s (%d)", model->GetModelName(), spawnModel);
				return;
			}
		}
	}

	void WarpVehicle(CPlayerPed &ped, CVehicle *vehicle)
	{
		if (vehicle) {
			ped.SetExitCar(vehicle, 0);
			return;
		}
		CVehicle *nearest = nil;
		float distance = 20.0f * 20.0f;
		for (int i = 0; i < CPools::GetVehiclePool()->GetSize(); ++i) {
			CVehicle *candidate = CPools::GetVehiclePool()->GetSlot(i);
			if (!candidate || candidate->pDriver || candidate->GetStatus() == STATUS_WRECKED
			    || (!candidate->IsCar() && !candidate->IsBoat()))
				continue;
			const float squared = (candidate->GetPosition() - ped.GetPosition()).MagnitudeSqr();
			if (squared < distance) {
				nearest = candidate;
				distance = squared;
			}
		}
		if (nearest)
			ped.WarpPedIntoCar(nearest);
		else
			SetStatus("No empty vehicle nearby");
	}

	void ActivateVehicle(int item, int step, CPlayerPed &ped)
	{
		if (item == 6) {
			SelectPage(SPAWNER);
			SelectSpawnModel(0);
			return;
		}
		CVehicle *vehicle = FindPlayerVehicle();
		if (item == 7) {
			WarpVehicle(ped, vehicle);
			return;
		}
		if (!vehicle || !vehicle->IsCar()) {
			SetStatus("Get into a car first");
			return;
		}
		CAutomobile &car = *static_cast<CAutomobile *>(vehicle);
		switch (item) {
		case 0:
			car.m_currentColour1 = (car.m_currentColour1 + step + 90) % 90;
			car.m_currentColour2 = car.m_currentColour1;
			snprintf(status, sizeof(status), "Colour %u", car.m_currentColour1);
			break;
		case 1:
			car.m_fHealth = 1000.0f;
			car.Fix();
			car.Damage.SetEngineStatus(0);
			break;
		case 2:
			car.bCanBeDamaged = !car.bCanBeDamaged;
			SetStatus(car.bCanBeDamaged ? "Disabled" : "Enabled");
			break;
		case 3:
			car.SetOrientation(0.0f, 0.0f, car.GetForward().Heading());
			car.SetPosition(car.GetPosition() + CVector(0.0f, 0.0f, 0.5f));
			car.m_vecTurnSpeed = CVector(0.0f, 0.0f, 0.0f);
			break;
		case 4:
			car.m_nDoorLock = car.m_nDoorLock == CARLOCK_LOCKED ? CARLOCK_UNLOCKED : CARLOCK_LOCKED;
			SetStatus(car.m_nDoorLock == CARLOCK_LOCKED ? "Locked" : "Unlocked");
			break;
		case 5:
			if (car.m_bombType == CARBOMB_NONE)
				car.m_bombType = CARBOMB_TIMED;
			else
				SetStatus("A bomb is already installed");
			break;
		}
	}

	void Activate(int item, int step, CPlayerPed &ped)
	{
		CPlayerInfo &info = CWorld::Players[CWorld::PlayerInFocus];
		CWanted &wanted = *ped.m_pWanted;
		SetStatus("Applied");
		switch (page) {
		case MAIN:
			SelectPage(static_cast<Page>(PLAYER + item));
			break;
		case PLAYER:
			switch (item) {
			case 0: SetProofs(ped, !ped.bBulletProof); break;
			case 1: ped.m_fHealth = ped.m_fArmour = 100.0f; break;
			case 2: info.m_bInfiniteSprint = !info.m_bInfiniteSprint; SetStatus(info.m_bInfiniteSprint ? "Enabled" : "Disabled"); break;
			case 3: SelectPage(WANTED); break;
			case 4: SelectPage(MONEY); break;
			case 5: if (!CTheScripts::IsPlayerOnAMission()) ChangePlayerCheat(); else SetStatus("Finish the current mission first"); break;
			case 6: ped.m_fHealth = 0.0f; SelectPage(CLOSED); break;
			}
			break;
		case WANTED:
			if (item == 0) {
				CWanted::SetMaximumWantedLevel((CWanted::MaximumWantedLevel + step + 7) % 7);
				snprintf(status, sizeof(status), "Maximum %d stars", CWanted::MaximumWantedLevel);
			} else if (item == 1) {
				const int levels = CWanted::MaximumWantedLevel + 1;
				ped.SetWantedLevel((wanted.GetWantedLevel() + step + levels) % levels);
				if (lockedWanted >= 0)
					lockedWanted = wanted.GetWantedLevel();
				snprintf(status, sizeof(status), "%d stars", wanted.GetWantedLevel());
			} else {
				lockedWanted = lockedWanted < 0 ? wanted.GetWantedLevel() : -1;
				SetStatus(lockedWanted < 0 ? "Unlocked" : "Locked");
			}
			break;
		case MONEY: {
			const int amounts[] = { 1, 100, 10000, 1000000, -1, -100, -10000, -1000000 };
			const int maxMoney = 999999999;
			info.m_nMoney = item == 8 ? maxMoney : item == 9 ? 0
			    : static_cast<int32>(Clamp(static_cast<int64>(info.m_nMoney) + amounts[item],
			        static_cast<int64>(0), static_cast<int64>(maxMoney)));
			snprintf(status, sizeof(status), "$%d", info.m_nMoney);
			break;
		}
		case VEHICLE:
			ActivateVehicle(item, step, ped);
			break;
		case SPAWNER:
			if (item < 2)
				SelectSpawnModel(item == 0 ? -1 : 1);
			else
				SetStatus(SpawnCarInFrontOfPlayer(spawnModel) ? "Vehicle spawned" : "Could not spawn the vehicle");
			break;
		case WEAPONS:
			switch (item) {
			case 0: WeaponCheat(); break;
			case 1: PrepareAmmo(*ped.GetWeapon()); break;
			case 2: ped.ClearWeapons(); break;
			case 3: infiniteAmmo = !infiniteAmmo; SetStatus(infiniteAmmo ? "Enabled" : "Disabled"); break;
			case 4: info.m_bFastReload = !info.m_bFastReload; SetStatus(info.m_bFastReload ? "Enabled" : "Disabled"); break;
			}
			break;
		case TIME_WEATHER:
			if (item == 0) {
				CClock::SetGameClock((CClock::GetHours() + step + 24) % 24, CClock::GetMinutes());
				snprintf(status, sizeof(status), "%02u:%02u", CClock::GetHours(), CClock::GetMinutes());
			} else if (item == 1) {
				const char *weatherNames[] = { "Sunny", "Cloudy", "Rainy", "Foggy" };
				CWeather::ForceWeatherNow((CWeather::NewWeatherType + step + CWeather::WEATHER_TOTAL) % CWeather::WEATHER_TOTAL);
				SetStatus(weatherNames[CWeather::NewWeatherType]);
			} else if (item == 2) {
				frozenClock = !frozenClock;
				if (frozenClock) gbFastTime = false;
				SetStatus(frozenClock ? "Enabled" : "Disabled");
			} else {
				frozenClock = false;
				FastWeatherCheat();
			}
			break;
		case GAME_OPTIONS:
			if (item == 0) {
				CTimer::SetTimeScale(Clamp(CTimer::GetTimeScale() * (step > 0 ? 2.0f : 0.5f), 0.25f, 4.0f));
				snprintf(status, sizeof(status), "Speed %.2fx", CTimer::GetTimeScale());
			} else if (item < 3) {
				float &density = item == 1 ? CIniFile::CarNumberMultiplier : CIniFile::PedNumberMultiplier;
				density = Clamp(density + step * 0.25f, 0.0f, 2.0f);
				snprintf(status, sizeof(status), "Density %.2fx", density);
			} else if (item == 3) {
				SelectPage(MISSION_SELECT);
				snprintf(status, sizeof(status), "Mission %d", missionIndex);
			} else {
				SelectPage(RESTART_OPTIONS);
			}
			break;
		case MISSION_SELECT:
#ifdef MISSION_SWITCHER
			if (CTheScripts::NumberOfMissionScripts == 0) {
				SetStatus("No missions available");
			} else if (item < 2) {
				const int count = CTheScripts::NumberOfMissionScripts;
				missionIndex = (missionIndex + (item == 0 ? -1 : 1) + count) % count;
				snprintf(status, sizeof(status), "Mission %d", missionIndex);
			} else if (!CTheScripts::IsPlayerOnAMission()) {
				SelectPage(CLOSED);
				CTheScripts::SwitchToMission(missionIndex);
			} else {
				SetStatus("Finish the current mission first");
			}
#endif
			break;
		case RESTART_OPTIONS:
			if (item == 0) {
				info.m_bGetOutOfHospitalFree = !info.m_bGetOutOfHospitalFree;
				SetStatus(info.m_bGetOutOfHospitalFree ? "Enabled" : "Disabled");
			} else {
				info.m_bGetOutOfJailFree = !info.m_bGetOutOfJailFree;
				SetStatus(info.m_bGetOutOfJailFree ? "Enabled" : "Disabled");
			}
			break;
		case PEDS:
			if (item == 0) {
				wanted.m_bIgnoredByEveryone = !wanted.m_bIgnoredByEveryone;
				SetStatus(wanted.m_bIgnoredByEveryone ? "Enabled" : "Disabled");
			} else if (item == 1) {
				EverybodyAttacksPlayerCheat();
			} else if (item == 2) {
				WeaponsForAllCheat();
			} else if (item == 7) {
				int count = BetaBuskers::SpawnNearby();
				snprintf(status, sizeof(status), count ? "%d buskers on nearest sidewalk" : "No free sidewalk or busker assets unavailable", count);
			} else if (item == 6) {
				MayhemCheat();
			} else {
				for (int i = 0; i < CPools::GetPedPool()->GetSize(); ++i) {
					CPed *other = CPools::GetPedPool()->GetSlot(i);
					if (!other || other->IsPlayer() || other->CharCreatedBy != RANDOM_CHAR
					    || (other->GetPosition() - ped.GetPosition()).MagnitudeSqr() > 65.0f * 65.0f)
						continue;
					if (item == 3)
						other->ClearWeapons();
					else
						SetProofs(*other, item == 4);
				}
			}
			break;
		case CHARACTERS1:
		case CHARACTERS2:
		case CHARACTERS3:
		case CHARACTERS4: {
			const int group = page == CHARACTERS1 ? 0 : page - CHARACTERS2 + 1;
			if (group < 3 && item == 9) {
				SelectPage(static_cast<Page>(CHARACTERS2 + group));
				break;
			}
			ChangeCharacter(ped, characters[group][item]);
			break;
		}
		case CHEATS:
			switch (item) {
			case 0: info.m_bInfiniteSprint = !info.m_bInfiniteSprint; SetStatus(info.m_bInfiniteSprint ? "Enabled" : "Disabled"); break;
			case 1: ChittyChittyBangBangCheat(); break;
			case 2: StrongGripCheat(); break;
			case 3: OnlyRenderWheelsCheat(); break;
			case 4: BlowUpCarsCheat(); break;
			case 5:
				if (CTheScripts::IsPlayerOnAMission() || ped.bInVehicle)
					SetStatus("Available on foot, outside missions");
				else {
					SelectPage(CLOSED);
					FrontEndMenuManager.m_bSaveMenuActive = true;
				}
				break;
			}
			break;
		case TELEPORTS:
			SelectPage(CLOSED);
			TeleportPlayer(destinations[item], item != 9); // Sculpture: resolve the ground after loading Newport.
			break;
		default:
			break;
		}
	}

	void Print(float x, float y, const char *text)
	{
		wchar message[128];
		AsciiToUnicode(text, message);
		CFont::PrintString(SCREEN_SCALE_FROM_LEFT(x), SCREEN_SCALE_Y(y), message);
	}
}

// Preserve short keyboard presses between logical frames. Polling only the pad
// loses a down/up pair received before the next 30 Hz game update.
void BirdsMenu::RecordKey(int code)
{
	bool held;
	switch (code) {
	case rsF5: held = CPad::TempKeyState.F[4] != 0; break;
	case rsPADUP: held = CPad::TempKeyState.NUM8 != 0; break;
	case rsPADDOWN: held = CPad::TempKeyState.NUM2 != 0; break;
	case rsPAD5: held = CPad::TempKeyState.NUM5 != 0; break;
	case rsPADLEFT: held = CPad::TempKeyState.NUM4 != 0; break;
	case rsPADRIGHT: held = CPad::TempKeyState.NUM6 != 0; break;
	case rsBACKSP: held = CPad::TempKeyState.BACKSP != 0; break;
	default: return;
	}
	if (held || (page == CLOSED && code != rsF5) || keyCount == ARRAY_SIZE(keyQueue)) return;
	keyQueue[keyWrite] = code;
	keyWrite = (keyWrite + 1) % ARRAY_SIZE(keyQueue);
	keyCount++;
}

void
BirdsMenu::Process()
{
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	if (!Re3BetaEnabled()) return;
#endif
	CPlayerPed *ped = FindPlayerPed();
	if (!ped || FrontEndMenuManager.m_bMenuActive || CCutsceneMgr::IsCutsceneProcessing()
	    || CTimer::GetIsPaused() || ped->m_fHealth <= 0.0f) {
		SelectPage(CLOSED);
		return;
	}
	if (lockedWanted >= 0 && ped->m_pWanted->GetWantedLevel() != lockedWanted)
		ped->SetWantedLevel(Min(lockedWanted, CWanted::MaximumWantedLevel));
	if (infiniteAmmo && ped->GetWeapon()->m_nAmmoTotal < 900)
		PrepareAmmo(*ped->GetWeapon());
	if (frozenClock)
		CClock::SetGameClock(CClock::GetHours(), CClock::GetMinutes());

	CPad &pad = *CPad::GetPad(0);
	int key = rsNULL;
	if (keyCount) {
		key = keyQueue[keyRead];
		keyRead = (keyRead + 1) % ARRAY_SIZE(keyQueue);
		keyCount--;
	}
	if (key == rsF5) {
		SelectPage(page == CLOSED ? MAIN : CLOSED);
		pad.NewState.Clear();
		return;
	}
	if (page == CLOSED) return;
	pad.NewState.Clear();
	if (key == rsBACKSP) {
		SelectPage(pages[page].parent);
		return;
	}
	const int direction = key == rsPADUP ? -1 : key == rsPADDOWN ? 1 : 0;
	if (direction) {
		do { selected = (selected + direction + 10) % 10; }
		while (!pages[page].items[selected]);
	}
	if (key == rsPAD5) {
		Activate(selected, 1, *ped);
		return;
	}
	const int step = key == rsPADLEFT ? -1 : key == rsPADRIGHT ? 1 : 0;
	if (!step) return;
	// Horizontal input only changes values; it never triggers actions.
	if (page == SPAWNER) SelectSpawnModel(step);
	else if (page == MISSION_SELECT) {
#ifdef MISSION_SWITCHER
		if (CTheScripts::NumberOfMissionScripts) {
			missionIndex = (missionIndex + step + CTheScripts::NumberOfMissionScripts) % CTheScripts::NumberOfMissionScripts;
			snprintf(status, sizeof(status), "Mission %d", missionIndex);
		}
#endif
	} else if ((page == VEHICLE && selected == 0) ||
	    (page == WANTED && selected < 2) || (page == TIME_WEATHER && selected < 2) ||
	    (page == GAME_OPTIONS && selected < 3)) Activate(selected, step, *ped);

}

void
BirdsMenu::Draw()
{
	if (page == CLOSED || FrontEndMenuManager.m_bMenuActive)
		return;
	const Menu &menu = pages[page];
	int visibleRows = 0;
	for (const char *item : menu.items)
		if (item) ++visibleRows;

	const float bottom = 120.0f + visibleRows * 23.0f;
	auto rect = [](float l, float t, float r, float b, CRGBA color) {
		CSprite2d::DrawRect(CRect(SCREEN_SCALE_FROM_LEFT(l), SCREEN_SCALE_Y(t),
		    SCREEN_SCALE_FROM_LEFT(r), SCREEN_SCALE_Y(b)), color);
	};
	rect(24, 44, 374, bottom + 66, CRGBA(12, 17, 26, 238));
	rect(24, 44, 374, 48, CRGBA(58, 211, 194, 255));
	rect(24, 48, 374, 100, CRGBA(23, 33, 47, 255));
	CFont::SetFontStyle(FONT_BANK);
	CFont::SetScale(SCREEN_SCALE_X(0.48f), SCREEN_SCALE_Y(0.65f));
	CFont::SetBackgroundOff();
	CFont::SetPropOn();
	CFont::SetCentreOff();
	CFont::SetRightJustifyOff();
	CFont::SetJustifyOff();
	CFont::SetDropShadowPosition(0);
	CFont::SetWrapx(SCREEN_SCALE_FROM_LEFT(366.0f));
	CFont::SetColor(CRGBA(58, 211, 194, 255));
	Print(36, 56, "RE3 BETA / CLEO");
	CFont::SetColor(CRGBA(244, 247, 252, 255));
	Print(36, 77, menu.title);
	float y = 108;
	for (int i = 0; i < 10; ++i) {
		if (!menu.items[i]) continue;
		if (i == selected) {
			rect(32, y - 1, 366, y + 21, CRGBA(39, 79, 88, 255));
			rect(32, y - 1, 35, y + 21, CRGBA(58, 211, 194, 255));
		}
		CFont::SetColor(i == selected ? CRGBA(255, 255, 255, 255) : CRGBA(175, 188, 207, 255));
		Print(43, y, menu.items[i]);
		y += 23;
	}
	rect(36, bottom - 5, 362, bottom - 4, CRGBA(56, 70, 88, 255));
	CFont::SetScale(SCREEN_SCALE_X(0.38f), SCREEN_SCALE_Y(0.56f));
	CFont::SetColor(CRGBA(175, 188, 207, 255));
	Print(36, bottom + 1, "NUM 8/2: Move   5: Select   4/6: Value");
	Print(36, bottom + 18, "Backspace: Back                 F5: Close");
	CFont::SetColor(CRGBA(58, 211, 194, 255));
	if (status[0]) Print(36, bottom + 40, status);

}

void
BirdsMenu::Reset()
{
	SelectPage(CLOSED);
	lockedWanted = -1;
	frozenClock = false;
	infiniteAmmo = false;
	spawnModel = MI_LANDSTAL;
	missionIndex = 0;
}

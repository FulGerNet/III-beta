#include "common.h"
#include "BetaNoclip.h"
#include "BetaMultiplayer.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif

#include "Automobile.h"
#include "Boat.h"
#include "CivilianPed.h"
#include "Object.h"
#include "ColModel.h"
#include "Camera.h"
#include "RwHelper.h"
#include "VisibilityPlugins.h"
#include "Text.h"
#include "References.h"
#include "CarCtrl.h"
#include "Population.h"
#include "WaterLevel.h"
#include "Lights.h"
#include "PedModelInfo.h"
#include "BirdsMenu.h"
#include "BetaPedCatalog.h"
#include "CdStream.h"
#include "FileMgr.h"
#include "TxdStore.h"
#include <vector>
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
		CHARACTERS4, SPAWNER, RESTART_OPTIONS, MISSION_SELECT, SPAWN_VEHICLES, SPAWN_PEDS, SPAWN_PROPS,
		SPAWN_COMMON_PEDS, SPAWN_STORY_PEDS, SPAWN_EXTRA_PEDS
	};

	struct Menu {
		const char *title;
		const char *items[10];
		Page parent;
	};

	const Menu pages[] = {
		{},
		{ "Beta III", { "Player", "Vehicle workshop", "Weapons", "Spawner", "Time and weather",
			"World and missions", "Pedestrian behaviour", "Teleports", "Fun and extras" }, CLOSED },
		{ "Player", { "Invincibility", "Restore health and armour", "Never tired", "Wanted level",
			"Money", "Random skin", "Character wardrobe", "Suicide", "Save game" }, MAIN },
		{ "Vehicle workshop", { "Paint", "Repair", "Invincibility", "Unflip", "Lock or unlock",
			"Arm with timed bomb", "Warp in or out" }, MAIN },
		{ "Weapons", { "All weapons", "Add ammunition", "Remove all", "Infinite ammo", "Fast reload" }, MAIN },
		{ "Time and Weather", { "Change hour", "Change weather", "Freeze clock", "Fast clock" }, MAIN },
		{ "World and missions", { "Game speed", "Traffic density", "Pedestrian density",
#ifdef MISSION_SWITCHER
			"Mission select",
#else
			nil,
#endif
			"Restart options" }, MAIN },
		{ "Pedestrians", { "Everyone ignores player", "Everyone attacks player", "Weapons for all",
			"Remove nearby weapons", "Nearby peds invincible", "Nearby peds vulnerable", "Riot mode" }, MAIN },
		{ "Characters", { "Asuka", "Bomber", "Catalina", "Chunky", "Colombian 1", "Colombian 2",
			"Colombian 3", "Colombian Robbery", "Curly", "Next page" }, PLAYER },
		{ "Fun and extras", { "Super sprint", "Flying vehicles", "Perfect handling", "Wheels only",
			"Explode all vehicles" }, MAIN },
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
		{ "Spawner", { "Vehicles", "Pedestrians", "Props", "Street musician", "Remove my spawned entities" }, MAIN },
		{ "Restart options", { "No hospital fee", "No arrest fee" }, GAME_OPTIONS },
		{ "Mission select", { "Previous mission", "Next mission", "Start selected mission" }, GAME_OPTIONS },
		{ "Vehicles", {}, SPAWNER },
		{ "Pedestrians", { "Peds", "Story", "Extra" }, SPAWNER },
		{ "Props", {}, SPAWNER },
		{ "Peds", {}, SPAWN_PEDS },
		{ "Story", {}, SPAWN_PEDS },
		{ "Extra", {}, SPAWN_PEDS },
	};
	static_assert(ARRAY_SIZE(pages) == SPAWN_EXTRA_PEDS + 1, "Birds menu pages and IDs differ");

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
	int catalog[MODELINFOSIZE], catalogCount;
	struct StoryPed { int id; char name[24]; };
	StoryPed storyPeds[EXTRADIRSIZE];
	int storyPedCount;
	bool storyCatalogScanned;
	CEntity *preview;
	CEntity *spawned[32];
	int previewRequested = -1;
	bool previewGround;
	CVector previewPosition;
	float previewHeading;
	bool IsPedCatalog(Page p) { return p >= SPAWN_COMMON_PEDS && p <= SPAWN_EXTRA_PEDS; }
	bool IsCatalog(Page p) { return p == SPAWN_VEHICLES || p == SPAWN_PROPS || IsPedCatalog(p); }
	void ClearPreview();
	void UpdatePreview();
	void BuildCatalog();
	int missionIndex;
	CControllerState previousMenuPad;
	bool backHeld, backUsed, consumeA, consumeB;

	void SetStatus(const char *message)
	{
		snprintf(status, sizeof(status), "%s", message);
	}

	void SelectPage(Page next)
	{
		ClearPreview();
		page = next;
		if (next == CLOSED) keyRead = keyWrite = keyCount = 0;
		selected = 0;
		status[0] = '\0';
		if (IsCatalog(page)) { BuildCatalog(); UpdatePreview(); }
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

	void ClearPreview()
	{
		delete preview; // An unregistered render instance; never added to CWorld.
		preview = nil;
		if (previewRequested >= 0) CStreaming::ReleaseModelPreview(previewRequested);
		previewRequested = -1;
		previewGround = false;
	}

	const char *StoryPedName(int id)
	{
		for (int i=0;i<storyPedCount;i++) if (storyPeds[i].id==id) return storyPeds[i].name;
		return nil;
	}

	bool IsStoryPed(const CDirectory::DirectoryInfo &entry)
	{
		unsigned image=entry.offset >> 24;
		if (image >= (unsigned)CdStreamGetNumImages() || !entry.size || entry.size > 4096) return false;
		int file=CFileMgr::OpenFile(CdStreamGetImageName(image), "rb");
		if (!file) return false;
		CFileMgr::Seek(file,(entry.offset & 0xffffff)*2048,SEEK_SET);
		std::vector<uint8> data(entry.size*2048);
		size_t read=CFileMgr::Read(file,(char*)data.data(),data.size());
		CFileMgr::CloseFile(file);
		return read==data.size() && BetaPedCatalog::IsPedClump(data.data(),data.size());
	}

	void RegisterStoryPeds()
	{
		// Models survive an ordinary restart, but not a full ModelInfo reinitialization.
		if (storyPedCount && (!CModelInfo::GetModelInfo(storyPeds[0].id) ||
		    strncmp(CModelInfo::GetModelInfo(storyPeds[0].id)->GetModelName(),"bspawn_",7))) {
			storyPedCount=0; storyCatalogScanned=false;
		}
		if (storyCatalogScanned || !CStreaming::ms_pExtraObjectsDir) return;
		CDirectory *dir=CStreaming::ms_pExtraObjectsDir;
		for (int i=0;i<dir->numEntries && storyPedCount<ARRAY_SIZE(storyPeds);i++) {
			const CDirectory::DirectoryInfo &entry=dir->entries[i];
			if (!IsStoryPed(entry)) continue;
			char unique[24]; snprintf(unique,sizeof(unique),"bspawn_%03d",storyPedCount);
			const char *txd=CTxdStore::FindTxdSlot(entry.name)>=0 ? entry.name : "generic";
			int id=CModelInfo::AddExtraPedModel(unique,txd);
			if (id<0) { SetStatus("Story pedestrian model capacity reached"); break; }
			CStreaming::ms_aInfoForModel[id].SetCdPosnAndSize(entry.offset,entry.size);
			storyPeds[storyPedCount].id=id;
			snprintf(storyPeds[storyPedCount].name,sizeof(storyPeds[storyPedCount].name),"%s",entry.name);
			storyPedCount++;
		}
		storyCatalogScanned=true;
	}

	const char *CatalogName(int id)
	{
		const char *story=StoryPedName(id);
		return story ? story : CModelInfo::GetModelInfo(id)->GetModelName();
	}

	void BuildCatalog()
	{
		catalogCount = 0;
		if (IsPedCatalog(page)) RegisterStoryPeds();
		for (int id = 0; id < MODELINFOSIZE; id++) {
			CBaseModelInfo *mi = CModelInfo::GetModelInfo(id);
			if (!mi || !mi->GetModelName()[0] || !CStreaming::IsObjectInCdImage(id)) continue;
			bool eligible = false;
			if (page == SPAWN_VEHICLES && mi->GetModelType() == MITYPE_VEHICLE) {
				int type = static_cast<CVehicleModelInfo*>(mi)->m_vehicleType;
				eligible = type == VEHICLE_TYPE_CAR || type == VEHICLE_TYPE_BOAT;
			} else if (IsPedCatalog(page) && mi->GetModelType() == MITYPE_PED) {
				// Special slots are rebound by missions; never borrow their identities.
				BetaPedCatalog::SpawnCategory category = BetaPedCatalog::CategoryFor(id, MI_CAS_WOM, StoryPedName(id) != nil, id == MI_PLAYER);
				eligible = !(id >= MI_SPECIAL01 && id <= MI_SPECIAL04) &&
					((page == SPAWN_COMMON_PEDS && category == BetaPedCatalog::COMMON_PEDS) ||
					 (page == SPAWN_STORY_PEDS && category == BetaPedCatalog::STORY_PEDS) ||
					 (page == SPAWN_EXTRA_PEDS && category == BetaPedCatalog::EXTRA_PEDS));
			} else if (page == SPAWN_PROPS) {
				// Dynamic object definitions, not map buildings, LODs or roads.
				eligible = mi->IsSimple() && mi->GetObjectID() >= 0;
			}
			if (eligible) catalog[catalogCount++] = id;
		}
		// Stable alphabetical browsing, including installed beta additions.
		for (int i = 1; i < catalogCount; i++) {
			int id = catalog[i], j = i;
			while (j > 0 && strcasecmp(CatalogName(catalog[j-1]),CatalogName(id)) > 0) {
				catalog[j] = catalog[j-1]; j--;
			}
			catalog[j] = id;
		}
	}

	void UpdatePreview()
	{
		if (!IsCatalog(page) || !catalogCount) { ClearPreview(); return; }
		CEntity *player = FindPlayerEntity();
		if (!player) { ClearPreview(); return; }
		int id = catalog[selected];
		if (previewRequested != id) {
			ClearPreview();
			previewRequested = id;
			// Do not change mission/streaming ownership flags or block the game thread.
			CStreaming::RequestModelForPreview(id);
		}
		if (!preview && !CStreaming::HasModelLoaded(id)) CStreaming::RequestModelForPreview(id);
		if (!preview && CStreaming::HasModelLoaded(id)) {
			// CEntity owns its cloned RW object, model reference and skin hierarchy.
			// No pools, AI, physics, world sectors or save-game entries for previews.
			preview = ::new CEntity;
			preview->SetModelIndex(id);
			if (!preview->m_rwObject) { delete preview; preview = nil; return; }
		}
		if (!preview) return;
		CColModel *col = preview->GetColModel();
		if (!col) { previewGround = false; return; }
		CVector forward = player->GetForward();
		forward.z = 0.0f;
		if (forward.MagnitudeSqr() < 0.001f) forward = CVector(0, 1, 0);
		forward.Normalise();
		float distance = Max(page == SPAWN_VEHICLES ? 5.0f : 3.0f, col->boundingBox.max.y + 2.5f);
		if (player->IsVehicle()) distance += player->GetColModel()->boundingBox.max.y;
		previewPosition = player->GetPosition() + forward * distance;
		float ground = CWorld::FindGroundZFor3DCoord(previewPosition.x, previewPosition.y,
		    player->GetPosition().z + 3.0f, &previewGround);
		float playerGround = player->GetPosition().z - player->GetDistanceFromCentreOfMassToBaseOfModel();
		if (!previewGround) ground = playerGround;
		previewPosition.z = Max(ground, playerGround) - col->boundingBox.min.z + 0.1f;
		if (page == SPAWN_VEHICLES && CModelInfo::IsBoatModel(id)) {
			float water;
			if (CWaterLevel::GetWaterLevelNoWaves(previewPosition.x, previewPosition.y, player->GetPosition().z, &water))
				previewPosition.z = water + 0.25f;
		}
		previewHeading = forward.Heading();
		preview->SetOrientation(0.0f, 0.0f, previewHeading);
		preview->SetPosition(previewPosition);
		preview->GetMatrix().UpdateRW();
		preview->UpdateRwFrame();
#ifdef PED_SKIN
		if (RwObjectGetType(preview->m_rwObject) == rpCLUMP && IsClumpSkinned(preview->GetClump())) preview->UpdateRpHAnim();
#endif
	}

	int FreeSpawnSlot()
	{
		for (int i = 0; i < ARRAY_SIZE(spawned); i++) if (!spawned[i]) return i;
		return -1;
	}

	void RemoveSpawned()
	{
		for (int i = 0; i < ARRAY_SIZE(spawned); i++) {
			CEntity *entity = spawned[i];
			if (!entity) continue;
			// Never remove a vehicle the player has entered.
			if (entity == FindPlayerVehicle()) continue;
			if (entity->IsVehicle()) {
				CVehicle *vehicle = static_cast<CVehicle*>(entity);
				if (vehicle->pDriver || vehicle->m_nNumPassengers) continue;
			}
			CWorld::Remove(entity);
			delete entity; // CPlaceable has a virtual destructor; resolves our reference.
			spawned[i] = nil;
		}
	}

	void SpawnSelected()
	{
		if (!catalogCount || !preview || !preview->m_rwObject) { SetStatus("Loading preview - please wait"); return; }
		int slot = FreeSpawnSlot();
		if (slot < 0) { SetStatus("Limit reached - remove your spawned entities"); return; }
		int id = catalog[selected];
		CColModel *col = preview->GetColModel();
		if (!col) { SetStatus("Model has no usable placement bounds"); return; }
		CVector centre = preview->GetMatrix() * col->boundingSphere.center;
		if (CWorld::TestSphereAgainstWorld(centre, Min(col->boundingSphere.radius, 1.0f),
		    FindPlayerEntity(), false, true, true, true, false, false)) {
			SetStatus("Spawn area occupied - choose a clear space"); return;
		}
		if (page == SPAWN_VEHICLES) {
			if (CPools::GetVehiclePool()->GetNoOfFreeSpaces() < 4) { SetStatus("Vehicle pool is full"); return; }
			bool boat = CModelInfo::IsBoatModel(id);
			CVehicle *vehicle = boat ? static_cast<CVehicle*>(new CBoat(id, RANDOM_VEHICLE)) :
			    static_cast<CVehicle*>(new CAutomobile(id, RANDOM_VEHICLE));
			if (!vehicle) { SetStatus("Could not create vehicle"); return; }
			vehicle->SetPosition(previewPosition);
			vehicle->SetOrientation(0.0f, 0.0f, previewHeading);
			vehicle->bHasBeenOwnedByPlayer = true;
			vehicle->SetStatus(STATUS_ABANDONED);
			vehicle->m_nDoorLock = CARLOCK_UNLOCKED;
			vehicle->GetMatrix().UpdateRW();
			vehicle->UpdateRwFrame();
			CWorld::Add(vehicle);
			spawned[slot] = vehicle;
		} else {
			if (!previewGround) { SetStatus("No ground here - choose another location"); return; }
			if (IsPedCatalog(page)) {
				if (CPools::GetPedPool()->GetNoOfFreeSpaces() < 4) { SetStatus("Pedestrian pool is full"); return; }
				ePedType type = static_cast<CPedModelInfo*>(CModelInfo::GetModelInfo(id))->m_pedType;
				CCivilianPed *ped = new CCivilianPed(type == PEDTYPE_CIVFEMALE || type == PEDTYPE_PROSTITUTE ? PEDTYPE_CIVFEMALE : PEDTYPE_CIVMALE, id);
				if (!ped) { SetStatus("Could not create pedestrian"); return; }
				ped->SetPosition(previewPosition);
				ped->SetOrientation(0.0f, 0.0f, previewHeading);
				ped->SetIdle();
				spawned[slot] = ped;
			} else {
				if (CPools::GetObjectPool()->GetNoOfFreeSpaces() < 4) { SetStatus("Object pool is full"); return; }
				CObject *object = new CObject(id, true);
				if (!object) { SetStatus("Could not create prop"); return; }
				object->ObjectCreatedBy = TEMP_OBJECT;
				CObject::nNoTempObjects++;
				object->m_nEndOfLifeTime = CTimer::GetTimeInMilliseconds() + 300000;
				object->SetPosition(previewPosition);
				object->SetOrientation(0.0f, 0.0f, previewHeading);
				spawned[slot] = object;
			}
			spawned[slot]->GetMatrix().UpdateRW();
			spawned[slot]->UpdateRwFrame();
			CWorld::Add(spawned[slot]);
		}
		if (!spawned[slot]) { SetStatus("Could not spawn model here"); return; }
		spawned[slot]->RegisterReference(&spawned[slot]);
		bool registered = false;
		for (CReference *ref = spawned[slot]->m_pFirstReference; ref; ref = ref->next)
			if (ref->pentity == &spawned[slot]) registered = true;
		if (!registered) {
			CWorld::Remove(spawned[slot]); delete spawned[slot]; spawned[slot] = nil;
			SetStatus("Entity reference pool is full"); return;
		}
		SetStatus("Spawned! Browse another model or go back");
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
		CVehicle *vehicle = FindPlayerVehicle();
		if (item == 6) {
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
			{
				const Page destinations[] = { PLAYER, VEHICLE, WEAPONS, SPAWNER, TIME_WEATHER, GAME_OPTIONS, PEDS, TELEPORTS, CHEATS };
				SelectPage(destinations[item]);
			}
			break;
		case PLAYER:
			switch (item) {
			case 0: SetProofs(ped, !ped.bBulletProof); break;
			case 1: ped.m_fHealth = ped.m_fArmour = 100.0f; break;
			case 2: info.m_bInfiniteSprint = !info.m_bInfiniteSprint; SetStatus(info.m_bInfiniteSprint ? "Enabled" : "Disabled"); break;
			case 3: SelectPage(WANTED); break;
			case 4: SelectPage(MONEY); break;
			case 5: if (!CTheScripts::IsPlayerOnAMission()) ChangePlayerCheat(); else SetStatus("Finish the current mission first"); break;
			case 6: SelectPage(CHARACTERS1); break;
			case 7: ped.m_fHealth = 0.0f; SelectPage(CLOSED); break;
			case 8:
				if (BetaMultiplayer::IsActive()) SetStatus("Map exploration: saving is disabled");
				else if (CTheScripts::IsPlayerOnAMission() || ped.bInVehicle) SetStatus("Available on foot, outside missions");
				else { SelectPage(CLOSED); FrontEndMenuManager.m_bSaveMenuActive = true; }
				break;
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
			if (item < 3) SelectPage(static_cast<Page>(SPAWN_VEHICLES + item));
			else if (item == 3) {
				int count = BetaBuskers::SpawnNearby();
				snprintf(status, sizeof(status), count ? "One musician on nearest sidewalk" : "No suitable wall or sidewalk nearby");
			} else { RemoveSpawned(); SetStatus("Removed your spawns; occupied vehicle kept"); }
			break;
		case SPAWN_PEDS:
			SelectPage(static_cast<Page>(SPAWN_COMMON_PEDS + item));
			break;
		case SPAWN_VEHICLES:
		case SPAWN_COMMON_PEDS:
		case SPAWN_STORY_PEDS:
		case SPAWN_EXTRA_PEDS:
		case SPAWN_PROPS:
			SpawnSelected();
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
				density = Clamp(density + step * 0.2f, 0.2f, 3.4f);
				if (item == 1) CCarCtrl::MaxNumberOfCarsInUse = DEFAULT_MAX_NUMBER_OF_CARS * density;
				else CPopulation::MaxNumberOfPedsInUse = DEFAULT_MAX_NUMBER_OF_PEDS * density;
				FrontEndMenuManager.SaveSettings();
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
bool BirdsMenu::IsOpen() { return page != CLOSED; }

void BirdsMenu::RecordKey(int code)
{
	if (FrontEndMenuManager.m_bMenuActive) return;
	bool held;
	switch (code) {
	case rsF5: held = CPad::TempKeyState.F[4] != 0; break;
	case rsF7: held = CPad::TempKeyState.F[6] != 0; break;
	case rsF6: held = CPad::TempKeyState.F[5] != 0; break;
	case rsPADUP: held = CPad::TempKeyState.NUM8 != 0; break;
	case rsPADDOWN: held = CPad::TempKeyState.NUM2 != 0; break;
	case rsPAD5: held = CPad::TempKeyState.NUM5 != 0; break;
	case rsPADLEFT: held = CPad::TempKeyState.NUM4 != 0; break;
	case rsPADRIGHT: held = CPad::TempKeyState.NUM6 != 0; break;
	case rsBACKSP: held = CPad::TempKeyState.BACKSP != 0; break;
	default: return;
	}
	if (held || (page == CLOSED && code != rsF5 && code != rsF6 && code != rsF7) || keyCount == ARRAY_SIZE(keyQueue)) return;
	keyQueue[keyWrite] = code;
	keyWrite = (keyWrite + 1) % ARRAY_SIZE(keyQueue);
	keyCount++;
}

void
BirdsMenu::Process()
{
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	if (!Re3FeatureEnabled(BETA_BirdsMenu)) return;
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

	// Back alone cycles the camera on release; chords consume all their buttons.
	const CControllerState raw = pad.NewState;
	bool toggleMenu = false, toggleNoclip = false;
 static bool consumeFreecamButton;
 bool toggleFreecam=raw.Select && raw.Square && !previousMenuPad.Square;
 if(toggleFreecam)consumeFreecamButton=true;
 if(!raw.Square)consumeFreecamButton=false;
 if(consumeFreecamButton)pad.NewState.Square=0;
	if (raw.Select) {
		if (!backHeld) backUsed = false;
		toggleMenu = raw.Circle && !previousMenuPad.Circle;
		toggleNoclip = raw.Cross && !previousMenuPad.Cross;
		backUsed = backUsed || toggleMenu || toggleNoclip || toggleFreecam;
		consumeA = consumeA || toggleNoclip;
		consumeB = consumeB || toggleMenu;
		pad.NewState.Square = 0;
		pad.NewState.Select = pad.NewState.Cross = pad.NewState.Circle = 0;
	} else if (backHeld && !backUsed && page == CLOSED) pad.NewState.Select = 255;
	backHeld = raw.Select != 0;
	if (!raw.Cross) consumeA = false;
	if (!raw.Circle) consumeB = false;
	if (consumeA) pad.NewState.Cross = 0;
	if (consumeB) pad.NewState.Circle = 0;
	if(key==rsF7 || toggleFreecam){BetaNoclip::ToggleFreecam();previousMenuPad=raw;return;}
	if (key == rsF6 || toggleNoclip) {
		BetaNoclip::Toggle();
		previousMenuPad = raw;
		return;
	}
	if (key == rsF5 || toggleMenu) {
		previousMenuPad = raw;
		SelectPage(page == CLOSED ? MAIN : CLOSED);
		pad.NewState.Clear();
		return;
	}
	if (page == CLOSED) { previousMenuPad = raw; return; }
	UpdatePreview();
	// Controller navigation shares the same safe action path as the keypad.
	if (key == rsNULL) {
		if ((pad.NewState.DPadUp && !previousMenuPad.DPadUp)) key = rsPADUP;
		else if ((pad.NewState.DPadDown && !previousMenuPad.DPadDown)) key = rsPADDOWN;
		else if ((pad.NewState.DPadLeft && !previousMenuPad.DPadLeft)) key = rsPADLEFT;
		else if ((pad.NewState.DPadRight && !previousMenuPad.DPadRight)) key = rsPADRIGHT;
		else if ((pad.NewState.Cross && !previousMenuPad.Cross)) key = rsPAD5;
		else if ((pad.NewState.Circle && !previousMenuPad.Circle)) key = rsBACKSP;
	}
	previousMenuPad = raw;
	pad.NewState.Clear();
	if (key == rsBACKSP) {
		SelectPage(pages[page].parent);
		return;
	}
	const int direction = key == rsPADUP ? -1 : key == rsPADDOWN ? 1 : 0;
	if (direction) {
		if (IsCatalog(page)) {
			if (catalogCount) selected = (selected + direction + catalogCount) % catalogCount;
			status[0] = '\0';
			UpdatePreview();
		} else {
			do { selected = (selected + direction + 10) % 10; }
			while (!pages[page].items[selected]);
		}
	}
	if (key == rsPAD5) {
		Activate(selected, 1, *ped);
		return;
	}
	const int step = key == rsPADLEFT ? -1 : key == rsPADRIGHT ? 1 : 0;
	if (!step) return;
	// Horizontal input only changes values; it never triggers actions.
	if (IsCatalog(page)) {
		if (catalogCount) selected = Clamp(selected + step * 8, 0, catalogCount - 1);
		status[0] = '\0';
		UpdatePreview();
	}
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

// Draw the preview in the world pass, before post effects and HUD.
void BirdsMenu::RenderPreview()
{
	if (!preview || !preview->m_rwObject || !IsCatalog(page) || FrontEndMenuManager.m_bMenuActive) return;
	DefinedState();
	RwRenderStateSet(rwRENDERSTATEFOGENABLE, (void*)TRUE);
	RwRenderStateSet(rwRENDERSTATEZTESTENABLE, (void*)TRUE);
	RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, (void*)TRUE);
	RwRenderStateSet(rwRENDERSTATECULLMODE, (void*)rwCULLMODECULLNONE);
	// Vehicle callbacks queue glass/alpha components; flush them while the clone lives.
	CVisibilityPlugins::InitAlphaAtomicList();
	bool resetLights = preview->SetupLighting();
	if (page != SPAWN_PROPS) { ActivateDirectional(); SetAmbientColoursForPedsCarsAndObjects(); }
	preview->Render();
	CVisibilityPlugins::RenderAlphaAtomics();
	preview->RemoveLighting(resetLights);
	DeActivateDirectional(); SetAmbientColours();
	DefinedState();
}

namespace
{
	bool MenuValue(int item, char *out, size_t size)
	{
		CPlayerPed *ped = FindPlayerPed();
		if (!ped) return false;
		CPlayerInfo &info = CWorld::Players[CWorld::PlayerInFocus];
		int toggle = -1;
		if (page == PLAYER) {
			if (item == 0) toggle = ped->bBulletProof;
			if (item == 2) toggle = info.m_bInfiniteSprint;
		} else if (page == WEAPONS) {
			if (item == 3) toggle = infiniteAmmo;
			if (item == 4) toggle = info.m_bFastReload;
		} else if (page == TIME_WEATHER) {
			if (item == 0) { snprintf(out, size, "%02u:%02u", CClock::GetHours(), CClock::GetMinutes()); return true; }
			if (item == 1) { const char *names[] = { "Sunny", "Cloudy", "Rainy", "Foggy" }; snprintf(out, size, "%s", names[CWeather::NewWeatherType % 4]); return true; }
			if (item == 2) toggle = frozenClock;
			if (item == 3) toggle = gbFastTime;
		} else if (page == GAME_OPTIONS && item < 3) {
			float value = item == 0 ? CTimer::GetTimeScale() : item == 1 ? CIniFile::CarNumberMultiplier : CIniFile::PedNumberMultiplier;
			snprintf(out, size, "%.2fx", value); return true;
		} else if (page == WANTED) {
			if (item < 2) { snprintf(out, size, "%d stars", item == 0 ? CWanted::MaximumWantedLevel : ped->m_pWanted->GetWantedLevel()); return true; }
			toggle = lockedWanted >= 0;
		} else if (page == RESTART_OPTIONS) {
			toggle = item == 0 ? info.m_bGetOutOfHospitalFree : info.m_bGetOutOfJailFree;
		} else if (page == PEDS && item == 0) toggle = ped->m_pWanted->m_bIgnoredByEveryone;
		else if (page == CHEATS) {
			if (item == 0) toggle = info.m_bInfiniteSprint;
			if (item == 1) toggle = CVehicle::bAllDodosCheat;
			if (item == 3) toggle = CVehicle::bWheelsOnlyCheat;
		} else if (page == VEHICLE && item == 2 && FindPlayerVehicle()) toggle = !FindPlayerVehicle()->bCanBeDamaged;
		if (toggle < 0) return false;
		snprintf(out, size, "%s", toggle ? "ON" : "OFF"); return true;
	}

	void ModelLabel(int id, char *out, size_t size)
	{
		CBaseModelInfo *mi = CModelInfo::GetModelInfo(id);
		const char *name = CatalogName(id);
		if (id == MI_FBI) { snprintf(out,size,"FBI agent"); return; }
		if (IsPedCatalog(page) && StoryPedName(id)) {
			for (int group=0;group<4;group++) for (int item=0;item<10;item++) {
				if (!characters[group][item] || strcasecmp(characters[group][item],name)) continue;
				Page source=group==0 ? CHARACTERS1 : static_cast<Page>(CHARACTERS2+group-1);
				snprintf(out,size,"%s",pages[source].items[item]); return;
			}
		}
		// Use beta vehicle display names when available; internal names for other models.
		if (mi->GetModelType() == MITYPE_VEHICLE) {
			wchar *label = TheText.Get(static_cast<CVehicleModelInfo*>(mi)->m_gameName);
			if (label && label[0]) {
				size_t i = 0;
				for (; i + 1 < size && label[i]; i++) out[i] = label[i] < 128 ? char(label[i]) : '?';
				out[i] = '\0'; return;
			}
		}
		snprintf(out, size, "%s", name);
		for (size_t i = 0; out[i]; i++) {
			if (out[i] == '_') out[i] = ' ';
			else if ((i == 0 || out[i-1] == ' ') && out[i] >= 'a' && out[i] <= 'z') out[i] -= 'a' - 'A';
		}
	}

	// Glyph-by-glyph clipping keeps the marquee inside its header without changing
	// the engine's scissor state or clipping subsequent HUD/font batches.
	void DrawPoliceMarquee()
	{
		const char *text = "Enjoy Beta III - have fun in Liberty City!    ";
		wchar message[128]; AsciiToUnicode(text, message);
		float total = CFont::GetStringWidth(message, true);
		float left = SCREEN_SCALE_FROM_LEFT(31.0f), right = SCREEN_SCALE_FROM_LEFT(303.0f);
		uint32 now = CTimer::GetTimeInMillisecondsPauseMode();
		float travel = float(now % 600000) * SCREEN_SCALE_X(0.055f);
		float cycle = Max(total, right - left) + SCREEN_SCALE_X(28.0f);
		float start = left - fmodf(travel, cycle);
		for (int copy = 0; copy < 2; copy++) {
			float x = start + copy * cycle;
			for (int i = 0; text[i]; i++) {
				wchar glyph[2] = { message[i], 0 };
				float width = CFont::GetStringWidth(glyph, true);
				if (x >= left && x + width <= right && text[i] != ' ') {
					bool blue = ((now / 180 + i / 6) & 1) != 0;
					CRGBA glow = blue ? CRGBA(45, 115, 255, 75) : CRGBA(255, 40, 60, 75);
					CFont::SetColor(glow);
					CFont::PrintString(x-SCREEN_SCALE_X(1.0f), SCREEN_SCALE_Y(55), glyph);
					CFont::PrintString(x+SCREEN_SCALE_X(1.0f), SCREEN_SCALE_Y(55), glyph);
					CFont::SetColor(blue ? CRGBA(110, 180, 255, 255) : CRGBA(255, 105, 115, 255));
					CFont::PrintString(x, SCREEN_SCALE_Y(54), glyph);
				}
				x += width;
			}
		}
	}
}

void BirdsMenu::Draw()
{
	if (FrontEndMenuManager.m_bMenuActive || CTimer::GetIsPaused()) { SelectPage(CLOSED); return; }
	if (page == CLOSED) return;
	const bool catalogPage = IsCatalog(page);
	int count = catalogPage ? catalogCount : 0;
	int indices[10], ordinal = selected;
	if (!catalogPage) for (int i = 0; i < 10; i++) if (pages[page].items[i]) {
		indices[count] = i;
		if (i == selected) ordinal = count;
		count++;
	}
	const int rowLimit = catalogPage ? 8 : 10;
	const int first = (ordinal / rowLimit) * rowLimit;
	const int rows = Min(rowLimit, Max(1, count - first));
	const float bottom = 111.0f + rows * 24.0f;
	auto rect = [](float l, float t, float r, float b, CRGBA color) {
		CSprite2d::DrawRect(CRect(SCREEN_SCALE_FROM_LEFT(l), SCREEN_SCALE_Y(t),
		    SCREEN_SCALE_FROM_LEFT(r), SCREEN_SCALE_Y(b)), color);
	};
	const bool flash = ((CTimer::GetTimeInMillisecondsPauseMode() / 180) & 1) != 0;
	CRGBA accent = flash ? CRGBA(65, 130, 255, 255) : CRGBA(245, 60, 80, 255);
	rect(21, 43, 315, bottom + 83, CRGBA(0, 0, 0, 75));
	rect(18, 40, 312, bottom + 80, CRGBA(10, 13, 20, 232));
	rect(18, 40, 312, 44, accent);
	rect(18, 44, 312, 78, CRGBA(13, 19, 30, 250));
	rect(18, 78, 312, 105, CRGBA(24, 31, 45, 245));
	CFont::SetFontStyle(FONT_BANK);
	CFont::SetScale(SCREEN_SCALE_X(0.40f), SCREEN_SCALE_Y(0.62f));
	CFont::SetBackgroundOff(); CFont::SetPropOn(); CFont::SetCentreOff();
	CFont::SetRightJustifyOff(); CFont::SetJustifyOff(); CFont::SetDropShadowPosition(0);
	CFont::SetWrapx(SCREEN_SCALE_FROM_LEFT(306.0f));
	DrawPoliceMarquee();
	CFont::SetScale(SCREEN_SCALE_X(0.38f), SCREEN_SCALE_Y(0.56f));
	CFont::SetColor(CRGBA(238, 242, 250, 255));
	Print(30, 83, pages[page].title);
	char text[96];
	snprintf(text, sizeof(text), "%d / %d", count ? ordinal + 1 : 0, count);
	CFont::SetRightJustifyOn(); Print(300, 83, text); CFont::SetRightJustifyOff();
	float y = 110;
	for (int row = first; row < Min(first + rowLimit, count); row++, y += 24) {
		int i = catalogPage ? row : indices[row];
		if (i == selected) {
			rect(18, y-1, 312, y+23, CRGBA(40, 52, 73, 255));
			rect(18, y-1, 21, y+23, accent);
		}
		CFont::SetColor(i == selected ? CRGBA(255,255,255,255) : CRGBA(175,186,204,255));
		if (catalogPage) ModelLabel(catalog[i], text, sizeof(text));
		else snprintf(text, sizeof(text), "%s", pages[page].items[i]);
		// Leave a fixed column for values; long model names stay on one row.
		wchar measured[128]; AsciiToUnicode(text, measured);
		for (int length = strlen(text); length > 3 && CFont::GetStringWidth(measured, true) > SCREEN_SCALE_X(catalogPage ? 240.0f : 202.0f); ) {
			text[--length] = '\0'; AsciiToUnicode(text, measured);
		}
		Print(30, y+2, text);
		if (!catalogPage) {
			bool value = MenuValue(i, text, sizeof(text));
			if (!value) snprintf(text, sizeof(text), ">");
			CFont::SetColor(value ? CRGBA(117,205,245,255) : CRGBA(110,127,150,255));
			CFont::SetRightJustifyOn(); Print(300, y+2, text); CFont::SetRightJustifyOff();
		}
	}
	if (!count) { CFont::SetColor(CRGBA(175,186,204,255)); Print(30, y+2, "No models available"); }
	if (count > rowLimit) {
		float barHeight = (rows * 24.0f) * rowLimit / count;
		float barY = 110.0f + (rows * 24.0f - barHeight) * ordinal / Max(1, count - 1);
		rect(308, 110, 311, bottom - 1, CRGBA(38,45,58,255));
		rect(308, barY, 311, barY+barHeight, accent);
	}
	rect(18, bottom+2, 312, bottom+3, CRGBA(49,62,81,255));
	CFont::SetScale(SCREEN_SCALE_X(0.31f), SCREEN_SCALE_Y(0.48f));
	CFont::SetColor(CRGBA(165,180,201,255));
	Print(28, bottom+10, catalogPage ? "NUM 8/2 Browse   4/6 Page   5 Spawn" : "NUM 8/2 Move   4/6 Value   5 Select");
	Print(28, bottom+25, "Backspace Back   F5 Close   D-pad / A / B");
	CFont::SetColor(CRGBA(118,199,240,255));
	const char *hint = status[0] ? status : catalogPage ?
	    (!preview ? "Loading 3D preview..." : "3D preview only - press 5 to spawn") :
	    page == SPAWNER ? "Preview, choose, then confirm your spawn" : "Beta III / choose a category";
	// Status may wrap across the two reserved footer lines.
	Print(28, bottom+45, hint);
	CFont::SetRightJustifyOff();
}

void
BirdsMenu::Reset()
{
	SelectPage(CLOSED);
	BetaNoclip::Reset();
	lockedWanted = -1;
	frozenClock = false;
	infiniteAmmo = false;
	RemoveSpawned();
	for (int i = 0; i < ARRAY_SIZE(spawned); i++) {
		CEntity *entity = spawned[i];
		spawned[i] = nil;
		if (entity) entity->PruneReferences();
	}
	catalogCount = 0;
	missionIndex = 0;
	previousMenuPad.Clear();
	backHeld = backUsed = consumeA = consumeB = false;
}

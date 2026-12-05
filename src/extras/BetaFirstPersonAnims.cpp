#include "common.h"
#include "BetaFirstPersonAnims.h"
#include "AnimManager.h"
#include "AnimBlendAssociation.h"
#include "AnimBlendClumpData.h"
#include "RpAnimBlend.h"
#include "FileMgr.h"
#include "PlayerPed.h"
#include "Weapon.h"
#include "WeaponInfo.h"
#include "main.h"
#include "World.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif

namespace {
const int FIRST_PERSON_ANIM_ID = 1024;
bool loaded;
bool wasActive;
struct WeaponTiming { float start, end, fire; };
WeaponTiming timing[13];
const char *weaponNames[] = {
	"Unarmed", "BaseballBat", "Colt45", "Uzi", "Shotgun", "Ak47", "M16",
	"SniperRifle", "RocketLauncher", "Flamethrower", "Molotov", "Grenade", "Detonator"
};
const char *animationNames[] = {
	"idle_pistol", "idle_uzi", "idle_shotgun", "idle_ak", "idle_m16", "idle_sniper",
	"idle_rpg", "idle_flame", "idle_grenade", "idle_bat", "sprint_pistol", "sprint_uzi",
	"sprint_grenade", "fire_pistol", "reload_pistol", "fire_uzi", "reload_uzi",
	"fire_shotgun", "fire_ak", "reload_ak", "fire_m16", "reload_m16", "fire_flame",
	"grenade_start", "grenade_throw", "grenade_throwu", "detonator", "bat_hit",
	"bat_hit_floor", "punch_right", "punch_run", "punch_left"
};

bool IsOverlay(CAnimBlendAssociation *assoc)
{
	return (assoc->flags & ASSOC_FIRSTPERSON) != 0;
}

// Restore source sequence bindings without retaining pointers to associations
// across frames: gameplay callbacks are free to delete them at any time.
void RestoreSource(RpClump *clump, CAnimBlendAssociation *assoc)
{
	if (!(assoc->flags & ASSOC_FP_SUPPRESSED)) return;
	CAnimManager::UncompressAnimation(assoc->hierarchy);
	CAnimBlendClumpData *data = *RPANIMBLENDCLUMPDATA(clump);
	for (int i = 0; i < assoc->hierarchy->numSequences; ++i) {
		CAnimBlendSequence *sequence = &assoc->hierarchy->sequences[i];
		AnimBlendFrameData *frame = RpAnimBlendClumpFindFrame(clump, sequence->name);
		if (frame && sequence->numFrames > 0) {
			CAnimBlendNode &node = assoc->nodes[frame - data->frames];
			node.sequence = sequence;
			node.FindKeyFrame(assoc->currentTime);
		}
	}
	assoc->flags &= ~ASSOC_FP_SUPPRESSED;
}

int IdleAnimation(eWeaponType weapon, bool sprint)
{
	switch (weapon) {
	case WEAPONTYPE_BASEBALLBAT: return 9;
	case WEAPONTYPE_COLT45: return sprint ? 10 : 0;
	case WEAPONTYPE_UZI: return sprint ? 11 : 1;
	case WEAPONTYPE_SHOTGUN: return 2;
	case WEAPONTYPE_AK47: return 3;
	case WEAPONTYPE_M16: return 4;
	case WEAPONTYPE_SNIPERRIFLE: return 5;
	case WEAPONTYPE_ROCKETLAUNCHER: return 6;
	case WEAPONTYPE_FLAMETHROWER: return 7;
	case WEAPONTYPE_MOLOTOV:
	case WEAPONTYPE_GRENADE: return sprint ? 12 : 8;
	default: return -1;
	}
}

int FireAnimation(eWeaponType weapon)
{
	switch (weapon) {
	case WEAPONTYPE_COLT45: return 13;
	case WEAPONTYPE_UZI: return 15;
	case WEAPONTYPE_SHOTGUN: return 17;
	case WEAPONTYPE_AK47: return 18;
	case WEAPONTYPE_M16: return 20;
	case WEAPONTYPE_FLAMETHROWER: return 22;
	default: return -1;
	}
}

int ActionAnimation(CAnimBlendAssociation *source, eWeaponType weapon)
{
	switch (source->animId) {
	case ANIM_STD_WEAPON_HGUN_BODY:
	case ANIM_STD_WEAPON_AK_BODY:
	case ANIM_STD_WEAPON_PUMP: return FireAnimation(weapon);
	case ANIM_STD_HGUN_RELOAD: return weapon == WEAPONTYPE_UZI ? 16 : 14;
	case ANIM_STD_AK_RELOAD: return weapon == WEAPONTYPE_M16 ? 21 : 19;
	case ANIM_STD_START_THROW: return 23;
	case ANIM_STD_WEAPON_THROW: return 24;
	case ANIM_STD_THROW_UNDER:
	case ANIM_STD_THROW_UNDER2: return 25;
	case ANIM_STD_DETONATE: return 26;
	case ANIM_STD_WEAPON_BAT_H: return 27;
	case ANIM_STD_WEAPON_BAT_V: return 28;
	case ANIM_STD_FIGHT_PUNCH:
	case ANIM_STD_FIGHT_HEAD: return 29;
	case ANIM_STD_PUNCH:
	case ANIM_STD_PARTIAL_PUNCH: return 30;
	case ANIM_STD_FIGHT_LHOOK: return 31;
	default: return -1;
	}
}
}

void BetaFirstPersonLoadAnimations()
{
	loaded = wasActive = false;
	for (int i = 0; i < 13; ++i) timing[i] = { 0.0f, 0.0f, -1.0f };
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	if (!Re3FeatureEnabled(BETA_FirstPerson)) return;
#endif
	int fd = CFileMgr::OpenFile("ANIM\\FPS.IFP", "rb");
	if (fd <= 0) return;
	CAnimManager::LoadAnimFile(fd, true);
	CFileMgr::CloseFile(fd);
	CAnimBlock *block = CAnimManager::GetAnimationBlock("fps");
	if (!block) return;
	for (int i = 0; i < ARRAY_SIZE(animationNames); ++i)
		if (!CAnimManager::GetAnimation(animationNames[i], block)) return;
	loaded = true;
	fd = CFileMgr::OpenFile("fp_weapons.dat", "r");
	if (fd <= 0) return;
	char line[256], name[64];
	int start, end, fire;
	while (CFileMgr::ReadLine(fd, line, sizeof(line))) {
		if (sscanf(line, "%63s %d %d %d", name, &start, &end, &fire) != 4) continue;
		if (start < 0 || end < start || fire < 0 || end > 300) continue;
		for (int i = 0; i < ARRAY_SIZE(weaponNames); ++i)
			if (strcmp(name, weaponNames[i]) == 0)
				timing[i] = { start / 30.0f, end / 30.0f, fire / 30.0f };
	}
	CFileMgr::CloseFile(fd);
}

void BetaFirstPersonShutdownAnimations()
{
	// CWorld destroys clumps (and their private overlays) before AnimManager.
	// Never dereference a player/clump here during a reload or shutdown.
	loaded = wasActive = false;
}

void BetaFirstPersonUpdateAnimations(bool active)
{
	if (!loaded || (!active && !wasActive)) return;
	CPlayerPed *player = FindPlayerPed();
	RpClump *clump = player ? player->GetClump() : nil;
	if (!clump || !RpAnimBlendClumpIsInitialized(clump)) { wasActive = false; return; }
	CAnimBlendAssociation *overlay = nil, *action = nil;
	int actionId = -1;
	eWeaponType weapon = player->GetWeapon()->m_eWeaponType;
	for (CAnimBlendAssociation *assoc = RpAnimBlendClumpGetFirstAssociation(clump); assoc; ) {
		CAnimBlendAssociation *next = RpAnimBlendGetNextAssociation(assoc);
		RestoreSource(clump, assoc);
		if (IsOverlay(assoc)) {
			if (overlay) delete assoc;
			else overlay = assoc;
		} else if (active && assoc->blendAmount > 0.05f) {
			int id = ActionAnimation(assoc, weapon);
			if (id >= 0 && (!action || assoc->blendAmount > action->blendAmount)) {
				action = assoc; actionId = id;
			}
		}
		assoc = next;
	}
	bool allowed = active && !player->bInVehicle && player->m_fHealth > 0.0f &&
		(player->IsPedInControl() || player->GetPedState() == PED_ATTACK || player->GetPedState() == PED_FIGHT);
	int id = allowed ? (action ? actionId : IdleAnimation(weapon, player->m_nMoveState == PEDMOVE_SPRINT)) : -1;
	if (id < 0) {
		if (overlay) delete overlay;
		wasActive = active;
		return;
	}
	CAnimBlock *block = CAnimManager::GetAnimationBlock("fps");
	if (!block) { wasActive = false; return; }
	CAnimBlendHierarchy *hierarchy = CAnimManager::GetAnimation(animationNames[id], block);
	CAnimManager::UncompressAnimation(hierarchy);
	if (!overlay || overlay->animId != FIRST_PERSON_ANIM_ID + id) {
		if (overlay) delete overlay;
		overlay = new CAnimBlendAssociation;
		overlay->Init(clump, hierarchy);
		overlay->animId = FIRST_PERSON_ANIM_ID + id;
		overlay->flags = ASSOC_FIRSTPERSON | ASSOC_PARTIAL | ASSOC_REPEAT;
		(*RPANIMBLENDCLUMPDATA(clump))->link.Prepend(&overlay->link);
		overlay->Start(0.0f);
	}
	overlay->blendAmount = 1.0f;
	overlay->blendDelta = 0.0f;
	if (action) {
		// Keep the original action, callbacks, hit detection and weapon timings.
		// Only its matching upper-body sequences are replaced for presentation.
		float sourceLength = action->hierarchy->totalLength;
		float targetLength = hierarchy->totalLength;
		float time = sourceLength > 0.0f ? action->currentTime / sourceLength * targetLength : 0.0f;
		if (id == FireAnimation(weapon) && weapon >= 0 && weapon < 13) {
			float sourceFire = CWeaponInfo::GetWeaponInfo(weapon)->m_fAnimFrameFire;
			float targetFire = timing[weapon].fire;
			if (sourceFire > 0.0f && sourceFire < sourceLength && targetFire >= 0.0f && targetFire < targetLength) {
				if (action->currentTime <= sourceFire) time = action->currentTime / sourceFire * targetFire;
				else time = targetFire + (action->currentTime - sourceFire) /
					(sourceLength - sourceFire) * (targetLength - targetFire);
			}
		}
		overlay->SetCurrentTime(Clamp(time, 0.0f, Max(0.0f, targetLength - 0.0001f)));
		overlay->flags &= ~ASSOC_RUNNING;
		for (int i = 0; i < Min(action->numNodes, overlay->numNodes); ++i)
			if (overlay->nodes[i].sequence) action->nodes[i].sequence = nil;
		action->flags |= ASSOC_FP_SUPPRESSED;
	} else overlay->flags |= ASSOC_RUNNING;
	wasActive = active;
}

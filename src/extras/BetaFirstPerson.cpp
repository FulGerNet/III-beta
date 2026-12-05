// Native adaptation of GeniusZ's The First Person View for III.
// Uses re3 objects and input; never loads the original executable hooks.
#include "common.h"
#include "BetaFirstPerson.h"
#include "BetaFirstPersonAnims.h"
#include "Camera.h"
#include "PlayerPed.h"
#include "Vehicle.h"
#include "Pad.h"
#include "Frontend.h"
#include "Replay.h"
#include "CutsceneMgr.h"
#include "World.h"
#include "General.h"
#include "main.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif

float BetaFirstPersonFOV = 80.0f;
int8 BetaFirstPersonHeadBob = 0;
static bool active;
static float yaw, pitch, vehicleYaw, smoothFov;
static bool wasInVehicle;
static float eyeHeight;
static bool centeredCrosshair;
static float previousCrosshairX, previousCrosshairY;

bool BetaFirstPersonActive() { return active; }
void BetaFirstPersonReset()
{
	active = false;
	if (centeredCrosshair) {
		TheCamera.m_f3rdPersonCHairMultX = previousCrosshairX;
		TheCamera.m_f3rdPersonCHairMultY = previousCrosshairY;
		centeredCrosshair = false;
	}
}

bool BetaFirstPersonAvailable()
{
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	return Re3FeatureEnabled(BETA_FirstPerson);
#else
	return false;
#endif
}

void BetaFirstPersonUpdateState()
{
	if (TheCamera.Cams[TheCamera.ActiveCam].Mode != CCam::MODE_BETA_FIRSTPERSON || !BetaFirstPersonAvailable()) {
		BetaFirstPersonReset();
		BetaFirstPersonUpdateAnimations(false);
	}
}

bool BetaFirstPersonProcess(CCam &cam)
{
	CPlayerPed *ped = FindPlayerPed();
	bool eligible = BetaFirstPersonAvailable() && ped && ped->GetClump() &&
	    !TheCamera.m_WideScreenOn && TheCamera.m_bLookingAtPlayer &&
	    !TheCamera.WorldViewerBeingUsed && !FrontEndMenuManager.m_bMenuActive &&
	    !CCutsceneMgr::IsRunning() && !CReplay::IsPlayingBack() &&
	    ped->GetPedState() != PED_DEAD && ped->GetPedState() != PED_DIE &&
	    ped->GetPedState() != PED_ARRESTED && !CTimer::GetIsPaused();
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	eligible = eligible && Re3FeatureEnabled(BETA_FirstPerson);
#endif
	eligible = eligible && cam.Mode == CCam::MODE_BETA_FIRSTPERSON &&
	    &cam == &TheCamera.Cams[TheCamera.ActiveCam];
	if (!eligible) {
		BetaFirstPersonReset();
		BetaFirstPersonUpdateAnimations(false);
		return false;
	}
	CPad *pad = CPad::GetPad(0);
	bool inVehicle = ped->bInVehicle && ped->m_pMyVehicle;
	bool starting = !active || cam.ResetStatics || wasInVehicle != inVehicle;
	if (starting) {
		yaw = ped->m_fRotationCur;
		pitch = vehicleYaw = 0.0f;
		smoothFov = Clamp(BetaFirstPersonFOV, 50.0f, 110.0f);
	}
	active = true;
	if (!centeredCrosshair) {
		previousCrosshairX = TheCamera.m_f3rdPersonCHairMultX;
		previousCrosshairY = TheCamera.m_f3rdPersonCHairMultY;
		centeredCrosshair = true;
	}
	TheCamera.m_f3rdPersonCHairMultX = TheCamera.m_f3rdPersonCHairMultY = 0.5f;
	wasInVehicle = inVehicle;
	float step = Min(CTimer::GetTimeStep(), 3.0f);
	if (!pad->ArePlayerControlsDisabled()) {
		float dx = -pad->GetMouseXThisFrame() * TheCamera.m_fMouseAccelHorzntl;
		float dy = pad->GetMouseYThisFrame() * TheCamera.m_fMouseAccelVertical;
		dx -= pad->LookAroundLeftRight() * 0.0007f * step;
		dy += pad->LookAroundUpDown() * 0.0005f * step;
		if (inVehicle) vehicleYaw += dx;
		else yaw += dx;
		pitch = Clamp(pitch + dy, DEGTORAD(-70.0f), DEGTORAD(70.0f));
	}
	CVector forward, right, baseUp(0.0f, 0.0f, 1.0f);
	if (inVehicle) {
		CVehicle *vehicle = ped->m_pMyVehicle;
		vehicleYaw = Clamp(vehicleYaw, -PI, PI);
		float look = vehicleYaw;
		if (pad->GetLookBehindForCar()) look = PI;
		else if (pad->GetLookLeft()) look = HALFPI;
		else if (pad->GetLookRight()) look = -HALFPI;
		forward = vehicle->GetForward() * Cos(look) - vehicle->GetRight() * Sin(look);
		baseUp = vehicle->GetUp();
	} else {
		yaw = CGeneral::LimitRadianAngle(yaw);
		forward = CVector(-Sin(yaw), Cos(yaw), 0.0f);
		if (!pad->ArePlayerControlsDisabled() && ped->IsPedInControl()) {
			ped->m_fRotationCur = ped->m_fRotationDest = yaw;
			ped->SetHeading(yaw);
			ped->GetMatrix().UpdateRW();
		}
		if (pad->GetLookBehindForPed()) forward = -forward;
	}
	CVector front = forward * Cos(pitch) + baseUp * Sin(pitch);
	front.Normalise();
	right = CrossProduct(front, baseUp);
	right.Normalise();
	CVector up = CrossProduct(right, front);
	up.Normalise();
	RwV3d head;
	ped->m_pedIK.GetComponentPosition(head, PED_HEAD);
	if (starting) {
		eyeHeight = head.z - ped->GetPosition().z;
		if (eyeHeight < 0.3f || eyeHeight > 1.1f) eyeHeight = 0.59f;
	}
	CVector source(head.x, head.y, head.z);
	if (!inVehicle && !BetaFirstPersonHeadBob && ped->bIsStanding && !ped->bIsInTheAir)
		source = ped->GetPosition() + CVector(0.0f, 0.0f, eyeHeight);
	CVector eye = source + forward * 0.12f + baseUp * 0.06f;
	CColPoint hit;
	CEntity *entity = nil;
	if (CWorld::ProcessLineOfSight(source, eye, hit, entity, true, false, false, true, false, true, true))
		eye = hit.point - front * 0.03f;
	source = eye;
	float targetFov = Clamp(BetaFirstPersonFOV, 50.0f, 110.0f);
	if (!inVehicle && pad->GetTarget()) targetFov *= 0.75f;
	smoothFov += (targetFov - smoothFov) * Min(1.0f, 0.2f * step);
	cam.Source = source;
	cam.SourceBeforeLookBehind = source;
	cam.Front = front;
	cam.Up = up;
	cam.FOV = smoothFov;
	cam.Alpha = pitch;
	cam.Beta = yaw + HALFPI;
	cam.ResetStatics = false;
	cam.LookingBehind = cam.LookingLeft = cam.LookingRight = false;
	cam.DirectionWasLooking = LOOKING_FORWARD;
	cam.m_cvecTargetCoorsForFudgeInter = source + front * 3.0f;
	TheCamera.m_AlphaForPlayerAnim1rstPerson = pitch;
	RwCameraSetNearClipPlane(Scene.camera, 0.03f);
	BetaFirstPersonUpdateAnimations(!inVehicle);
	return true;
}

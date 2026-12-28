#include "common.h"
#include <rpskin.h>

#include "main.h"
#include "RwHelper.h"
#include "RpAnimBlend.h"
#include "AnimBlendClumpData.h"
#include "Bones.h"
#include "Directory.h"
#include "CutsceneMgr.h"
#include "Streaming.h"
#include "CutsceneHead.h"
#include "CdStream.h"
#include "General.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "PlayerSkin.h"
#include "Re3Paths.h"
#include "ModelInfo.h"
#include "ModelIndices.h"
#include "NodeName.h"

static RpAtomic *FindBetaHead(RpAtomic *atomic, void *result)
{
	if (CGeneral::faststricmp(GetFrameNodeName(RpAtomicGetFrame(atomic)), "Shead") == 0)
		*(RpAtomic**)result = atomic;
	return atomic;
}

void CCutsceneHead::DeleteBetaHead()
{
	if (!m_betaHead) return;
	RwFrame *frame = RpAtomicGetFrame(m_betaHead);
	RpAtomicDestroy(m_betaHead);
	RwFrameDestroy(frame);
	m_betaHead = nil;
}
#endif

CCutsceneHead::~CCutsceneHead()
{
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	DeleteBetaHead();
#endif
}

#ifdef GTA_PS2_STUFF
// this is a total hack to switch between PC and PS2 code
static bool lastLoadedSKA;
#endif

CCutsceneHead::CCutsceneHead(CObject *obj)
{
	RpAtomic *atm;
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	m_betaHead = nil;
#endif

	assert(RwObjectGetType(obj->m_rwObject) == rpCLUMP);
#ifdef PED_SKIN
	unk1 = 0;
	bIsSkinned = false;
	m_parentObject = (CCutsceneObject*)obj;
	// Hide original head
	if(IsClumpSkinned(obj->GetClump())){
		m_parentObject->SetRenderHead(false);
		bIsSkinned = true;
	}else
#endif
	{
		m_pHeadNode = RpAnimBlendClumpFindFrame((RpClump*)obj->m_rwObject, "Shead")->frame;
		atm = (RpAtomic*)GetFirstObject(m_pHeadNode);
		if(atm){
			assert(RwObjectGetType((RwObject*)atm) == rpATOMIC);
			RpAtomicSetFlags(atm, RpAtomicGetFlags(atm) & ~rpATOMICRENDER);
		}
	}
}

void
CCutsceneHead::CreateRwObject(void)
{
	RpAtomic *atm;

	CEntity::CreateRwObject();
	assert(RwObjectGetType(m_rwObject) == rpCLUMP);
	atm = GetFirstAtomic((RpClump*)m_rwObject);
	RpSkinAtomicSetHAnimHierarchy(atm, RpHAnimFrameGetHierarchy(GetFirstChild(RpClumpGetFrame((RpClump*)m_rwObject))));
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	// The scripted playerh model is a separate retail head; it does not inherit
	// the chosen gameplay appearance. Clone Beta's actual Shead geometry and
	// attach it to the cutscene body's head transform when drawing.
	DeleteBetaHead();
	CBaseModelInfo *head = CModelInfo::GetModelInfo(GetModelIndex());
	CBaseModelInfo *player = CModelInfo::GetModelInfo(MI_PLAYER);
	RpClump *replacement = nil;
	if (CPlayerSkin::IsBetaActive() && head && player && player->GetRwObject() &&
	    CGeneral::faststricmp(head->GetModelName(), "playerh") == 0)
        replacement = (RpClump*)player->GetRwObject();
    // Luigi uses the beta mesh bound to the native animated facial rig.
    // Cloning a rigid Shead here would bypass its mouth and jaw animation.
    if (Re3FeatureEnabled(BETA_MariaLuigi) && head &&
        CGeneral::faststricmp(head->GetModelName(), "mariah") == 0) {
#ifdef PED_SKIN
        if (m_parentObject) replacement = m_parentObject->GetClump();
#endif
    }
    if (replacement) {
        RpAtomic *source = nil;
        RpClumpForAllAtomics(replacement, FindBetaHead, &source);
		if (source) {
			m_betaHead = RpAtomicClone(source);
			if (m_betaHead) {
				RpAtomicSetFrame(m_betaHead, RwFrameCreate());
				RpAtomicSetFlags(m_betaHead, rpATOMICRENDER);
				RpAtomicSetRenderCallBack(m_betaHead, nil);
			}
		}
	}
#endif
}

void
CCutsceneHead::DeleteRwObject(void)
{
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	DeleteBetaHead();
#endif
	CEntity::DeleteRwObject();
}

void
CCutsceneHead::ProcessControl(void)
{
	RpAtomic *atm;
	RpHAnimHierarchy *hier;

	// android/xbox calls is at the end
	CPhysical::ProcessControl();

#ifdef PED_SKIN
	if(bIsSkinned){
		UpdateRpHAnim();
		UpdateRwFrame();

		RpHAnimHierarchy *hier = GetAnimHierarchyFromSkinClump(m_parentObject->GetClump());
		int idx = RpHAnimIDGetIndex(hier, BONE_head);
		RwMatrix *mat = &RpHAnimHierarchyGetMatrixArray(hier)[idx];
		if(RwV3dLength(&mat->pos) > 100.0f){
			m_matrix.SetRotateY(PI/2);
			m_matrix = CMatrix(mat) * m_matrix;
		}
	}else
#endif
	{
		m_matrix.SetRotateY(PI/2);
		m_matrix = CMatrix(RwFrameGetLTM(m_pHeadNode)) * m_matrix;
	}

	assert(RwObjectGetType(m_rwObject) == rpCLUMP);
	atm = GetFirstAtomic((RpClump*)m_rwObject);
	hier = RpSkinAtomicGetHAnimHierarchy(atm);
#ifdef GTA_PS2_STUFF
	// PS2 only plays anims in cutscene, PC always plays anims
	if(!lastLoadedSKA || CCutsceneMgr::IsRunning())
#endif
	RpHAnimHierarchyAddAnimTime(hier, CTimer::GetTimeStepNonClippedInSeconds());
}

void
CCutsceneHead::Render(void)
{
	RpAtomic *atm;
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	if (m_betaHead) {
		const RwMatrix *matrix = nil;
#ifdef PED_SKIN
		if (bIsSkinned) {
			RpHAnimHierarchy *hier = GetAnimHierarchyFromSkinClump(m_parentObject->GetClump());
			RpHAnimHierarchyUpdateMatrices(hier);
			int index = RpHAnimIDGetIndex(hier, BONE_head);
			if (index >= 0) matrix = &RpHAnimHierarchyGetMatrixArray(hier)[index];
		} else
#endif
			matrix = RwFrameGetLTM(m_pHeadNode);
		if (matrix) {
			RwFrame *frame = RpAtomicGetFrame(m_betaHead);
			*RwFrameGetMatrix(frame) = *matrix;
			RwFrameUpdateObjects(frame);
			RpAtomicRender(m_betaHead);
		}
		return;
	}
#endif

#ifdef PED_SKIN
	if(bIsSkinned){
		RpHAnimHierarchy *hier = GetAnimHierarchyFromSkinClump(m_parentObject->GetClump());
		RpHAnimHierarchyUpdateMatrices(hier);
		int idx = RpHAnimIDGetIndex(hier, BONE_head);
		RwMatrix *mat = &RpHAnimHierarchyGetMatrixArray(hier)[idx];
		if(RwV3dLength(&mat->pos) > 100.0f){
			m_matrix.SetRotateY(PI/2);
			m_matrix = CMatrix(mat) * m_matrix;
		}
		// This is head...it has no limbs
#ifndef FIX_BUGS
		RenderLimb(BONE_Lhand);
		RenderLimb(BONE_Rhand);
#endif
	}else
#endif
	{
		m_matrix.SetRotateY(PI/2);
		m_matrix = CMatrix(RwFrameGetLTM(m_pHeadNode)) * m_matrix;
	}

	UpdateRwFrame();

	assert(RwObjectGetType(m_rwObject) == rpCLUMP);
	atm = GetFirstAtomic((RpClump*)m_rwObject);
	RpHAnimHierarchyUpdateMatrices(RpSkinAtomicGetHAnimHierarchy(atm));

	CObject::Render();
}

#ifdef PED_SKIN
void
CCutsceneHead::RenderLimb(int32 bone)
{
	// It's not clear what this is...
	// modelinfo for this object is not a ped so it also doesn't have any limbs
#ifndef FIX_BUGS
	RpAtomic *atomic;
	RpHAnimHierarchy *hier = GetAnimHierarchyFromSkinClump(m_parentObject->GetClump());
	int idx = RpHAnimIDGetIndex(hier, bone);
	RwMatrix *mats = RpHAnimHierarchyGetMatrixArray(hier);
	CPedModelInfo *mi = (CPedModelInfo*)CModelInfo::GetModelInfo(GetModelIndex());
	assert(mi->GetModelType() == MITYPE_PED);
	switch(bone){
	case BONE_Lhand:
		atomic = mi->getLeftHand();
		break;
	case BONE_Rhand:
		atomic = mi->getRightHand();
		break;
	default:
		return;
	}
	if(atomic){
		RwFrame *frame = RpAtomicGetFrame(atomic);
		RwMatrixTransform(RwFrameGetMatrix(frame), &mats[idx], rwCOMBINEREPLACE);
		RwFrameUpdateObjects(frame);
		RpAtomicRender(atomic);
	}
#endif
}
#endif

void
CCutsceneHead::PlayAnimation(const char *animName)
{
	RpAtomic *atm;
	RpHAnimHierarchy *hier;
	RpHAnimAnimation *anim;
	uint32 offset, size;
	RwStream *stream;

#ifdef GTA_PS2_STUFF
	lastLoadedSKA = false;
#endif

	assert(RwObjectGetType(m_rwObject) == rpCLUMP);
	atm = GetFirstAtomic((RpClump*)m_rwObject);
	hier = RpSkinAtomicGetHAnimHierarchy(atm);

	sprintf(gString, "%s.anm", animName);

	if(CCutsceneMgr::ms_pCutsceneDir->FindItem(gString, offset, size)){
		stream = RwStreamOpen(rwSTREAMFILENAME, rwSTREAMREAD, "ANIM\\CUTS.IMG");
		assert(stream);

		CStreaming::MakeSpaceFor(size * CDSTREAM_SECTOR_SIZE);
		CStreaming::ImGonnaUseStreamingMemory();

		RwStreamSkip(stream, offset*2048);
		if(RwStreamFindChunk(stream, rwID_HANIMANIMATION, nil, nil)){
			anim = RpHAnimAnimationStreamRead(stream);
			RpHAnimHierarchySetCurrentAnim(hier, anim);
		}

		CStreaming::IHaveUsedStreamingMemory();

		RwStreamClose(stream, nil);
	}
#ifdef GTA_PS2_STUFF
#ifdef LIBRW
	else{
		sprintf(gString, "%s.ska", animName);

		if(CCutsceneMgr::ms_pCutsceneDir->FindItem(gString, offset, size)){
			stream = RwStreamOpen(rwSTREAMFILENAME, rwSTREAMREAD, "ANIM\\CUTS.IMG");
			assert(stream);

			CStreaming::MakeSpaceFor(size * CDSTREAM_SECTOR_SIZE);
			CStreaming::ImGonnaUseStreamingMemory();

			RwStreamSkip(stream, offset*2048);
			anim = rw::Animation::streamReadLegacy(stream);
			RpHAnimHierarchySetCurrentAnim(hier, anim);

			CStreaming::IHaveUsedStreamingMemory();

			RwStreamClose(stream, nil);

			lastLoadedSKA = true;
		}
	}
#endif
#endif
}

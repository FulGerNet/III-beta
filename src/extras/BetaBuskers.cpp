#include "common.h"
#include <algorithm>
#include <vector>
#include "BetaBuskers.h"
#include "AnimBlendAssociation.h"
#include "AnimBlendClumpData.h"
#include "AnimBlendSequence.h"
#include "AnimManager.h"
#include "RpAnimBlend.h"
#include "Camera.h"
#include "CivilianPed.h"
#include "ColPoint.h"
#include "CutsceneMgr.h"
#include "FileLoader.h"
#include "FileMgr.h"
#include "Frontend.h"
#include "Garages.h"
#include "General.h"
#include "ModelInfo.h"
#include "ModelIndices.h"
#include "PlayerPed.h"
#include "PathFind.h"
#include "Pools.h"
#include "Replay.h"
#include "Streaming.h"
#include "Timer.h"
#include "World.h"
#include "main.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include "Re3Paths.h"
#endif
#if defined(AUDIO_OAL)
#include <AL/al.h>
#include <mpg123.h>
#endif

namespace BetaBuskers {
namespace {
const int COUNT = 4;
const int JOINTS = 17;
struct Pose { char name[24]; int parent; CMatrix matrix; };
struct Performer {
	int32 handle;
	int variant;
	bool playing;
	uint8 frameFlags[JOINTS];
	Performer() : handle(-1), variant(0), playing(false) { memset(frameFlags, 0, sizeof(frameFlags)); }
};
Performer performers[COUNT];
Pose poses[COUNT][JOINTS];
float originZ[COUNT];
CAnimBlendHierarchy loops[COUNT];
bool loopBuilt[COUNT], available, pending, audioAttempted;
int groupSize, variants[COUNT];
CVector pitches[COUNT], groupCentre;
float groupHeading;
uint32 nextAttempt, requestTime, interruptedAt, lastTime;
const char *availabilityReason = "not initialized";

void Log(const char *event, int index = -1)
{
	FILE *file = fopen("buskers.log", "a");
	if (file) { fprintf(file, "%u performer=%d %s\n", CTimer::GetTimeInMilliseconds(), index, event); fclose(file); }
}

CPed *GetActor(int index)
{
	if (!CPools::GetPedPool() || performers[index].handle == -1) return nil;
	CPed *ped = CPools::GetPed(performers[index].handle);
	return ped && ped->GetModelIndex() == MI_BUSKER1 + performers[index].variant ? ped : nil;
}

void ReleaseModels()
{
	if (!pending) return;
	for (int i = 0; i < groupSize; i++) {
		int id = MI_BUSKER1 + variants[i];
		CStreaming::SetModelIsDeletable(id);
		CStreaming::SetModelTxdIsDeletable(id);
	}
	pending = false;
}

bool NearSafehouse(const CVector &position)
{
	// Save entrances and their courtyards remain protected even before the
	// main.scm has registered the corresponding garage (new game/loading).
	const CVector houses[] = { CVector(888.56f, -308.37f, 7.62f),
		CVector(103.0f, -478.5f, 14.93f), CVector(-666.75f, -1.75f, 17.86f) };
	for (const CVector &house : houses)
		if (SQR(position.x - house.x) + SQR(position.y - house.y) < SQR(70.0f)) return true;
	for (uint32 i = 0; i < CGarages::NumGarages && i < NUM_GARAGES; i++) {
		const CGarage &garage = CGarages::aGarages[i];
		if (garage.m_eGarageType != GARAGE_HIDEOUT_ONE && garage.m_eGarageType != GARAGE_HIDEOUT_TWO && garage.m_eGarageType != GARAGE_HIDEOUT_THREE) continue;
		if (position.x > garage.m_fX1 - 45 && position.x < garage.m_fX2 + 45 &&
		    position.y > garage.m_fY1 - 45 && position.y < garage.m_fY2 + 45) return true;
	}
	return false;
}

bool GroundPitch(CVector &point)
{
	if (NearSafehouse(point)) return false;
	CColPoint ground;
	CEntity *surface = nil;
	if (!CWorld::ProcessVerticalLine(point + CVector(0, 0, 3), point.z - 4,
	    ground, surface, true, false, false, false, true, false, nil) || ground.normal.z < 0.94f) return false;
	point.z = ground.point.z + 0.02f;
	for (int corner = 0; corner < 4; corner++) {
		CVector probe = point + CVector(corner & 1 ? 0.45f : -0.45f, corner & 2 ? 0.45f : -0.45f, 1);
		bool found;
		float z = CWorld::FindGroundZFor3DCoord(probe.x, probe.y, probe.z, &found);
		if (!found || Abs(z - point.z) > 0.25f) return false;
	}
	return !CWorld::TestSphereAgainstWorld(point + CVector(0, 0, 1), 0.6f, nil, true, true, true, true, true, false);
}

bool BackedByWall(const CVector &point, const CVector &facing)
{
	// Check both a seated and a standing performer's back. Buildings only:
	// a parked car, lamp post or another pedestrian is not a suitable backdrop.
	for (int height = 0; height < 2; height++) {
		CVector start = point + CVector(0, 0, height ? 1.4f : 0.5f);
		CColPoint hit;
		CEntity *wall = nil;
		if (!CWorld::ProcessLineOfSight(start, start - facing * 1.3f, hit, wall,
		    true, false, false, false, true, false) || Abs(hit.normal.z) > 0.15f ||
		    DotProduct(hit.normal, facing) < 0.95f ||
		    (hit.point - start).Magnitude() < 0.7f) return false;
	}
	return true;
}

bool FacesRoad(const CVector &point, const CVector &facing)
{
	float nearest = SQR(25.0f);
	const CPathNode *road = nil;
	for (int i = 0; i < ThePaths.m_numCarPathNodes; i++) {
		const CPathNode &node = ThePaths.m_pathNodes[i];
		if (Abs(node.pos.z - point.z) > 3.0f) continue;
		float distance = (node.pos - point).MagnitudeSqr();
		if (distance < nearest) { nearest = distance; road = &node; }
	}
	if (!road) return false;
	CVector offset = road->pos - point;
	float forward = DotProduct(offset, facing);
	return forward > 2.0f && forward > offset.Magnitude2D() * 0.5f;
}

bool FindGroup(bool manual, int wanted)
{
	struct Candidate { CVector centre, along, facing; float heading, distance; };
	std::vector<Candidate> candidates;
	CVector player = FindPlayerCentreOfWorld(CWorld::PlayerInFocus);
	float range = manual ? 160.0f : 95.0f;
	for (int id = ThePaths.m_numCarPathNodes; id < ThePaths.m_numPathNodes; id++) {
		const CPathNode &node = ThePaths.m_pathNodes[id];
		for (int link = node.firstLink; link < node.firstLink + node.numLinks; link++) {
			int end = ThePaths.ConnectedNode(link);
			if (end <= id || ThePaths.ConnectionCrossesRoad(link)) continue;
			CVector segment = ThePaths.m_pathNodes[end].pos - node.pos;
			float length = Sqrt(segment.x * segment.x + segment.y * segment.y);
			if (length < 7.0f) continue;
			float t = Clamp(((player.x-node.pos.x)*segment.x + (player.y-node.pos.y)*segment.y) / SQR(length), 3.5f / length, 1.0f - 3.5f / length);
			CVector along(segment.x / length, segment.y / length, 0);
			CVector sidewalk = node.pos + segment * t;
			// Reject distant links before doing any world collision queries.
			if ((sidewalk - player).MagnitudeSqr() > SQR(range + 5.0f)) continue;
			for (int side = -1; side <= 1; side += 2) {
				CVector behind(-along.y * side, along.x * side, 0);
				CVector start = sidewalk + CVector(0, 0, 1.0f);
				CColPoint hit;
				CEntity *wall = nil;
				if (!CWorld::ProcessLineOfSight(start, start + behind * 4.5f, hit, wall,
				    true, false, false, false, true, false) || Abs(hit.normal.z) > 0.15f) continue;
				CVector facing(hit.normal.x, hit.normal.y, 0);
				facing.Normalise();
				if (DotProduct(facing, -behind) < 0.85f) continue;
				CVector centre = hit.point + facing * 0.9f;
				centre.z = sidewalk.z;
				float distance = (centre-player).MagnitudeSqr();
				if (distance < SQR(manual ? 5.0f : 20.0f) || distance > SQR(range) || NearSafehouse(centre)) continue;
				if (!manual && distance < SQR(30.0f) && TheCamera.IsSphereVisible(centre, 5.0f)) continue;
				if (!FacesRoad(centre, facing)) continue;
				CVector wallAlong(facing.y, -facing.x, 0);
				candidates.push_back({centre, wallAlong, facing, facing.Heading(), distance});
			}
		}
	}
	std::sort(candidates.begin(), candidates.end(), [](const Candidate &a, const Candidate &b) { return a.distance < b.distance; });
	for (int count = wanted; count >= 2; count--) {
		for (const Candidate &candidate : candidates) {
			bool free = true;
			for (int i = 0; i < count; i++) {
				pitches[i] = candidate.centre + candidate.along * ((i - (count - 1) * 0.5f) * 1.9f);
				CColPoint obstruction;
				CEntity *entity = nil;
				if (!GroundPitch(pitches[i]) || !BackedByWall(pitches[i], candidate.facing) ||
				    (i && Abs(pitches[i].z - pitches[0].z) > 0.3f) ||
				    CWorld::ProcessLineOfSight(pitches[i] + CVector(0,0,0.8f),
				        pitches[i] + candidate.facing * 2.2f + CVector(0,0,0.8f),
				        obstruction, entity, true, true, true, true, true, false)) { free = false; break; }
			}
			if (!free) continue;
			groupSize = count;
			groupCentre = candidate.centre;
			groupHeading = candidate.heading;
			char message[192];
			snprintf(message, sizeof(message), "wall-backed band: count=%d centre=(%.2f,%.2f,%.2f) facing=(%.3f,%.3f)",
			    count, groupCentre.x, groupCentre.y, pitches[0].z, candidate.facing.x, candidate.facing.y);
			Log(message);
			int start = CGeneral::GetRandomNumberInRange(0, COUNT);
			for (int i = 0; i < count; i++) variants[i] = (start + i) % COUNT;
			return true;
		}
	}
	return false;
}

bool ReadPoses()
{
	int file = CFileMgr::OpenFile("DATA\\RE3BUSKERS_POSE.DAT", "r");
	if (!file) return false;
	char *line = CFileLoader::LoadLine(file);
	int version;
	bool valid = line && sscanf(line, "RE3BUSKER_POSES %d", &version) == 1 && version == 1;
	for (int i = 0; i < COUNT && valid; i++) {
		int id, count;
		line = CFileLoader::LoadLine(file);
		valid = line && sscanf(line, "PERFORMER %d %d %f", &id, &count, &originZ[i]) == 3 && id == i+1 && count == JOINTS;
		for (int j = 0; j < JOINTS && valid; j++) {
			float v[12]; int index;
			Pose &pose = poses[i][j];
			line = CFileLoader::LoadLine(file);
			valid = line && sscanf(line, "FRAME %d %d %23s %f %f %f %f %f %f %f %f %f %f %f %f", &index, &pose.parent, pose.name,
				&v[0],&v[1],&v[2],&v[3],&v[4],&v[5],&v[6],&v[7],&v[8],&v[9],&v[10],&v[11]) == 15 && index == j;
			if (!valid) break;
			pose.matrix.SetScale(1.0f);
			pose.matrix.GetRight() = CVector(v[0],v[1],v[2]);
			pose.matrix.GetForward() = CVector(v[3],v[4],v[5]);
			pose.matrix.GetUp() = CVector(v[6],v[7],v[8]);
			pose.matrix.GetPosition() = CVector(v[9],v[10],v[11]);
		}
	}
	CFileMgr::CloseFile(file);
	return valid;
}

void BuildLoop(int variant, RpClump *clump)
{
	if (loopBuilt[variant]) return;
	CAnimBlendHierarchy &loop = loops[variant];
	loop.numSequences = JOINTS - 1;
	loop.sequences = new CAnimBlendSequence[JOINTS - 1];
	strcpy(loop.name, "busker_performance");
	CMatrix world[JOINTS];
	world[0].SetUnity();
	for (int j = 1; j < JOINTS; j++)
		world[j] = world[poses[variant][j].parent] * poses[variant][j].matrix;
	const int frames = 33;
	const float duration = 0.8f;
	for (int joint = 1; joint < JOINTS; joint++) {
		Pose &pose = poses[variant][joint];
		CAnimBlendSequence &sequence = loop.sequences[joint-1];
		sequence.SetName(pose.name);
		sequence.SetNumFrames(frames, true);
		AnimBlendFrameData *frame = RpAnimBlendClumpFindFrame(clump, pose.name);
		CVector reset = frame ? CVector(frame->resetPos) : CVector(0,0,0);
		for (int k = 0; k < frames; k++) {
			float phase = k * TWOPI / (frames - 1);
			CMatrix matrix = pose.matrix;
			// Lift the free striking hand away from its contact pose. Rotating
			// every forearm about local Z made hands sweep sideways through drums.
			bool drumArm = variant == 2 && (joint == 13 || joint == 14);
			bool tambourineArm = variant == 1 && joint == 13;
			if (drumArm || tambourineArm) {
				int hand = joint == 13 ? 15 : 16;
				const CMatrix &base = world[joint];
				CVector up(base.GetRight().z, base.GetForward().z, base.GetUp().z);
				CVector lever = poses[variant][hand].matrix.GetPosition();
				CVector axis = CrossProduct(lever, up);
				if (axis.MagnitudeSqr() > 0.00001f) {
					axis.Normalise();
					float stroke = 0.5f - 0.5f * Cos(phase * 2 + (joint == 14 ? PI : 0));
					CQuaternion rotation;
					rotation.Set((RwV3d *)&axis, stroke * (drumArm ? 0.38f : 0.24f));
					RwMatrix rwDelta; RwMatrixSetIdentity(&rwDelta);
					rotation.Get(&rwDelta);
					CMatrix delta(&rwDelta, false);
					matrix = pose.matrix * delta;
				}
			}
			// Wind-instrument hands stay in contact with the instrument; sway
			// the torso and its children together instead of twisting wrists.
			if (joint == 6 && variant != 2) {
				CMatrix delta; delta.SetRotateZ(0.012f * Sin(phase));
				matrix = pose.matrix * delta;
			}
			KeyFrameTrans *key = (KeyFrameTrans*)sequence.GetKeyFrame(k);
			RwMatrix rw; RwMatrixSetIdentity(&rw);
			rw.right = matrix.GetRight(); rw.up = matrix.GetForward(); rw.at = matrix.GetUp();
			key->rotation.Set(rw);
			key->rotation.Normalise();
			// AnimBlend adds resetPos to every translated sequence.
			key->translation = pose.matrix.GetPosition() - reset;
			key->deltaTime = k == 0 ? 0.0f : duration / (frames - 1);
		}
	}
	loop.CalcTotalTime();
	loop.RemoveQuaternionFlips();
	loopBuilt[variant] = true;
}

void StartPerformance(int index, CPed *ped)
{
	int variant = performers[index].variant;
	BuildLoop(variant, ped->GetClump());
	RpAnimBlendClumpRemoveAllAssociations(ped->GetClump());
	for (int j = 1; j < JOINTS; j++) {
		AnimBlendFrameData *frame = RpAnimBlendClumpFindFrame(ped->GetClump(), poses[variant][j].name);
		if (!frame) continue;
		performers[index].frameFlags[j] = frame->flag;
		frame->flag &= ~(AnimBlendFrameData::VELOCITY_EXTRACTION | AnimBlendFrameData::VELOCITY_EXTRACTION_3D | AnimBlendFrameData::IGNORE_TRANSLATION | AnimBlendFrameData::IGNORE_ROTATION);
	}
	CAnimBlendAssociation *animation = new CAnimBlendAssociation;
	animation->Init(ped->GetClump(), &loops[variant]);
	animation->animId = ANIM_STD_IDLE;
	animation->flags = ASSOC_REPEAT | ASSOC_IDLE | ASSOC_NOWALK;
	animation->Start(0.0f);
	(*RPANIMBLENDCLUMPDATA(ped->GetClump()))->link.Prepend(&animation->link);
	ped->bIsLooking = false;
	ped->bIsRestoringLook = false;
	performers[index].playing = true;
	ped->SetPedState(PED_IDLE);
	ped->SetMoveState(PEDMOVE_STILL);
	ped->m_vecMoveSpeed.x = ped->m_vecMoveSpeed.y = 0;
	ped->m_moved = CVector2D(0,0);
	RpAnimBlendClumpUpdateAnimations(ped->GetClump(), 0.0f);
}

void EndPerformance(int index)
{
	CPed *ped = GetActor(index);
	if (!ped || !performers[index].playing) return;
	performers[index].playing = false;
	int variant = performers[index].variant;
	for (int j = 1; j < JOINTS; j++) {
		AnimBlendFrameData *frame = RpAnimBlendClumpFindFrame(ped->GetClump(), poses[variant][j].name);
		if (frame) frame->flag = performers[index].frameFlags[j];
	}
	CAnimBlendAssociation *animation = RpAnimBlendClumpGetAssociation(ped->GetClump(), ANIM_STD_IDLE);
	if (animation && animation->hierarchy == &loops[variant]) delete animation;
	// Leave knockdown/death/hit animations to the normal ped state machine.
	if (ped->GetPedState() == PED_IDLE)
		CAnimManager::BlendAnimation(ped->GetClump(), ASSOCGRP_STD, ANIM_STD_IDLE, 8);
}
#if defined(AUDIO_OAL)
// Own mono stream: bounded memory, positional sound, no pointers handed to
// the radio's worker thread (safe across saves, restarts and object deletion).
ALuint source;
ALuint buffers[4];
mpg123_handle *song;
long sampleRate;
int channels;
uint32 nextAudioAttempt;

bool FillAudioBuffer(ALuint buffer)
{
	int16 pcm[16384], mono[16384];
	size_t bytes = 0;
	int result = mpg123_read(song, (unsigned char *)pcm, sizeof(pcm), &bytes);
	if (!bytes && result == MPG123_DONE) {
		mpg123_seek(song, 0, SEEK_SET);
		result = mpg123_read(song, (unsigned char *)pcm, sizeof(pcm), &bytes);
	}
	if (result != MPG123_OK && result != MPG123_DONE && result != MPG123_NEW_FORMAT)
		return false;
	int count = int(bytes / (sizeof(int16) * channels));
	if (!count)
		return false;
	for (int i = 0; i < count; i++)
		mono[i] = channels == 1 ? pcm[i] : int16((int32(pcm[i * 2]) + pcm[i * 2 + 1]) / 2);
	alBufferData(buffer, AL_FORMAT_MONO16, mono, count * sizeof(int16), sampleRate);
	return true;
}

void StopSong()
{
	if (source) {
		alSourceStop(source);
		alSourcei(source, AL_BUFFER, 0);
		alDeleteSources(1, &source);
		alDeleteBuffers(4, buffers);
		source = 0;
	}
	if (song) {
		mpg123_close(song);
		mpg123_delete(song);
		song = nil;
	}
}

void StartSong()
{
	StopSong();
	// Resolve through the same packaged-asset overlay as the rest of the mod.
	char path[1024];
	const char *name = "audio\\re3beta\\buskers.mp3";
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	name = Re3ResourcePath(name, path, sizeof(path));
#endif
	song = mpg123_new(nil, nil);
	int encoding;
	if (!song || mpg123_open(song, name) != MPG123_OK ||
		mpg123_getformat(song, &sampleRate, &channels, &encoding) != MPG123_OK ||
		(channels != 1 && channels != 2)) {
		Log("music decoder could not open the packaged MP3");
		StopSong();
		return;
	}
	mpg123_format_none(song);
	mpg123_format(song, sampleRate, channels, MPG123_ENC_SIGNED_16);
	while (alGetError() != AL_NO_ERROR) {}
	alGenSources(1, &source);
	alGenBuffers(4, buffers);
	alSourcei(source, AL_SOURCE_RELATIVE, AL_TRUE);
	alSourcef(source, AL_ROLLOFF_FACTOR, 0.0f);
	alSourcef(source, AL_GAIN, 0.0f);
	for (int i = 0; i < 4; i++)
		if (FillAudioBuffer(buffers[i]))
			alSourceQueueBuffers(source, 1, &buffers[i]);
	alSourcePlay(source);
	ALint queued = 0;
	alGetSourcei(source, AL_BUFFERS_QUEUED, &queued);
	if (alGetError() != AL_NO_ERROR || !queued) {
		Log("music stream could not start; retrying in five seconds");
		StopSong();
		return;
	}
	Log("busker MP3 stream started");
}
#else
void StopSong() {}
void StartSong() {}
#endif

void UpdateAudio(bool paused)
{
	CPed *nearest = nil;
	float distanceSquared = SQR(65.0f);
	for (int i = 0; i < COUNT; i++) {
		CPed *ped = GetActor(i);
		if (!ped || !performers[i].playing || ped->DyingOrDead()) continue;
		float distance = (ped->GetPosition() - TheCamera.GetPosition()).MagnitudeSqr();
		if (distance < distanceSquared) { nearest = ped; distanceSquared = distance; }
	}
	if (!nearest) { StopSong(); audioAttempted = false; return; }
	if (!audioAttempted) { audioAttempted = true; StartSong(); }
#if defined(AUDIO_OAL)
	if (!song || !source) {
		if (CTimer::GetTimeInMilliseconds() >= nextAudioAttempt) {
			nextAudioAttempt = CTimer::GetTimeInMilliseconds() + 5000;
			StartSong();
		}
		return;
	}
	ALint state;
	alGetSourcei(source, AL_SOURCE_STATE, &state);
	if (paused) { if (state == AL_PLAYING) alSourcePause(source); return; }
	ALint processed;
	alGetSourcei(source, AL_BUFFERS_PROCESSED, &processed);
	while (processed-- > 0) {
		ALuint buffer;
		alSourceUnqueueBuffers(source, 1, &buffer);
		if (FillAudioBuffer(buffer)) alSourceQueueBuffers(source, 1, &buffer);
	}
	if (state != AL_PLAYING) alSourcePlay(source);
	CVector offset = nearest->GetPosition() - TheCamera.GetPosition();
	float distance = offset.Magnitude();
	// Full volume around the band; a smooth falloff only beyond 12 metres.
	float fade = Clamp((65.0f - distance) / (65.0f - 12.0f), 0.0f, 1.0f);
	fade = fade * fade * (3.0f - 2.0f * fade);
	alSourcef(source, AL_GAIN, fade * CMenuManager::m_PrefsSfxVolume / 128.0f);
	offset *= 1.0f / Max(distance, 1.0f);
	alSource3f(source, AL_POSITION, DotProduct(offset, TheCamera.GetRight()), DotProduct(offset, TheCamera.GetForward()), DotProduct(offset, TheCamera.GetUp()));
#endif
}

void StopBand(CEntity *threat)
{
	for (int i = 0; i < COUNT; i++) {
		CPed *ped = GetActor(i);
		if (!ped || !performers[i].playing) continue;
		EndPerformance(i);
		ped->bKindaStayInSamePlace = false;
		ped->bRespondsToThreats = true;
		ped->ClearObjective();
		if (!ped->DyingOrDead() && threat) ped->SetFlee(threat, 15000);
		else if (!ped->DyingOrDead()) ped->SetWanderPath(CGeneral::GetRandomNumberInRange(0,8));
	}
	interruptedAt = CTimer::GetTimeInMilliseconds();
	StopSong(); audioAttempted = false;
	Log("band interrupted; normal civilian damage and AI reactions restored");
}

void RequestGroup()
{
	for (int i = 0; i < groupSize; i++)
		CStreaming::RequestModel(MI_BUSKER1 + variants[i], STREAMFLAGS_DONT_REMOVE | STREAMFLAGS_PRIORITY);
	pending = true;
	requestTime = CTimer::GetTimeInMilliseconds();
}

int CreateGroup()
{
	if (!pending || CPools::GetPedPool()->GetNoOfFreeSpaces() < groupSize + 8) return 0;
	for (int i = 0; i < groupSize; i++) {
		if (!CStreaming::HasModelLoaded(MI_BUSKER1 + variants[i])) return 0;
		CVector point = pitches[i];
		CVector facing(-Sin(groupHeading), Cos(groupHeading), 0);
		if (!GroundPitch(point) || !BackedByWall(point, facing)) return 0;
	}
	for (int i = 0; i < groupSize; i++) {
		int variant = variants[i];
		CPed *ped = new CCivilianPed(PEDTYPE_CIVMALE, MI_BUSKER1 + variant);
		if (!ped || !ped->m_rwObject) {
			if (ped) delete ped;
			Reset(); // Never leave a solitary/half-created performance.
			return 0;
		}
		performers[i].variant = variant;
		ped->CharCreatedBy = RANDOM_CHAR;
		ped->SetPosition(pitches[i] + CVector(0,0,originZ[variant]));
		ped->SetHeading(groupHeading);
		ped->m_fRotationCur = ped->m_fRotationDest = groupHeading;
		ped->GetMatrix().UpdateRW(); ped->UpdateRwFrame();
		ped->bUsesCollision = true;
		ped->bStreamingDontDelete = true;
		ped->bRespondsToThreats = true;
		ped->bKindaStayInSamePlace = true;
		CWorld::Add(ped);
		performers[i].handle = CPools::GetPedRef(ped);
		StartPerformance(i, ped);
		Log("civilian NPC performing with joint animation and instrument", variant);
	}
	int count = groupSize;
	ReleaseModels();
	interruptedAt = 0;
	UpdateAudio(false);
	return count;
}
}

bool OwnsPed(CPed *ped)
{
	if (!ped || ped->GetModelIndex() < MI_BUSKER1 || ped->GetModelIndex() > MI_BUSKER4) return false;
	for (int i = 0; i < COUNT; i++) if (ped == GetActor(i)) return true;
	return false;
}

bool IsPerforming(CPed *ped)
{
	if (!OwnsPed(ped)) return false;
	for (int i = 0; i < COUNT; i++)
		if (ped == GetActor(i)) return performers[i].playing && ped->GetPedState() == PED_IDLE;
	return false;
}

void OnPedDamaged(CPed *ped, CEntity *attacker)
{
	if (OwnsPed(ped)) StopBand(attacker);
}

void OnPedDeleted(CPed *ped)
{
	for (int i = 0; i < COUNT; i++) {
		if (ped != GetActor(i)) continue;
		performers[i].handle = -1;
		performers[i].playing = false;
		return;
	}
}

void LoadModels()
{
	available = false;
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	if (!Re3FeatureEnabled(BETA_Buskers)) return;
#endif
	FILE *file = fopen("buskers.log", "w"); if (file) fclose(file);
	static_assert(MI_BUSKER1 == 85 && MI_BUSKER4 == 88, "Busker IDs must match the packaged IDE");
	const char *names[COUNT] = { "busker1", "busker2", "busker3", "busker4" };
	for (int i = 0; i < COUNT; i++) {
		CBaseModelInfo *model = CModelInfo::GetModelInfo(MI_BUSKER1 + i);
		if (!model || model->GetModelType() != MITYPE_PED || strcmp(model->GetModelName(), names[i]) != 0) { availabilityReason = "missing civilian busker model definitions"; Log(availabilityReason); return; }
	}
	available = ReadPoses();
	availabilityReason = available ? "NPC band system ready; poses and packaged MP3 enabled" : "missing or invalid busker joint poses";
	Log(availabilityReason);
	nextAttempt = 0;
}

void Reset()
{
	ReleaseModels();
	for (int i = 0; i < COUNT; i++) {
		CPed *ped = GetActor(i);
		performers[i].handle = -1;
		if (ped) delete ped; // Destructor removes world/pool refs and animation associations.
		performers[i] = Performer();
	}
	StopSong(); audioAttempted = false;
	groupSize = 0; interruptedAt = 0; lastTime = 0;
	nextAttempt = CTimer::GetTimeInMilliseconds() + 2000;
}

void Shutdown()
{
	Reset(); available = false;
	for (int i = 0; i < COUNT; i++) if (loopBuilt[i]) {
		loops[i].Shutdown(); loops[i].sequences = nil; loopBuilt[i] = false;
	}
}

int SpawnNearby()
{
	if (!available || !FindPlayerPed() || CReplay::IsPlayingBack() || CCutsceneMgr::IsCutsceneProcessing()) return 0;
	Reset();
	if (!FindGroup(true, COUNT)) { Log("manual group rejected: no safe wall-backed sidewalk facing a road outside safehouse areas"); return 0; }
	RequestGroup();
	CStreaming::LoadAllRequestedModels(false);
	int count = CreateGroup();
	if (!count) ReleaseModels();
	return count;
}

void Process()
{
	bool paused = CTimer::GetIsPaused() || FrontEndMenuManager.m_bMenuActive || CCutsceneMgr::IsCutsceneProcessing() || CReplay::IsPlayingBack();
	UpdateAudio(paused);
	if (paused || !available || !FindPlayerPed() || !CPools::GetPedPool()) return;
	uint32 now = CTimer::GetTimeInMilliseconds();
	if (now < lastTime) Reset();
	lastTime = now;
	int alive = 0, playing = 0;
	for (int i = 0; i < COUNT; i++) {
		CPed *ped = GetActor(i);
		if (!ped) continue;
		alive++;
		if (performers[i].playing) {
			playing++;
			if (ped->DyingOrDead() || ped->GetPedState() != PED_IDLE ||
			    (ped->GetPosition() - pitches[i]).Magnitude2D() > 1.0f) { StopBand(nil); break; }
			ped->m_vecMoveSpeed.x = ped->m_vecMoveSpeed.y = 0;
			ped->m_moved = CVector2D(0,0);
			ped->SetMoveState(PEDMOVE_STILL);
		}
	}
	if (alive) {
		float distance = (groupCentre - FindPlayerCentreOfWorld(CWorld::PlayerInFocus)).Magnitude2D();
		if ((distance > 115 && !TheCamera.IsSphereVisible(groupCentre, 6)) ||
		    (interruptedAt && now - interruptedAt > 45000 && distance > 60)) Reset();
		else if (playing == 1) StopBand(nil);
		return;
	}
	if (FindPlayerPed()->m_fHealth <= 0) return;
	if (pending) {
		bool loaded = true;
		for (int i = 0; i < groupSize; i++) loaded &= CStreaming::HasModelLoaded(MI_BUSKER1 + variants[i]);
		if (loaded) {
			if (!CreateGroup()) { ReleaseModels(); nextAttempt = now + 3000; }
		} else if (now - requestTime > 10000) { ReleaseModels(); nextAttempt = now + 5000; Log("NPC streaming timed out; retry scheduled"); }
		return;
	}
	if (int32(now - nextAttempt) < 0) return;
	nextAttempt = now + 4000;
	if (FindGroup(false, CGeneral::GetRandomNumberInRange(2,5))) RequestGroup();
}
}

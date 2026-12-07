#include "common.h"
#include <algorithm>
#include <vector>
#include "BetaBuskers.h"
#include "AnimBlendAssociation.h"
#include "AnimBlendClumpData.h"
#include "AnimBlendSequence.h"
#include "AnimBlendNode.h"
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
const int CLIP_FRAMES = 129;
const float CLIP_DURATION = 3.2f;
struct PerformanceKey { CQuaternion rotation; CVector translation; };
PerformanceKey clipKeys[COUNT][JOINTS][CLIP_FRAMES];
char clipNames[COUNT][JOINTS][24];
struct Pose { char name[24]; int parent; CMatrix matrix; };
struct Performer {
	int32 handle;
	int variant;
	bool playing;
	uint8 frameFlags[JOINTS];
	RpClump *clump;
	RwFrame *instrument;
	CMatrix previousInstrument, currentInstrument;
	bool instrumentStored;
	Performer() : handle(-1), variant(0), playing(false), clump(nil), instrument(nil), instrumentStored(false) { memset(frameFlags, 0, sizeof(frameFlags)); }
};
Performer performers[COUNT];
Pose poses[COUNT][JOINTS];
float originZ[COUNT];
CAnimBlendHierarchy loops[COUNT];
bool loopBuilt[COUNT], available, pending, audioAttempted;
int groupSize, variants[COUNT];
int audioVariant = -1;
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

bool FindSoloPitch(bool manual)
{
	struct Candidate { CVector centre, facing; float heading, distance; };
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
			if (length < 2.5f) continue;
			float t = Clamp(((player.x-node.pos.x)*segment.x + (player.y-node.pos.y)*segment.y) / SQR(length), 1.0f / length, 1.0f - 1.0f / length);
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
				candidates.push_back({centre, facing, facing.Heading(), distance});
			}
		}
	}
	std::sort(candidates.begin(), candidates.end(), [](const Candidate &a, const Candidate &b) { return a.distance < b.distance; });
	for (const Candidate &candidate : candidates) {
		pitches[0] = candidate.centre;
		CColPoint obstruction;
		CEntity *entity = nil;
		if (!GroundPitch(pitches[0]) || !BackedByWall(pitches[0], candidate.facing) ||
		    CWorld::ProcessLineOfSight(pitches[0] + CVector(0,0,0.8f),
		        pitches[0] + candidate.facing * 2.2f + CVector(0,0,0.8f),
		        obstruction, entity, true, true, true, true, true, false)) continue;
		groupSize = 1;
		groupCentre = candidate.centre;
		groupHeading = candidate.heading;
		variants[0] = CGeneral::GetRandomNumberInRange(0, COUNT);
		char message[192];
		snprintf(message, sizeof(message), "wall-backed solo musician: variant=%d centre=(%.2f,%.2f,%.2f)",
		    variants[0], groupCentre.x, groupCentre.y, pitches[0].z);
		Log(message);
		return true;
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

bool ReadAnimations()
{
	int file = CFileMgr::OpenFile("DATA\\RE3BUSKERS_ANIM.DAT", "r");
	if (!file) return false;
	char *line = CFileLoader::LoadLine(file);
	int version, count, tracks, frames; float duration;
	bool valid = line && sscanf(line, "RE3BUSKER_ANIMS %d %d %d %d %f", &version, &count, &tracks, &frames, &duration) == 5 &&
		version == 1 && count == COUNT && tracks == JOINTS && frames == CLIP_FRAMES && Abs(duration - CLIP_DURATION) < 0.0001f;
	for (int i = 0; i < COUNT && valid; i++) {
		int id; bool seen[JOINTS] = {};
		line = CFileLoader::LoadLine(file);
		valid = line && sscanf(line, "PERFORMER %d", &id) == 1 && id == i + 1;
		for (int track = 0; track < JOINTS && valid; track++) {
			line = CFileLoader::LoadLine(file);
			valid = line && sscanf(line, "TRACK %23s", clipNames[i][track]) == 1;
			if (valid && track == JOINTS - 1) valid = strcmp(clipNames[i][track], "re3busker_prop") == 0;
			else if (valid) {
				int joint;
				for (joint = 1; joint < JOINTS; joint++) if (strcmp(clipNames[i][track], poses[i][joint].name) == 0) break;
				valid = joint < JOINTS && !seen[joint];
				if (valid) seen[joint] = true;
			}
			for (int k = 0; k < CLIP_FRAMES && valid; k++) {
				PerformanceKey &key = clipKeys[i][track][k];
				CQuaternion &q = key.rotation; CVector &p = key.translation;
				line = CFileLoader::LoadLine(file);
				valid = line && sscanf(line, "KEY %f %f %f %f %f %f %f", &q.x, &q.y, &q.z, &q.w, &p.x, &p.y, &p.z) == 7 &&
					q.MagnitudeSqr() > 0.99f && q.MagnitudeSqr() < 1.01f && Abs(p.x) < 10 && Abs(p.y) < 10 && Abs(p.z) < 10;
				if (valid) {
					q.Normalise();
					if (k && DotProduct(clipKeys[i][track][k-1].rotation, q) < 0) q = -q;
				}
			}
		}
	}
	CFileMgr::CloseFile(file);
	if (valid) Log("Blender performance clips loaded: 4 x 129 keys, 3.2 seconds, independent instruments");
	return valid;
}

void BuildLoop(int variant, RpClump *clump)
{
	if (loopBuilt[variant]) return;
	CAnimBlendHierarchy &loop = loops[variant];
	loop.numSequences = JOINTS - 1;
	loop.sequences = new CAnimBlendSequence[JOINTS - 1];
	strcpy(loop.name, "busker_blender");
	for (int track = 0; track < JOINTS - 1; track++) {
		CAnimBlendSequence &sequence = loop.sequences[track];
		sequence.SetName(clipNames[variant][track]);
		sequence.SetNumFrames(CLIP_FRAMES, true);
		AnimBlendFrameData *frame = RpAnimBlendClumpFindFrame(clump, sequence.name);
		CVector reset = frame ? CVector(frame->resetPos) : CVector(0,0,0);
		for (int k = 0; k < CLIP_FRAMES; k++) {
			KeyFrameTrans *key = (KeyFrameTrans*)sequence.GetKeyFrame(k);
			key->rotation = clipKeys[variant][track][k].rotation;
			key->translation = clipKeys[variant][track][k].translation - reset;
			key->deltaTime = k ? CLIP_DURATION / (CLIP_FRAMES - 1) : 0.0f;
		}
	}
	loop.CalcTotalTime();
	loop.RemoveQuaternionFlips();
	loopBuilt[variant] = true;
}

struct InstrumentAtomicSearch { RwFrame *root; RpAtomic *atomic; int count; };
RpAtomic *FindInstrumentAtomic(RpAtomic *atomic, void *data)
{
	InstrumentAtomicSearch &search = *(InstrumentAtomicSearch*)data;
	if (RpAtomicGetFrame(atomic) == search.root) { search.atomic = atomic; search.count++; }
	return atomic;
}

bool StartPerformance(int index, CPed *ped)
{
	Performer &performer = performers[index];
	int variant = performer.variant;
	// This extra frame is deliberately created after CPed initialized AnimBlend.
	// Locomotion associations keep their original 16 traversal-indexed nodes.
	if ((*RPANIMBLENDCLUMPDATA(ped->GetClump()))->numFrames != JOINTS - 1) return false;
	InstrumentAtomicSearch search = { RpClumpGetFrame(ped->GetClump()), nil, 0 };
	RpClumpForAllAtomics(ped->GetClump(), FindInstrumentAtomic, &search);
	if (search.count != 1) { Log("missing independent instrument atomic", variant); return false; }
	performer.instrument = RwFrameCreate();
	if (!performer.instrument) return false;
	performer.clump = ped->GetClump();
	RwFrameAddChild(search.root, performer.instrument);
	RpAtomicSetFrame(search.atomic, performer.instrument);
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
	return true;
}

struct InstrumentVisibility { RwFrame *frame; bool visible; };
RpAtomic *SetInstrumentVisibilityCB(RpAtomic *atomic, void *data)
{
	InstrumentVisibility &setting = *(InstrumentVisibility*)data;
	if (RpAtomicGetFrame(atomic) == setting.frame) {
		uint32 flags = RpAtomicGetFlags(atomic);
		RpAtomicSetFlags(atomic, setting.visible ? flags | rpATOMICRENDER : flags & ~rpATOMICRENDER);
	}
	return atomic;
}

void SetInstrumentVisibility(RpClump *clump, RwFrame *frame, bool visible)
{
	if (!clump || !frame) return;
	InstrumentVisibility setting = { frame, visible };
	RpClumpForAllAtomics(clump, SetInstrumentVisibilityCB, &setting);
}

void EndPerformance(int index)
{
	CPed *ped = GetActor(index);
	if (!ped || !performers[index].playing) return;
	performers[index].playing = false;
	SetInstrumentVisibility(ped->GetClump(), performers[index].instrument, false);
	performers[index].clump = nil;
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

void StartSong(int variant)
{
	StopSong();
	// Resolve through the same packaged-asset overlay as the rest of the mod.
	char path[1024];
	const char *tracks[COUNT] = {
		"audio\\re3beta\\busker_flute.mp3", "audio\\re3beta\\busker_charango.mp3",
		"audio\\re3beta\\busker_bongos.mp3", "audio\\re3beta\\busker_sax.mp3"
	};
	if (variant < 0 || variant >= COUNT) return;
	const char *name = tracks[variant];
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
	Log("instrument-specific busker MP3 stream started", variant);
}
#else
void StopSong() {}
void StartSong(int) {}
#endif

void UpdateAudio(bool paused)
{
	CPed *nearest = nil;
	int nearestVariant = -1;
	float distanceSquared = SQR(65.0f);
	for (int i = 0; i < COUNT; i++) {
		CPed *ped = GetActor(i);
		if (!ped || !performers[i].playing || ped->DyingOrDead()) continue;
		float distance = (ped->GetPosition() - TheCamera.GetPosition()).MagnitudeSqr();
		if (distance < distanceSquared) { nearest = ped; nearestVariant = performers[i].variant; distanceSquared = distance; }
	}
	if (!nearest) { StopSong(); audioAttempted = false; audioVariant = -1; return; }
	if (!audioAttempted || audioVariant != nearestVariant) {
		audioAttempted = true;
		audioVariant = nearestVariant;
		StartSong(audioVariant);
	}
#if defined(AUDIO_OAL)
	if (!song || !source) {
		if (CTimer::GetTimeInMilliseconds() >= nextAudioAttempt) {
			nextAudioAttempt = CTimer::GetTimeInMilliseconds() + 5000;
			StartSong(audioVariant);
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
	// Full volume around the performer; a smooth falloff only beyond 12 metres.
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
	Log("solo performance interrupted; normal civilian damage and AI reactions restored");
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
			Reset(); // Remove a failed creation cleanly.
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
		if (!StartPerformance(i, ped)) { Reset(); return 0; }
		Log("civilian NPC performing with joint animation and instrument", variant);
	}
	int count = groupSize;
	ReleaseModels();
	interruptedAt = 0;
	UpdateAudio(false);
	return count;
}
}


// Hooks run alongside the body animation, including render interpolation.
void UpdateInstrument(RpClump *clump)
{
	for (int i = 0; i < COUNT; i++) {
		Performer &p = performers[i];
		if (!p.playing || p.clump != clump || !p.instrument) continue;
		CAnimBlendAssociation *animation = RpAnimBlendClumpGetAssociation(clump, ANIM_STD_IDLE);
		if (!animation || animation->hierarchy != &loops[p.variant]) return;
		CAnimBlendNode *node = animation->GetNode(0);
		if (!node->sequence || node->frameA < 0 || node->frameA >= CLIP_FRAMES || node->frameB < 0 || node->frameB >= CLIP_FRAMES) return;
		float dt = node->sequence->GetKeyFrame(node->frameA)->deltaTime;
		float t = dt > 0 ? Clamp((dt - node->remainingTime) / dt, 0.0f, 1.0f) : 0.0f;
		PerformanceKey &a = clipKeys[p.variant][JOINTS - 1][node->frameA];
		PerformanceKey &b = clipKeys[p.variant][JOINTS - 1][node->frameB];
		float theta = Acos(Clamp(DotProduct(a.rotation, b.rotation), -1.0f, 1.0f));
		CQuaternion q; q.Slerp(b.rotation, a.rotation, theta, theta > 0 ? 1.0f / Sin(theta) : 0.0f, t); q.Normalise();
		RwMatrix matrix; RwMatrixSetIdentity(&matrix); q.Get(&matrix);
		matrix.pos = b.translation + (a.translation - b.translation) * t;
		p.currentInstrument = CMatrix(&matrix, false);
		if (!p.instrumentStored) p.previousInstrument = p.currentInstrument;
		CMatrix attached(RwFrameGetMatrix(p.instrument)); attached = p.currentInstrument; attached.UpdateRW();
		return;
	}
}

void StoreInstrumentFrames(RpClump *clump)
{
	for (int i = 0; i < COUNT; i++) if (performers[i].playing && performers[i].clump == clump) {
		performers[i].previousInstrument = performers[i].currentInstrument;
		performers[i].instrumentStored = true;
		return;
	}
}

void InterpolateInstrument(RpClump *clump, float t)
{
	for (int i = 0; i < COUNT; i++) {
		Performer &p = performers[i];
		if (!p.playing || p.clump != clump || !p.instrument || !p.instrumentStored) continue;
		CMatrix drawn(RwFrameGetMatrix(p.instrument));
		drawn.Interpolate(p.previousInstrument, p.currentInstrument, t); drawn.UpdateRW();
		return;
	}
}

void RestoreInstrument(RpClump *clump)
{
	for (int i = 0; i < COUNT; i++) {
		Performer &p = performers[i];
		if (!p.playing || p.clump != clump || !p.instrument) continue;
		CMatrix attached(RwFrameGetMatrix(p.instrument)); attached = p.currentInstrument; attached.UpdateRW();
		return;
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

void RefreshInstrumentVisibility(CPed *ped)
{
	if (!ped || ped->GetModelIndex() < MI_BUSKER1 || ped->GetModelIndex() > MI_BUSKER4 || !ped->GetClump()) return;
	RwFrame *frame = RpClumpGetFrame(ped->GetClump());
	bool visible = false;
	for (int i = 0; i < COUNT; i++) {
		if (ped != GetActor(i)) continue;
		if (performers[i].instrument) frame = performers[i].instrument;
		CAnimBlendAssociation *animation = RpAnimBlendClumpGetAssociation(ped->GetClump(), ANIM_STD_IDLE);
		visible = performers[i].playing && ped->GetPedState() == PED_IDLE && !ped->DyingOrDead() &&
		          animation && animation->hierarchy == &loops[performers[i].variant];
		break;
	}
	// Untracked/non-performing busker models also keep their root-owned prop hidden.
	SetInstrumentVisibility(ped->GetClump(), frame, visible);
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
		performers[i].clump = nil; performers[i].instrument = nil;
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
	available = ReadPoses() && ReadAnimations();
	availabilityReason = available ? "Solo busker system ready; Blender clips and independent instruments enabled" : "missing or invalid busker poses/Blender clips";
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
	if (!FindSoloPitch(true)) { Log("manual solo rejected: no safe wall-backed sidewalk facing a road outside safehouse areas"); return 0; }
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
	int alive = 0;
	for (int i = 0; i < COUNT; i++) {
		CPed *ped = GetActor(i);
		if (!ped) continue;
		alive++;
		if (performers[i].playing) {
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
	if (FindSoloPitch(false)) RequestGroup();
}
}

#include "common.h"
#include "BetaDarkelStory.h"
#include "DarkelStoryState.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
#include <cstdio>
#include <cstring>
#include <vector>
#include "Re3Paths.h"
#include "BetaMultiplayer.h"
#include "Automobile.h"
#include "CivilianPed.h"
#include "CutsceneMgr.h"
#include "Camera.h"
#include "FileMgr.h"
#include "Frontend.h"
#include "Font.h"
#include "Hud.h"
#include "ModelInfo.h"
#include "ModelIndices.h"
#include "Object.h"
#include "Pad.h"
#include "PlayerPed.h"
#include "PlayerInfo.h"
#include "Pools.h"
#include "Population.h"
#include "Radar.h"
#include "Replay.h"
#include "Script.h"
#include "Streaming.h"
#include "Timer.h"
#include "World.h"
#include "main.h"
#ifdef AUDIO_OAL
#include <AL/al.h>
#endif

namespace BetaDarkelStory {
namespace {
using namespace DarkelStoryLogic;
State state;
bool legacyCampaign;
const int ACTOR=5403;
const CVector contact(1320.0f,-371.5f,15.0f),docks(1288.0f,-889.0f,14.0f),yard(1138.0f,-790.0f,14.0f),chinatown(946.0f,-588.0f,14.0f);
CPed *giver,*targets[20];
bool counted[20];
CAutomobile *van;
CObject *props[3];
int contactBlip=-1,jobBlip=-1,kills;
uint32 lastTime,requestTime,nextStart,ownedFlag;
char objective[192];
const int jobModels[]={ACTOR,MI_MRWHOOP,MI_UZI,7,30,31,49,59,60,61,65,5400,5401,5402};
bool acquiredModels[(sizeof(jobModels)/sizeof(jobModels[0]))];
struct Line {uint32 begin,end;wchar text[256];};
std::vector<Line> lines;
#ifdef AUDIO_OAL
ALuint voiceSource,voiceBuffer;
bool voicePaused;
#endif
void Help(const char *text) {wchar buffer[256];AsciiToUnicode(text,buffer);CHud::SetHelpMessage(buffer,true);}
void Objective(const char *text) {strncpy(objective,text,sizeof(objective)-1);objective[sizeof(objective)-1]=0;Help(text);}
void ClearBlip(int &id) {if(id!=-1)CRadar::ClearBlip(id);id=-1;}
void PointAt(const CVector &point) {ClearBlip(jobBlip);jobBlip=CRadar::SetCoordBlip(BLIP_COORD,point,5,BLIP_DISPLAY_BOTH);}
template<class T> void Destroy(T *&entity) {if(entity) {CWorld::Remove(entity);delete entity;entity=nil;}}
void Destroy(CPed *&ped) {if(ped) {CTheScripts::CleanUpThisPed(ped);CWorld::Remove(ped);delete ped;ped=nil;}}
void ReleaseModels() {
 for(unsigned i=0;i<(sizeof(jobModels)/sizeof(jobModels[0]));i++)if(acquiredModels[i]) {CStreaming::SetMissionDoesntRequireModel(jobModels[i]);acquiredModels[i]=false;}
}
CVector Ground(CVector p,float lift) {
 bool found=false;float z=CWorld::FindGroundZFor3DCoord(p.x,p.y,p.z+3.0f,&found);
 if(found)p.z=z;p.z+=lift;return p;
}
bool ReserveMission() {
 if(CTheScripts::OnAMissionFlag<8 || CTheScripts::OnAMissionFlag+4>(uint32)CTheScripts::GetSizeOfVariableSpace() || CTheScripts::IsPlayerOnAMission())return false;
 ownedFlag=CTheScripts::OnAMissionFlag;*CTheScripts::GetPointerToScriptVariable(ownedFlag)=1;return true;
}
void ReleaseMission() {
 if(ownedFlag>=8 && ownedFlag+4<=(uint32)CTheScripts::GetSizeOfVariableSpace() && *CTheScripts::GetPointerToScriptVariable(ownedFlag)==1)
  *CTheScripts::GetPointerToScriptVariable(ownedFlag)=0;
 ownedFlag=0;
}
void ClearActors() {
 for(auto &ped:targets)Destroy(ped);
 if(van && (van->pDriver || van->m_nNumPassengers)) {
  CVehicle *released=van;CTheScripts::CleanUpThisVehicle(released);van=nil;released->PruneReferences();
 } else Destroy(van);
 for(auto &prop:props)Destroy(prop);ReleaseModels();
 memset(counted,0,sizeof(counted));kills=0;ClearBlip(jobBlip);
}
void EndJob(bool passed,const char *reason) {
 if(CCutsceneMgr::HasLoaded() && IsScene(CCutsceneMgr::GetCutsceneName()))CCutsceneMgr::DeleteCutsceneData();
 StopSceneAudio();ClearActors();ReleaseMission();state.Cancel();
 if(giver) {giver->bIsVisible=true;giver->bUsesCollision=true;}
 if(passed) {
  CWorld::Players[CWorld::PlayerInFocus].m_nMoney+=state.completed==1?3000:6000;
  Objective(state.completed==1?"Darkel: Cold Reception passed. $3000. Return to Darkel.":"Darkel: Twenty Suits passed. $6000.");
 } else if(reason[0])Objective(reason);
 nextStart=CTimer::GetTimeInMilliseconds()+5000;
}
bool AssetsReady() {
 bool ready=true;
 for(unsigned i=0;i<(sizeof(jobModels)/sizeof(jobModels[0]));i++) {
  int id=jobModels[i];
  if(!CModelInfo::GetModelInfo(id))return false;
  if(!(CStreaming::ms_aInfoForModel[id].m_flags&STREAMFLAGS_SCRIPTOWNED))acquiredModels[i]=true;
  CStreaming::RequestModel(id,STREAMFLAGS_SCRIPTOWNED|STREAMFLAGS_PRIORITY);
  ready=ready&&CStreaming::HasModelLoaded(id);
 }
 return ready;
}
CPed *SpawnPed(int model,CVector position,bool hostile) {
 CPed *ped=new CCivilianPed(PEDTYPE_CIVMALE,model);if(!ped)return nil;
 ped->CharCreatedBy=MISSION_CHAR;CPopulation::ms_nTotalMissionPeds++;
 ped->bRespondsToThreats=false;ped->bAllowMedicsToReviveMe=false;
 ped->SetPosition(Ground(position,0.95f));ped->SetOrientation(0,0,PI);
 CWorld::Add(ped);
 if(hostile) {ped->GiveWeapon(WEAPONTYPE_COLT45,80);ped->SetCurrentWeapon(WEAPONTYPE_COLT45);ped->SetObjective(OBJECTIVE_KILL_CHAR_ON_FOOT,FindPlayerPed());}
 return ped;
}
void MakeProps() {
 for(int i=0;i<3;i++) {
  props[i]=new CObject(5400+i,false);if(!props[i])continue;
  props[i]->ObjectCreatedBy=MISSION_OBJECT;props[i]->bUsesCollision=false;props[i]->SetIsStatic(true);props[i]->bAffectedByGravity=false;
  props[i]->SetPosition(Ground(contact+CVector(-1.0f+i*0.7f,1.3f,0),0.15f));
  CWorld::Add(props[i]);props[i]->RegisterReference((CEntity**)&props[i]);
 }
}
void StartScene() {
 const char *name=state.mission==0?"dk01":"dk03";
 if(giver) {giver->bIsVisible=false;giver->bUsesCollision=false;}
 CCutsceneMgr::LoadCutsceneData(name);
 if(!CCutsceneMgr::HasLoaded()) {EndJob(false,"Darkel: cutscene assets could not be loaded.");return;}
 CCutsceneMgr::SetCutsceneOffset(contact);
 CCutsceneObject *darkel=CCutsceneMgr::CreateCutsceneObject(ACTOR);
 CCutsceneObject *player=CCutsceneMgr::CreateCutsceneObject(MI_PLAYER);
 CCutsceneMgr::SetCutsceneAnim("darkel",darkel);CCutsceneMgr::SetCutsceneAnim("player",player);
 MakeProps();CCutsceneMgr::ms_cutsceneLoadStatus=1;
 lastTime=CTimer::GetTimeInMilliseconds();
}
void BeginJob() {
 CCutsceneMgr::DeleteCutsceneData();for(auto &prop:props)Destroy(prop);
 if(giver) {giver->bIsVisible=true;giver->bUsesCollision=true;}
 if(state.mission==0) {
  van=new CAutomobile(MI_MRWHOOP,MISSION_VEHICLE);
  if(!van) {EndJob(false,"Darkel: no space for the ice cream van. Try again.");return;}
  van->SetPosition(Ground(docks,0.8f));van->SetOrientation(0,0,HALFPI);van->SetStatus(STATUS_ABANDONED);
  CWorld::Add(van);van->RegisterReference((CEntity**)&van);
  ClearBlip(jobBlip);jobBlip=CRadar::SetEntityBlip(BLIP_CAR,CPools::GetVehiclePool()->GetIndex(van),5,BLIP_DISPLAY_BOTH);
  Objective("Darkel: take the ice cream van from the docks.");
 } else {PointAt(chinatown);Objective("Darkel: get to Chinatown. The minute starts when you arrive.");}
}
bool SpawnTargets(bool hostile) {
 int count=hostile?20:8;const int crowdModels[]={7,30,31,49},suitModels[]={59,60,61,65};
 const int *models=hostile?suitModels:crowdModels;
 CVector centre=hostile?chinatown:yard;
 for(int i=0;i<count;i++) {
  CVector pos;bool clear=false;
  for(int attempt=0;attempt<12 && !clear;attempt++) {
   int cell=i+attempt*count;
   pos=centre+CVector((cell%9-4)*2.8f,(cell/9-2)*2.8f,0);
   bool found=false;float z=CWorld::FindGroundZFor3DCoord(pos.x,pos.y,pos.z+3.0f,&found);
   if(!found || Abs(z-centre.z)>4.0f)continue;
   pos.z=z;
   clear=!CWorld::TestSphereAgainstWorld(pos+CVector(0,0,0.95f),0.4f,nil,true,true,true,true,false,true);
  }
  if(!clear)return false;
  targets[i]=SpawnPed(models[i%4],pos,hostile);
  if(!targets[i])return false;
  targets[i]->RegisterReference((CEntity**)&targets[i]);
  if(!hostile)targets[i]->SetObjective(OBJECTIVE_GOTO_AREA_ON_FOOT,yard,1.7f);
 }
 return true;
}
bool StoryUnlocked() {
 // Maru89 starts DARK_PH only on JM6's successful return. That pager then
 // starts the original first Darkel contact loop. The completion global is
 // saved by SCM and keeps the unlock after that loop has terminated.
 if(CTheScripts::GetSizeOfVariableSpace()!=17924)return false;
 if(*CTheScripts::GetPointerToScriptVariable(0x4370)==1)return true;
 for(CRunningScript *script=CTheScripts::pActiveScripts;script;script=script->GetNext()) {
  if(!script->m_bIsMissionScript && script->m_nIp>=61182 && script->m_nIp<61351)return true;
 }
 return false;
}
void Idle() {
 if(!StoryUnlocked()) {ClearBlip(contactBlip);Destroy(giver);return;}
 if(state.completed>=2) {ClearBlip(contactBlip);Destroy(giver);CStreaming::SetModelIsDeletable(ACTOR);return;}
 if(contactBlip==-1)contactBlip=CRadar::SetCoordBlip(BLIP_COORD,contact,6,BLIP_DISPLAY_BOTH);
 CPlayerPed *player=FindPlayerPed();float distance=(player->GetPosition()-contact).MagnitudeSqr();
 if(distance>180.0f*180.0f) {Destroy(giver);CStreaming::SetModelIsDeletable(ACTOR);return;}
 CStreaming::RequestModel(ACTOR,STREAMFLAGS_DONT_REMOVE|STREAMFLAGS_PRIORITY);
 if(!giver && CStreaming::HasModelLoaded(ACTOR)) {
  giver=SpawnPed(ACTOR,contact,false);
  if(giver) {giver->RegisterReference((CEntity**)&giver);giver->bBulletProof=giver->bFireProof=giver->bExplosionProof=giver->bCollisionProof=giver->bMeleeProof=true;}
 }
 if(giver && !player->bInVehicle && distance<16 && CTimer::GetTimeInMilliseconds()>=nextStart && !CTheScripts::IsPlayerOnAMission()) {
  Help(state.completed==0?"Darkel: Cold Reception. Press Enter / Cross to accept.":"Darkel: Twenty Suits. Press Enter / Cross to accept.");
  if((CPad::GetPad(0)->GetEnterJustDown() || CPad::GetPad(0)->GetCrossJustDown()) && ReserveMission() && state.Begin()) {
   requestTime=lastTime=CTimer::GetTimeInMilliseconds();Objective("Darkel: preparing the job...");
  }
 }
}
}

bool IsScene(const char *name) {return name && (!strcmp(name,"dk01") || !strcmp(name,"dk03"));}
bool IsActive() {return state.phase!=DarkelStoryLogic::Idle;}
bool UseLegacyCampaign() {return legacyCampaign;}
void NewGame() {legacyCampaign=false;}
void PrepareLoad(const char *filename) {
 legacyCampaign=true;DarkelStoryLogic::Progress p={};FILE *f=fopen(filename,"rb");
 if(f) {if(fseek(f,-32,SEEK_END)==0 && fread(&p,sizeof(p),1,f)==1 && DarkelStoryLogic::Valid(p))legacyCampaign=p.version==1;fclose(f);}
}
void Reset() {EndJob(false,"");Destroy(giver);CStreaming::SetModelIsDeletable(ACTOR);ClearBlip(contactBlip);state=DarkelStoryLogic::State();objective[0]=0;nextStart=0;lines.clear();}
void Process() {
 if(!Re3FeatureEnabled(BETA_Darkel) || BetaMultiplayer::IsActive()) {if(IsActive() || giver || contactBlip!=-1)Reset();return;}
 CPlayerPed *player=FindPlayerPed();if(!player)return;
 uint32 now=CTimer::GetTimeInMilliseconds(),dt=lastTime?now-lastTime:0;lastTime=now;
 bool paused=CTimer::GetIsPaused() || FrontEndMenuManager.m_bMenuActive || CReplay::IsPlayingBack();
#ifdef AUDIO_OAL
 if(voiceSource) {
  ALint status=0;alGetSourcei(voiceSource,AL_SOURCE_STATE,&status);
  if(paused && status==AL_PLAYING) {alSourcePause(voiceSource);voicePaused=true;}
  else if(!paused && voicePaused) {alSourcePlay(voiceSource);voicePaused=false;}
 }
#endif
 if(paused)return;
 if(!IsActive()) {if(!CCutsceneMgr::IsCutsceneProcessing())Idle();return;}
 Facts f;f.alive=player->m_fHealth>0 && CWorld::Players[CWorld::PlayerInFocus].m_WBState==WBSTATE_PLAYING;
 if(state.phase==Loading) {
  f.assets=AssetsReady();
  if(now-requestTime>15000) {EndJob(false,"Darkel: required models are unavailable. Try again.");return;}
 }
 f.sceneFinished=state.phase==Intro && IsScene(CCutsceneMgr::GetCutsceneName()) && CCutsceneMgr::IsRunning() && CCutsceneMgr::HasCutsceneFinished();
 f.vanLost=!van || van->m_fHealth<=0;f.vanDestroyed=van && van->m_fHealth<=0;
 f.inVan=van && player->bInVehicle && player->m_pMyVehicle==van;
 f.atYard=van && (van->GetPosition()-yard).MagnitudeSqr()<100;
 f.stopped=van && van->m_vecMoveSpeed.MagnitudeSqr()<0.0025f;f.tune=van && van->m_bSirenOrAlarm;
 f.nearFight=(player->GetPosition()-chinatown).MagnitudeSqr()<35.0f*35.0f;
 f.leftFight=(player->GetPosition()-chinatown).MagnitudeSqr()>180.0f*180.0f;
 for(int i=0;i<20;i++)if(targets[i] && !counted[i] && targets[i]->DyingOrDead()) {counted[i]=true;kills++;}
 f.kills=kills;
 Phase before=state.phase;Effect effect=state.Tick(f,dt);
 if(before==VanPickup && state.phase==VanDelivery) {PointAt(yard);Objective("Darkel: take the van to the yard marked on the radar.");}
 switch(effect) {
 case PlayIntro:StartScene();break;
 case DarkelStoryLogic::BeginJob:BeginJob();break;
 case ArrivedYard:Objective("Darkel: stop here and play the ice cream tune for five seconds.");break;
 case SummonCrowd:
  if(!SpawnTargets(false)) {EndJob(false,"Darkel: the yard is too crowded. Try again.");break;}
  FindPlayerPed()->GiveWeapon(WEAPONTYPE_GRENADE,3);
  Objective("Darkel: leave the van and destroy it. Keep clear of the explosion.");break;
 case BeginFight:
  if(!SpawnTargets(true)) {EndJob(false,"Darkel: Chinatown is too crowded. Try again.");break;}
  player->GiveWeapon(WEAPONTYPE_UZI,500);player->SetCurrentWeapon(WEAPONTYPE_UZI);
  Objective("Darkel: eliminate the twenty men in suits within one minute.");break;
 case Passed:EndJob(true,"");break;
 case Failed:EndJob(false,"Darkel: job failed. Return to Darkel to retry.");break;
 default:break;
 }
}

bool LoadScene(const char *name) {
 if(!IsScene(name))return false;
 char relative[128],resolved[1024];
 for(const char *ext:{"ifp","dat"}) {
  snprintf(relative,sizeof(relative),"anim/beta-darkel/%s.%s",name,ext);
  FILE *f=fopen(Re3ResourcePath(relative,resolved,sizeof(resolved)),"rb");if(!f)return false;fclose(f);
 }
 lines.clear();snprintf(relative,sizeof(relative),"anim/beta-darkel/%s.lines",name);
 FILE *f=fopen(Re3ResourcePath(relative,resolved,sizeof(resolved)),"r");char text[768];
 while(f && fgets(text,sizeof(text),f)) {
  char *a=strchr(text,'|'),*b=a?strchr(a+1,'|'):nil;if(!a || !b)continue;
  *a++=0;*b++=0;b[strcspn(b,"\r\n")]=0;
  Line line={};line.begin=atoi(text);line.end=atoi(a);AsciiToUnicode(b,line.text);lines.push_back(line);
 }
 if(f)fclose(f);
 StopSceneAudio();snprintf(relative,sizeof(relative),"anim/beta-darkel/%s.wav",name);
#ifdef AUDIO_OAL
 f=fopen(Re3ResourcePath(relative,resolved,sizeof(resolved)),"rb");
 if(f) {
  char header[12];unsigned short format=0,channels=0,bits=0;unsigned rate=0;std::vector<unsigned char> samples;
  if(fread(header,1,12,f)==12 && !memcmp(header,"RIFF",4) && !memcmp(header+8,"WAVE",4)) {
   char id[4];uint32 size;
   while(fread(id,1,4,f)==4 && fread(&size,4,1,f)==1 && size<8*1024*1024) {
    std::vector<unsigned char> bytes(size);if(fread(bytes.data(),1,size,f)!=size)break;
    if(!memcmp(id,"fmt ",4) && size>=16) {memcpy(&format,bytes.data(),2);memcpy(&channels,bytes.data()+2,2);memcpy(&rate,bytes.data()+4,4);memcpy(&bits,bytes.data()+14,2);}
    if(!memcmp(id,"data",4))samples.swap(bytes);
    if(size&1)fseek(f,1,SEEK_CUR);
   }
   if(format==1 && bits==16 && (channels==1 || channels==2) && !samples.empty()) {
    alGenSources(1,&voiceSource);alGenBuffers(1,&voiceBuffer);
    alBufferData(voiceBuffer,channels==1?AL_FORMAT_MONO16:AL_FORMAT_STEREO16,samples.data(),(ALsizei)samples.size(),rate);
    alSourcei(voiceSource,AL_BUFFER,voiceBuffer);alSourcei(voiceSource,AL_SOURCE_RELATIVE,AL_TRUE);
    alSourcef(voiceSource,AL_ROLLOFF_FACTOR,0);alSourcef(voiceSource,AL_GAIN,CMenuManager::m_PrefsSfxVolume/128.0f);
   }
  }
  fclose(f);
 }
#endif
 return true;
}
void PlaySceneAudio() {
#ifdef AUDIO_OAL
 if(voiceSource) {voicePaused=false;alSourcePlay(voiceSource);}
#endif
}
void StopSceneAudio() {
#ifdef AUDIO_OAL
 if(voiceSource) {alSourceStop(voiceSource);alDeleteSources(1,&voiceSource);voiceSource=0;}
 if(voiceBuffer) {alDeleteBuffers(1,&voiceBuffer);voiceBuffer=0;}
 voicePaused=false;
#endif
}
void Draw() {
 if(CTimer::GetIsUserPaused() || FrontEndMenuManager.m_bMenuActive || CReplay::IsPlayingBack())return;
 const wchar *subtitle=nil;uint32 time=CCutsceneMgr::GetCutsceneTimeInMilleseconds();
 if(state.phase==Intro && CMenuManager::m_PrefsShowSubtitles)
  for(const auto &line:lines)if(time>=line.begin && time<line.end) {subtitle=line.text;break;}
 wchar message[256];
 if(!subtitle && state.phase==SuitsFight) {char text[96];snprintf(text,sizeof(text),"Darkel: %d / 20    %u seconds",kills,(state.remaining+999)/1000);AsciiToUnicode(text,message);subtitle=message;}
 if(!subtitle)return;
 CFont::SetBackgroundOff();CFont::SetPropOn();CFont::SetJustifyOff();CFont::SetRightJustifyOff();CFont::SetCentreOn();
 CFont::SetCentreSize(SCREEN_SCALE_X(560));CFont::SetFontStyle(FONT_LOCALE(FONT_BANK));CFont::SetScale(SCREEN_SCALE_X(0.5f),SCREEN_SCALE_Y(0.7f));
 CFont::SetColor(CRGBA(255,255,255,255));CFont::SetDropColor(CRGBA(0,0,0,255));CFont::SetDropShadowPosition(2);
 CFont::PrintString(SCREEN_WIDTH*0.5f,SCREEN_SCALE_Y(386),(wchar*)subtitle);CFont::DrawFonts();CFont::SetDropShadowPosition(0);CFont::SetCentreOff();
}
void WriteProgress(const char *filename) {
 DarkelStoryLogic::Progress p={{'R','3','D','K','S','T','R','Y'},legacyCampaign?1u:2u,state.completed};
 FILE *f=fopen(filename,"ab");if(f) {fwrite(&p,sizeof(p),1,f);fclose(f);}
}
void LoadProgress(const char *filename) {
 state.completed=0;DarkelStoryLogic::Progress p={};FILE *f=fopen(filename,"rb");
 if(f) {if(fseek(f,-32,SEEK_END)==0 && fread(&p,sizeof(p),1,f)==1 && DarkelStoryLogic::Valid(p))state.completed=p.completed;fclose(f);}
}
}
#else
namespace BetaDarkelStory {
void Process(){} void Draw(){} void Reset(){} void NewGame(){} void PrepareLoad(const char*){} bool UseLegacyCampaign(){return false;} bool IsActive(){return false;}
bool IsScene(const char*){return false;} bool LoadScene(const char*){return false;}
void PlaySceneAudio(){} void StopSceneAudio(){} void WriteProgress(const char*){} void LoadProgress(const char*){}
}
#endif

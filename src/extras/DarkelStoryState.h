#pragma once
#include <cstdint>

namespace DarkelStoryLogic {
enum Phase { Idle, Loading, Intro, VanPickup, VanDelivery, VanLure, VanDestroy, SuitsTravel, SuitsFight };
enum Effect { None, PlayIntro, BeginJob, ArrivedYard, SummonCrowd, BeginFight, Passed, Failed };
struct Facts {
 bool alive=true,assets=false,sceneFinished=false,vanLost=false,vanDestroyed=false,inVan=false,atYard=false,stopped=false,tune=false,nearFight=false,leftFight=false;
 int kills=0;
};
struct State {
 Phase phase=Idle;
 unsigned completed=0,mission=0;
 uint32_t elapsed=0,remaining=60000;
 bool Begin() {
  if(phase!=Idle || completed>=2)return false;
  mission=completed;phase=Loading;elapsed=0;remaining=60000;return true;
 }
 void Cancel() {phase=Idle;elapsed=0;}
 Effect Tick(const Facts &f,uint32_t dt) {
  if(phase==Idle)return None;
  if(!f.alive) {Cancel();return Failed;}
  switch(phase) {
  case Loading:if(f.assets) {phase=Intro;return PlayIntro;}break;
  case Intro:if(f.sceneFinished) {phase=mission==0?VanPickup:SuitsTravel;return BeginJob;}break;
  case VanPickup:
   if(f.vanLost) {Cancel();return Failed;}
   if(f.inVan) {phase=VanDelivery;return None;}break;
  case VanDelivery:
   if(f.vanLost) {Cancel();return Failed;}
   if(f.inVan && f.atYard && f.stopped) {phase=VanLure;elapsed=0;return ArrivedYard;}break;
  case VanLure:
   if(f.vanLost) {Cancel();return Failed;}
   if(!f.atYard) {phase=VanDelivery;elapsed=0;break;}
   if(f.inVan && f.stopped && f.tune)elapsed+=dt;
   if(elapsed>=5000) {phase=VanDestroy;return SummonCrowd;}break;
  case VanDestroy:
   if(f.vanDestroyed) {completed=1;Cancel();return Passed;}
   if(f.vanLost) {Cancel();return Failed;}break;
  case SuitsTravel:
   if(f.nearFight) {phase=SuitsFight;remaining=60000;return BeginFight;}break;
  case SuitsFight:
   if(f.kills>=20) {completed=2;Cancel();return Passed;}
   if(f.leftFight || dt>=remaining) {Cancel();return Failed;}
   remaining-=dt;break;
  default:break;
  }
  return None;
 }
};
struct Progress {char magic[8];uint32_t version,completed;};
inline bool Valid(const Progress &p) {
 static const char name[8]={'R','3','D','K','S','T','R','Y'};
 for(int i=0;i<8;i++)if(p.magic[i]!=name[i])return false;
 return (p.version==1 || p.version==2) && p.completed<=2;
}
}

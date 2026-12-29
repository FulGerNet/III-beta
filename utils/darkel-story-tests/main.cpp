#include "../../src/extras/DarkelStoryState.h"
#include <cstdio>
#include <cstdlib>
using namespace DarkelStoryLogic;
static void check(bool result) {if(!result)std::abort();}
static void intro(State &s) {Facts f;check(s.Begin());check(!s.Begin());check(s.Tick(f,0)==None);f.assets=true;check(s.Tick(f,0)==PlayIntro);f.sceneFinished=true;check(s.Tick(f,31000)==BeginJob);}
int main() {
 State s;Facts f;intro(s);check(s.phase==VanPickup);
 f.inVan=true;s.Tick(f,0);check(s.phase==VanDelivery);
 f.atYard=f.stopped=true;check(s.Tick(f,0)==ArrivedYard);
 f.tune=true;check(s.Tick(f,4999)==None);check(s.Tick(f,1)==SummonCrowd);
 f.vanLost=true;check(s.Tick(f,0)==Failed);check(s.completed==0);
 intro(s);f=Facts();f.inVan=true;s.Tick(f,0);f.atYard=f.stopped=true;s.Tick(f,0);f.tune=true;s.Tick(f,5000);
 f.vanLost=f.vanDestroyed=true;check(s.Tick(f,0)==Passed);check(s.completed==1);
 intro(s);check(s.phase==SuitsTravel);f=Facts();f.nearFight=true;check(s.Tick(f,0)==BeginFight);
 check(s.Tick(f,59999)==None);check(s.remaining==1);check(s.Tick(f,1)==Failed);check(s.completed==1);
 intro(s);s.Tick(f,0);f.kills=20;check(s.Tick(f,60000)==Passed);check(s.completed==2);check(!s.Begin());
 State dead;intro(dead);f=Facts();f.alive=false;check(dead.Tick(f,0)==Failed);
 Progress p={{'R','3','D','K','S','T','R','Y'},2,2};check(Valid(p));p.completed=3;check(!Valid(p));p.completed=1;p.version=99;check(!Valid(p));p.version=1;check(Valid(p));p.magic[0]=0;check(!Valid(p));
 puts("PASS: both Darkel jobs, retries, missing/destroyed vehicle, time limit, death and save validation");
}

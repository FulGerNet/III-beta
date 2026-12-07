#include "Shim.h"
#include <iostream>
int main(){
 // A three-metre sidewalk segment must fit one musician, without band spacing.
 assert(FindSoloPitch(true));assert(groupSize==1&&variants[0]==3);
 // Both manual creation and automatic streaming must request and create one ped.
 assert(SpawnNearby()==1);assert(activeActor&&performers[0].playing&&groupSize==1);
 int stopped=stopCalls;Process();assert(performers[0].playing&&stopCalls==stopped);
 Reset();nextAttempt=0;Process();assert(pending&&groupSize==1);
 Process();assert(!pending&&activeActor&&groupSize==1);
 stopped=stopCalls;Process();assert(performers[0].playing&&stopCalls==stopped);
 // A solo artist remains active when paused and still reacts to damage/death.
 paused=true;Process();assert(performers[0].playing);paused=false;
 actor.dead=true;Process();assert(!performers[0].playing&&stopCalls==stopped+1);
 assert(requestCalls==2&&createCalls==2);
 std::cout<<"PASS: manual and automatic solo spawn, persistent performance, pause and interruption.\n";
}

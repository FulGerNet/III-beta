#include "TrafficShim.h"
int main(){
 Check(BetaTraffic::Target(50,12,1,1)>BetaTraffic::Target(10,12,1,1));
 Check(BetaTraffic::Target(30,8,1,1)>BetaTraffic::Target(30,12,1,1));
 Check(BetaTraffic::Target(30,3,1,1)<BetaTraffic::Target(30,12,1,1));
 Check(!BetaTraffic::Target(0,12,1,1)&&!BetaTraffic::Target(30,12,0,1)&&!BetaTraffic::Target(30,12,1,0));
 Check(BetaTraffic::Target(500,8,100,100)==420);
 CCarCtrl::GenerateRandomCars();Check(CCarCtrl::attempts==16);
 CPools::cars.free=48;CCarCtrl::GenerateRandomCars();Check(CCarCtrl::attempts==16);
 CPools::cars.free=240;CPools::peds.free=96;CCarCtrl::GenerateRandomCars();Check(CCarCtrl::attempts==16);
 CPools::peds.free=240;CTheZones::density=0;CCarCtrl::GenerateRandomCars();Check(CCarCtrl::attempts==16);
 CTheZones::density=30;CCarCtrl::CarDensityMultiplier=0;CCarCtrl::GenerateRandomCars();Check(CCarCtrl::attempts==16);
 CCarCtrl::CarDensityMultiplier=1;CCutsceneMgr::running=true;CCarCtrl::GenerateRandomCars();Check(CCarCtrl::attempts==16);
 CCutsceneMgr::running=false;BetaTraffic::enabled=false;CCarCtrl::GenerateRandomCars();Check(CCarCtrl::attempts==17);
 puts("PASS: production traffic generation checks district/rush-hour demand, bounded attempts, mission suppression, pool reserves and original Off behavior.");
}

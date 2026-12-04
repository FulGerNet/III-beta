#include "PopulationShim.h"
int main(){
 pedOption=trafficOption=true;BetaPopulation::ApplyDensityPreferences();
 Check(CIniFile::CarNumberMultiplier==3.4f&&CIniFile::PedNumberMultiplier==3.4f&&saves==1);
 BetaPopulation::ApplyDensityPreferences();Check(saves==1);
 CIniFile::PedNumberMultiplier=.2f;BetaPopulation::ApplyDensityPreferences();Check(CIniFile::PedNumberMultiplier==3.4f&&saves==2);
 Check(!BetaPopulation::ReplaySafe());pedOption=trafficOption=false;
 CIniFile::CarNumberMultiplier=.7f;BetaPopulation::ApplyDensityPreferences();Check(CIniFile::CarNumberMultiplier==.7f&&saves==2);
 Check(BetaPopulation::ReplaySafe());CPools::peds.slots[700]=true;Check(!BetaPopulation::ReplaySafe());CPools::peds.slots[700]=false;
 CPools::cars.slots[255]=true;Check(!BetaPopulation::ReplaySafe());CPools::cars.slots[255]=false;
 CPools::peds.slots[255]=true;CPools::cars.slots[254]=true;Check(BetaPopulation::ReplaySafe());
 Check(BetaPopulation::Target(60,12,1)>BetaPopulation::Target(5,12,1));
 Check(!BetaPopulation::Target(0,12,1)&&!BetaPopulation::Target(30,12,0));
 Check(BetaPopulation::Target(60,3,1)<BetaPopulation::Target(60,12,1));
 pedOption=true;mapActive=true;Check(!BetaPopulation::Enabled());
 puts("PASS: production population helpers enforce and persist maximum sliders, preserve Off, vary crowd demand and guard replay index overflow.");
}

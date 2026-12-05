#include "Shim.h"
#include <iostream>
CPlayerPed *player;
void require(bool b,const char *s){if(!b)throw std::runtime_error(s);}
int main(){
 CWanted wanted;CAutomobile car;CPlayerPed ped;ped.m_pWanted=&wanted;ped.m_pMyVehicle=&car;car.pDriver=&ped;player=&ped;
 auto reset=[&](){BetaRoadCrimes::Reset();wanted={};DMAudio={};car.position={0,-1,0};car.m_vecMoveSpeed={0,.1f,0};CTimer::now+=20000;BetaRoadCrimes::Update(player);};
 auto step=[&](uint32 ms){CTimer::now+=ms;BetaRoadCrimes::Update(player);};
 reset(); car.position.y=1;step(20);
 require(wanted.level==1 && DMAudio.crimes.back()==CRIME_RUN_REDLIGHT,"red crossing must give one star and dispatch");
 require(DMAudio.levels.back()==1,"wanted level must update before dispatch");
 step(20);require(DMAudio.crimes.size()==1,"remaining past line cannot retrigger");
 reset();CTrafficLights::light1=0;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"green crossing");CTrafficLights::light1=2;
 reset();car.position.y=-.1f;step(20);require(DMAudio.crimes.empty(),"stopping before line");
 reset();car.position={30,1,0};step(20);require(DMAudio.crimes.empty(),"adjacent road");
 reset();car.position={0,1,10};step(20);require(DMAudio.crimes.empty(),"bridge above signal");
 reset();car.m_nWheelsOnGround=0;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"airborne crossing");car.m_nWheelsOnGround=4;
 reset();car.position.y=1;BetaRoadCrimes::Reset();step(20);car.position.y=-1;step(20);require(DMAudio.crimes.empty(),"opposite direction");
 reset();ThePaths.m_carPathLinks[0].trafficLightType=0x81;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"signal direction bit");car.position.y=-1;step(20);require(DMAudio.crimes.size()==1,"opposite controlled direction");ThePaths.m_carPathLinks[0].trafficLightType=1;
 reset();car.position.y=-10;car.m_vecMoveSpeed.y=79.0f/180;for(int i=0;i<5;i++)step(500);require(DMAudio.crimes.empty(),"legal speed");
 car.m_vecMoveSpeed.y=81.0f/180;for(int i=0;i<4;i++)step(500);require(DMAudio.crimes.empty(),"speed tolerance");step(500);
 require(DMAudio.crimes.size()==1 && DMAudio.crimes[0]==CRIME_SPEEDING && wanted.level==1,"sustained speeding");
 for(int i=0;i<20;i++)step(500);require(DMAudio.crimes.size()==1,"speeding cooldown");
 reset();CEntity object;object.kind=2;
 BetaRoadCrimes::Collision(&car,&object,50);BetaRoadCrimes::Collision(&car,&object,50);require(DMAudio.crimes.empty(),"scrape is one impact");
 step(800);BetaRoadCrimes::Collision(&car,&object,50);require(DMAudio.crimes.empty(),"two impacts");step(800);BetaRoadCrimes::Collision(&car,&object,50);
 require(DMAudio.crimes.size()==1 && DMAudio.crimes[0]==CRIME_RECKLESS_DRIVING,"three impacts");
 reset();for(int i=0;i<3;i++){step(800);BetaRoadCrimes::Collision(&car,&object,10);}require(DMAudio.crimes.empty(),"minor contact");
 reset();for(int i=0;i<3;i++){for(int j=0;j<12;j++)step(1000);BetaRoadCrimes::Collision(&car,&object,50);}require(DMAudio.crimes.empty(),"isolated impacts");
 reset();wanted.ignored=true;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"ignored player");
 reset();beta=false;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"Beta Off");beta=true;
 reset();replay=true;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"replay");replay=false;
 reset();disabled=true;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"script control");disabled=false;
 reset();multiplayer=true;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"map exploration");multiplayer=false;
 reset();car.position.y=200;step(20);require(DMAudio.crimes.empty(),"teleport");
 reset();roadsEnabled=false;car.position.y=1;step(20);require(DMAudio.crimes.empty(),"road crimes individually Off");roadsEnabled=true;
 CPlane plane;CPools::pool.slots={&plane};CWorld::Players[0].m_pPed=player;
 roadsEnabled=false;
 CVector rocket{14.9f,0,0};require(CPlane::TestRocketCollision(&rocket) && plane.m_bHasBeenHit,"Silent Airtrain 15m hit");
 require(!CPlane::TestRocketCollision(&rocket),"no duplicate plane explosion");
 plane.m_bHasBeenHit=false;rocket.x=15;require(!CPlane::TestRocketCollision(&rocket),"Airtrain radius boundary");
 beta=false;rocket.x=1;require(!CPlane::TestRocketCollision(&rocket),"Airtrain Beta Off");beta=true;
 airtrainEnabled=false;require(!CPlane::TestRocketCollision(&rocket),"Airtrain individually Off");airtrainEnabled=true;
 plane.model=MI_DEADDODO;rocket.x=24;require(CPlane::TestRocketCollision(&rocket),"Dodo existing collision preserved");
 std::cout<<"Production road-crime detection, wanted level and dispatch ordering passed.\n";
}

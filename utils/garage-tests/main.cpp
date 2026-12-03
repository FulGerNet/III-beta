#include "Shim.h"
int main()
{
 CEntity door1, door2;
 for (int map=0;map<5;map++) {
  BetaMultiplayer::map=map;
  for (auto &garage:CGarages::aGarages) {
   garage.m_eGarageType=GARAGE_CRUSHER;
   garage.m_pDoor1=&door1;
   garage.m_pDoor2=&door2;
  }
  CGarages::Init();
  if (CGarages::crusherCreations || CGarages::NumGarages || hGarages!=7) return 1;
  for (auto &garage:CGarages::aGarages)
   if (garage.m_eGarageType || garage.m_pDoor1 || garage.m_pDoor2) return 2;
 }
 BetaMultiplayer::map=-1;
 CGarages::Init();
 if (CGarages::crusherCreations!=1 || CGarages::NumGarages!=1) return 3;
 CGarage crusher;
 crusher.UpdateCrusherAngle();
 crusher.UpdateCrusherShake(1,2);
 crusher.m_pDoor1=&door1;
 crusher.UpdateCrusherAngle();
 crusher.UpdateCrusherShake(1,2);
 if (door1.frames) return 4;
 crusher.m_pDoor2=&door2;
 crusher.UpdateCrusherAngle();
 crusher.UpdateCrusherShake(1,2);
 if (door2.matrix.rotations!=1 || door2.frames!=2 || door1.frames!=1) return 5;
 if (door1.matrix.position.x || door1.matrix.position.y || door2.matrix.position.x || door2.matrix.position.y) return 6;
 puts("PASS: production garage initialization skips the crusher and clears stale doors in all five maps; normal initialization and present/missing crusher doors checked. No game launched.");
}

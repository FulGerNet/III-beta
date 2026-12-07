#include <cstdio>
struct Vec { float x=0,y=0; };
struct Building { Vec pos; Vec GetPosition() { return pos; } };
struct Camera { Vec GetPosition() { return {}; } } TheCamera;
constexpr float CRANE_UPDATE_RADIUS=300.0f;
struct Crane { Building *m_pCraneEntity=nullptr;bool m_bIsTop=false,m_bIsCrusher=false;int updates=0;void Update(){updates++;} };
struct CCranes { inline static int NumCranes;inline static Crane aCranes[8];static void UpdateCranes(); };
#include "ProductionCraneUpdate.inc"
int main() {
 Building near,far;far.pos.x=1000;
 CCranes::NumCranes=5;
 CCranes::aCranes[0].m_bIsTop=true; // Loaded missing building: prior crash.
 CCranes::aCranes[1].m_bIsCrusher=true;
 CCranes::aCranes[2].m_pCraneEntity=&near;
 CCranes::aCranes[2].m_bIsCrusher=true;
 CCranes::aCranes[3].m_pCraneEntity=&far;
 CCranes::aCranes[4].m_pCraneEntity=&far;CCranes::aCranes[4].m_bIsTop=true;
 CCranes::UpdateCranes();
 for(int i=0;i<5;i++)if(CCranes::aCranes[i].updates!=((i==2||i==4)?1:0))return 1;
 puts("PASS: missing saved crane buildings are skipped; valid crusher/top cranes update; distant cranes retain normal behavior.");
}

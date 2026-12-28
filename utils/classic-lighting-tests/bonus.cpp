#include <cstdio>
#include <cstdlib>
#include <string>
struct CVector {float x,y,z;CVector(float a,float b,float c):x(a),y(b),z(c){}CVector operator+(CVector v){return {x+v.x,y+v.y,z+v.z};}};
constexpr int BETA_PS2Hud=18;static bool enabled=true;static bool Re3FeatureEnabled(int){return enabled;}
static int messages;static CVector displayed(0,0,0);static std::string label;
struct CMoneyMessages {
 static void RegisterBetaCollision(CVector position,const char *text);
 static void RegisterOne(CVector p,const char *text,int r,int g,int b,float size,float opacity){
  if(r!=192||g!=96||b!=255||size!=.65f||opacity!=.85f)std::abort();messages++;displayed=p;label=text;
 }
};
#include "ProductionBonus.inc"
int main(){
 CMoneyMessages::RegisterBetaCollision({10,20,30},"$12");
 if(messages!=1||label!="$12"||displayed.z!=31)std::abort();
 enabled=false;CMoneyMessages::RegisterBetaCollision({10,20,30},"$40");if(messages!=1)std::abort();
 puts("PASS: production restored collision reward text is purple, uses the native award string, and follows the HUD package without awarding money twice.");
}

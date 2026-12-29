#include <cstdio>
#include <cstdlib>
#include <cstring>
using uint16=unsigned short;using uint8=unsigned char;
enum {MARKERTYPE_ARROW,MARKERTYPE_CYLINDER,BETA_Red3DArrow,BETA_PS2Hud};
bool enabled=true;
bool Re3FeatureEnabled(int){return enabled;}
struct CPlayerSkin{static bool beta;static bool IsBetaActive(){return beta;}};bool CPlayerSkin::beta=true;
struct CGeneral{static int faststricmp(const char *a,const char *b){return _stricmp(a,b);}};
#include "ProductionPresentation.inc"
void check(bool value){if(!value)std::abort();}
int main(){
 uint8 r=0,g=128,b=255;BetaMarkerColour(MARKERTYPE_CYLINDER,r,g,b);check(r==255&&g==0&&b==0);
 enabled=false;r=0;g=128;b=255;BetaMarkerColour(MARKERTYPE_CYLINDER,r,g,b);check(r==0&&g==128&&b==255);
 enabled=true;r=20;g=180;b=40;BetaMarkerColour(MARKERTYPE_CYLINDER,r,g,b);check(r==20&&g==180&&b==40);
 r=g=b=0;BetaMarkerColour(MARKERTYPE_ARROW,r,g,b);check(r==255&&g==0&&b==0);
 check(std::strcmp(SelectedCutscenePlayerModel("playerx"),"playerp")==0);
 check(std::strcmp(SelectedCutscenePlayerModel("PLAYERX"),"playerp")==0);
 check(std::strcmp(SelectedCutscenePlayerModel("eight"),"eight")==0);
 CPlayerSkin::beta=false;check(std::strcmp(SelectedCutscenePlayerModel("playerx"),"playerx")==0);
 puts("PASS: production mission cylinders turn red only under E3 HUD; other colors and Off preserved; intro PLAYERX resolves to beta playerp only for active Beta skin.");
}

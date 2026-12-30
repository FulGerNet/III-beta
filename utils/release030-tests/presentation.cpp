#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cassert>
#include <string>
using int32=int;using uint32=unsigned int;
#define nil nullptr
using uint16=unsigned short;using uint8=unsigned char;
enum {MARKERTYPE_ARROW,MARKERTYPE_CYLINDER,BETA_Red3DArrow,BETA_PS2Hud,BETA_Faces};
bool enabled=true;
bool Re3FeatureEnabled(int){return enabled;}
struct CPlayerSkin{static bool beta;static bool IsBetaActive(){return beta;}};bool CPlayerSkin::beta=true;
struct CGeneral{static int faststrcmp(const char *a,const char *b){return std::strcmp(a,b); }static int faststricmp(const char *a,const char *b){return _stricmp(a,b);}};
#include "ProductionPresentation.inc"
struct CBaseModelInfo {
 std::string name="unused",txd;
 const char *GetModelName(){return name.c_str();}
 void SetModelName(const char *v){name=v;}
 void ClearTexDictionary(){txd.clear();}
 void SetTexDictionary(const char *v){txd=v;}
};
CBaseModelInfo actor;
struct CModelInfo {
 static CBaseModelInfo *GetModelInfo(int){return &actor;}
 static CBaseModelInfo *GetModelInfo(const char *,void *){return nullptr;}
};
struct CTxdStore {
 struct Slot{void *texDict;};
 static int FindTxdSlot(const char *name){return std::strcmp(name,"betplay")==0||std::strcmp(name,"betrob")==0?1:-1;}
 static Slot *GetSlot(int){static Slot s{nullptr};return &s;}
 static void AddRef(int){}static void RemoveRefWithoutDelete(int){}
};
struct Directory {
 std::string requested;
 bool FindItem(const char *name,uint32 &pos,uint32 &size){requested=name;pos=42;size=7;return true;}
};
struct StreamInfo{void SetCdPosnAndSize(uint32,uint32){}};
struct CStreaming {
 static Directory *ms_pExtraObjectsDir;
 static StreamInfo ms_aInfoForModel[1];
 static void RequestModel(int,int){}static void RemoveModel(int){}
 static void RequestSpecialModel(int32,const char *,int32);
};
Directory directory;Directory *CStreaming::ms_pExtraObjectsDir=&directory;
StreamInfo CStreaming::ms_aInfoForModel[1];
#include "ProductionSpecialRequest.inc"
void check(bool value){if(!value)std::abort();}
int main(){
 uint8 r=0,g=128,b=255;BetaMarkerColour(MARKERTYPE_CYLINDER,r,g,b);check(r==255&&g==0&&b==0);
 enabled=false;r=0;g=128;b=255;BetaMarkerColour(MARKERTYPE_CYLINDER,r,g,b);check(r==0&&g==128&&b==255);
 enabled=true;r=20;g=180;b=40;BetaMarkerColour(MARKERTYPE_CYLINDER,r,g,b);check(r==20&&g==180&&b==40);
 r=g=b=0;BetaMarkerColour(MARKERTYPE_ARROW,r,g,b);check(r==255&&g==0&&b==0);
 check(std::strcmp(SelectedCutscenePlayerModel("playerx"),"betplay")==0);
 check(std::strcmp(SelectedCutscenePlayerModel("PLAYERX"),"betplay")==0);
 check(std::strcmp(SelectedCutscenePlayerModel("COLROB"),"betrob")==0);
 enabled=false;check(std::strcmp(SelectedCutscenePlayerModel("colrob"),"colrob")==0);enabled=true;
 check(std::strcmp(SelectedCutscenePlayerModel("eight"),"eight")==0);
 CPlayerSkin::beta=false;check(std::strcmp(SelectedCutscenePlayerModel("playerx"),"playerx")==0);
 CPlayerSkin::beta=true;
 CStreaming::RequestSpecialModel(0,"playerx",0);
 check(actor.name=="playerx" && actor.txd=="betplay" && directory.requested=="betplay");
 actor.name="unused";CStreaming::RequestSpecialModel(0,"colrob",0);
 check(actor.name=="colrob" && actor.txd=="betrob" && directory.requested=="betrob");
 CPlayerSkin::beta=false;actor.name="unused";
 CStreaming::RequestSpecialModel(0,"playerx",0);
 check(actor.name=="playerx" && actor.txd=="generic" && directory.requested=="playerx");
 puts("PASS: bank aliases preserve PLAYERX/COLROB script identity and package Off fallbacks; mission marker colors preserved.");
}

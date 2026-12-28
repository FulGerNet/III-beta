#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include "ClassicLighting.h"
#define nil nullptr
#define rwCOMBINEREPLACE 0
using int32=int;
template<class T>T Min(T a,T b){return a<b?a:b;}
struct CVector {float x=0,y=0,z=0;CVector(){}CVector(float a,float b,float c):x(a),y(b),z(c){}void Normalise(){float l=std::sqrt(x*x+y*y+z*z);if(l){x/=l;y/=l;z/=l;}}};
static CVector CrossProduct(CVector a,CVector b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
struct RwRGBAReal {float red=0,green=0,blue=0,alpha=1;};
struct RwMatrix {CVector at,right,up;};
struct RpWorld{};struct RpLight {RwRGBAReal color;};
static RpLight ambient,direct,*pAmbient=&ambient,*pDirect=&direct;
static void RpLightSetColor(RpLight *light,RwRGBAReal *color){light->color=*color;}
static void *RpLightGetFrame(RpLight*){return nullptr;}
static void RwFrameTransform(void*,RwMatrix*,int){}
static RwRGBAReal AmbientLightColourForFrame,AmbientLightColourForFrame_PedsCarsAndObjects,DirectionalLightColourForFrame;
struct CTimeCycle {
 inline static RwRGBAReal sourceAmbient{.2f,.24f,.28f,1},sourceDirect{.6f,.5f,.4f,1};
 inline static CVector m_VectorToSun[1]={{.1f,.2f,.9f}};inline static int m_CurrentStoredValue=0;
 inline static int skyTop[3]={12,180,240},fog=333;
 static float GetAmbientRed(){return sourceAmbient.red;}static float GetAmbientGreen(){return sourceAmbient.green;}static float GetAmbientBlue(){return sourceAmbient.blue;}
 static float GetDirectionalRed(){return sourceDirect.red;}static float GetDirectionalGreen(){return sourceDirect.green;}static float GetDirectionalBlue(){return sourceDirect.blue;}
};
struct CCoronas {inline static float LightsMult=1;};struct CWeather {inline static bool LightningFlash=false;};struct CCullZones {static bool CamNoRain(){return false;}};
struct CMenuManager {inline static int m_PrefsBrightness=224;};
constexpr int BETA_ClassicLighting=41;static bool enabled=true;static bool Re3FeatureEnabled(int){return enabled;}
#include "ProductionLights.inc"
static void check(bool result,const char *label){if(!result){fprintf(stderr,"FAIL: %s\n",label);exit(1);}}
static bool close(float a,float b){return std::fabs(a-b)<.00001f;}
int main(){
 SetLightsWithTimeOfDayColour(nullptr);
 check(close(ambient.color.red,.53f)&&close(direct.color.red,.27f),"daylight redistributes directional contrast into ambient fill");
 check(close(AmbientLightColourForFrame_PedsCarsAndObjects.red,.59f),"pedestrian and car lighting receives the same non-directional fill");
 auto first=ambient.color;for(int i=0;i<30;i++)SetLightsWithTimeOfDayColour(nullptr);
 check(!std::memcmp(&first,&ambient.color,sizeof(first)),"lighting does not accumulate across frames");
 check(close(CTimeCycle::sourceAmbient.red,.2f)&&CTimeCycle::skyTop[0]==12&&CTimeCycle::skyTop[1]==180&&CTimeCycle::fog==333,"timecycle inputs, sky and fog data are unchanged");
 enabled=false;SetLightsWithTimeOfDayColour(nullptr);
 check(close(ambient.color.red,.2f)&&close(direct.color.red,.6f),"Off restores normal frame lights without modifying preferences");
 enabled=true;CTimeCycle::sourceAmbient={.02f,.02f,.02f,1};CTimeCycle::sourceDirect={.04f,.04f,.04f,1};SetLightsWithTimeOfDayColour(nullptr);
 check(ambient.color.red<.05f&&direct.color.red<.02f,"night remains night rather than gaining a constant daytime floor");
 CWeather::LightningFlash=true;SetLightsWithTimeOfDayColour(nullptr);check(close(ambient.color.red,1.f),"weather lightning remains active");
 puts("PASS: production classic lighting flattens geometry contrast, preserves sky/weather inputs, does not accumulate and restores cleanly when Off.");
}

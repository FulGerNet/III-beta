#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include "PS2MenuLayout.h"
#define TRUE 1
#define FALSE 0
enum {rwRENDERSTATEZTESTENABLE,rwRENDERSTATEZWRITEENABLE,rwRENDERSTATEVERTEXALPHAENABLE,rwRENDERSTATESRCBLEND,rwRENDERSTATEDESTBLEND,rwBLENDSRCALPHA=6,rwBLENDINVSRCALPHA=7};
static int renderStates[5];
static void RwRenderStateSet(int state,void *value){renderStates[state]=(int)(std::intptr_t)value;}
using uint32=unsigned int;
#define ARRAY_SIZE(x) (sizeof(x)/sizeof((x)[0]))
#define MENU_X_LEFT_ALIGNED(x) ((x)*1.5f+30)
#define MENU_Y(y) ((y)*1.5f)
enum {MENUPAGE_NONE,MENUPAGE_STATS,MENUPAGE_NEW_GAME,MENUPAGE_BRIEFS,MENUPAGE_CONTROLLER_PC,MENUPAGE_SOUND_SETTINGS,MENUPAGE_DISPLAY_SETTINGS,MENUPAGE_LANGUAGE_SETTINGS,MENUPAGE_START_MENU,MENUPAGE_MAP,MENUPAGES=20,MENUPAGE_DISABLED=-1};
enum {MENUACTION_CFO_DYNAMIC=-1,MENUACTION_CHANGEMENU=2,MENUACTION_CHECKSAVE=3,MENUACTION_POPULATESLOTS_CHANGEMENU=4,FEOPTION_ACTION_FOCUSLOSS=6,SOUND_FRONTEND_MENU_NAVIGATION=1};
struct PS2MenuTab {const char *label;int page;bool needsGame;};
static const PS2MenuTab ps2Tabs[]={{"Stats",1,true},{"Load",2,false},{"Briefs",3,true},{"Controls",4,false},{"Audio",5,false},{"Display",6,false},{"Language",7,false}};
struct Dynamic {void(*buttonPressFunc)(int);};
struct Entry {int m_Action=MENUACTION_CHANGEMENU;Dynamic *m_CFODynamic=nullptr;};
struct Screen {int m_PreviousPage[2]={0,0};Entry m_aEntries[8];};
static Screen aScreens[MENUPAGES];
static bool ps2TabMouseDown;
static bool enabled=true;static bool UsePS2Menu(){return enabled;}
struct CPad {
 bool click=false,release=false,held=false,left=false,right=false,tab=false,shift=false;
 static CPad state;static CPad *GetPad(int){return &state;}
 bool GetLeftMouseJustDown(){return click;}bool GetLeftMouseJustUp(){return release;}bool GetLeftMouse(){return held;}bool GetLeftShoulder1JustDown(){return left;}bool GetRightShoulder1JustDown(){return right;}
 bool GetTabJustDown(){return tab;}bool GetShift(){return shift;}
 bool GetLeftJustDown(){return false;}bool GetRightJustDown(){return false;}bool GetDPadLeftJustDown(){return false;}bool GetDPadRightJustDown(){return false;}
};CPad CPad::state;
struct Audio {void PlayFrontEndSound(int,int){}};static Audio DMAudio;
struct CTimer {static int GetTimeInMillisecondsPauseMode(){return 123;}};
struct CMenuManager {
 bool m_bWaitingForNewKeyBind=false,m_bStartWaitingForKeyBind=false,m_bGameNotLoaded=false,m_bShowMouse=true;
 int m_nCurrScreen=8,m_nPrevScreen=0,m_nCurrOption=0,m_nScreenChangeDelayTimer=0,m_nMenuFadeAlpha=255;
 float m_nMousePosX=0,m_nMousePosY=0;int leaves=0;
 bool CheckHover(float x1,float x2,float y1,float y2){return m_nMousePosX>x1&&m_nMousePosX<x2&&m_nMousePosY>y1&&m_nMousePosY<y2;}
 void ThingsToDoBeforeGoingBack(){leaves++;}
 bool ProcessPS2Tabs();
};
#define SETUP_SCROLLING(screen)
#define ChangeScreen(screen,option,updateDelay,clearAlpha) do{m_nPrevScreen=m_nCurrScreen;m_nCurrScreen=screen;m_nCurrOption=option;if(updateDelay)m_nScreenChangeDelayTimer=CTimer::GetTimeInMillisecondsPauseMode();if(clearAlpha)m_nMenuFadeAlpha=0;}while(0)
#include "ProductionPS2Tabs.inc"
static void check(bool result,const char *label){if(!result){fprintf(stderr,"FAIL: %s\n",label);exit(1);}}
static int focusLoss;static void callback(int action){check(action==FEOPTION_ACTION_FOCUSLOSS,"tabs must not select the old option");focusLoss++;}
int main(){
 renderStates[0]=renderStates[1]=1;renderStates[2]=0;SetPS2OverlayState();
 check(renderStates[0]==0&&renderStates[1]==0&&renderStates[2]==1&&renderStates[3]==6&&renderStates[4]==7,"panel rendering restores transparency and disables depth after opaque 2D draws");
 CMenuManager menu;CPad &pad=CPad::state;
 menu.m_nMousePosX=MENU_X_LEFT_ALIGNED(30+4*580.0f/7+10);menu.m_nMousePosY=MENU_Y((BetaPS2Layout::TabTop+BetaPS2Layout::TabBottom)/2);pad.click=true;
 Dynamic dynamic{callback};aScreens[8].m_aEntries[0]={MENUACTION_CFO_DYNAMIC,&dynamic};
 check(menu.ProcessPS2Tabs()&&menu.m_nCurrScreen==MENUPAGE_SOUND_SETTINGS,"scaled mouse click opens the Audio tab and consumes the click");
 check(focusLoss==1&&menu.leaves==1,"tab changes honor pending option cleanup");
 pad.click=false;pad.release=true;check(menu.ProcessPS2Tabs(),"release of a tab click cannot activate a row on the new page");pad.release=false;pad.click=true;
 menu.m_nCurrScreen=MENUPAGE_NEW_GAME;menu.m_bGameNotLoaded=true;
 menu.m_nMousePosX=MENU_X_LEFT_ALIGNED(60);check(menu.ProcessPS2Tabs()&&menu.m_nCurrScreen==MENUPAGE_NEW_GAME,"main-menu Load tab consumes its click without activating the underlying row");
 pad.click=false;pad.left=true;check(menu.ProcessPS2Tabs()&&menu.m_nCurrScreen==MENUPAGE_LANGUAGE_SETTINGS,"previous tab skips unavailable Stats and wraps safely");
 pad.left=false;pad.right=true;check(menu.ProcessPS2Tabs()&&menu.m_nCurrScreen==MENUPAGE_NEW_GAME,"next tab skips Stats before game load");
 menu.m_bGameNotLoaded=false;check(menu.ProcessPS2Tabs()&&menu.m_nCurrScreen==MENUPAGE_BRIEFS,"Briefs becomes available during a game");
 menu.m_bWaitingForNewKeyBind=true;check(!menu.ProcessPS2Tabs(),"control assignment cannot trigger tab navigation");menu.m_bWaitingForNewKeyBind=false;
 aScreens[menu.m_nCurrScreen].m_PreviousPage[1]=MENUPAGE_DISABLED;check(!menu.ProcessPS2Tabs(),"non-interactive progress screens cannot be interrupted");
 menu.m_nCurrScreen=MENUPAGE_MAP;pad.right=true;pad.tab=false;menu.m_nMousePosY=0;
 check(!menu.ProcessPS2Tabs(),"map shoulder buttons stay available for zoom");pad.right=false;pad.tab=true;
 check(menu.ProcessPS2Tabs(),"map Tab still navigates the footer");pad.tab=false;
 enabled=false;check(!menu.ProcessPS2Tabs(),"theme Off preserves standard input behavior");
 puts("PASS: production PS2 tab navigation covers scaled mouse input, controller wrap, disabled pages, edit/progress guards, focus cleanup and theme Off.");
}

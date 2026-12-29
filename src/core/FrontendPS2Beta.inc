// Runtime PS2-inspired presentation using the existing PC frontend actions.
// Included after Frontend.cpp's layout and ChangeScreen helpers.
#include "PS2MenuLayout.h"
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
static CSprite2d ps2MenuSprites[10]; // seven illustrations, splash3, seamless panel, beta logo
static int ps2MenuTxd = -1;
static bool ps2TabMouseDown;
static bool UsePS2Menu() { return Re3FeatureEnabled(BETA_PS2Menu); }
// DrawRect/DrawFonts alter shared 2D state. Reassert it immediately before
// translucent sprites and font flushes rather than relying on entry state.
static void SetPS2OverlayState() {
 RwRenderStateSet(rwRENDERSTATEZTESTENABLE,(void*)FALSE);
 RwRenderStateSet(rwRENDERSTATEZWRITEENABLE,(void*)FALSE);
 RwRenderStateSet(rwRENDERSTATEVERTEXALPHAENABLE,(void*)TRUE);
 RwRenderStateSet(rwRENDERSTATESRCBLEND,(void*)rwBLENDSRCALPHA);
 RwRenderStateSet(rwRENDERSTATEDESTBLEND,(void*)rwBLENDINVSRCALPHA);
}
struct PS2MenuTab { const char *label; int page; bool needsGame; };
static const PS2MenuTab ps2Tabs[] = {
 {"FEB_STA",MENUPAGE_STATS,true}, {"FEB_SAV",MENUPAGE_NEW_GAME,false},
 {"FEB_BRI",MENUPAGE_BRIEFS,true}, {"FEB_CON",MENUPAGE_CONTROLLER_PC,false},
 {"FEB_AUD",MENUPAGE_SOUND_SETTINGS,false}, {"FEB_DIS",MENUPAGE_DISPLAY_SETTINGS,false},
 {"FEB_LAN",MENUPAGE_LANGUAGE_SETTINGS,false}
};
static int PS2VisibleCount(bool unloaded) {
 return unloaded ? 5 : 7;
}
static int PS2VisibleTab(int index, bool unloaded) {
 static const int mainTabs[]={1,3,4,5,6};
 return unloaded ? mainTabs[index] : index;
}
static int PS2TabForPage(int page, bool notLoaded) {
 for (int depth=0;depth<10 && page>MENUPAGE_NONE && page<MENUPAGES;depth++) {
  for (int i=0;i<ARRAY_SIZE(ps2Tabs);i++) if (ps2Tabs[i].page==page) return i;
  int parent=aScreens[page].m_PreviousPage[notLoaded?0:1];
  if (parent==page) break;
  page=parent;
 }
 return -1;
}
static void LoadPS2MenuTextures() {
 if (!UsePS2Menu() || ps2MenuTxd!=-1) return;
 CTxdStore::PushCurrentTxd();
 int slot=CTxdStore::AddTxdSlot("beta_ps2menu");
 if (CTxdStore::LoadTxd(slot,"MODELS/RE3BETA/PS2MENU.TXD")) {
  CTxdStore::AddRef(slot);CTxdStore::SetCurrentTxd(slot);ps2MenuTxd=slot;
  for (int i=0;i<10;i++) {
   char name[32];if(i<7) sprintf(name,"ps2art%d",i);else strcpy(name,i==7?"ps2bg":i==8?"ps2panel":"ps2logo");
   ps2MenuSprites[i].SetTexture(name);ps2MenuSprites[i].SetAddressing(rwTEXTUREADDRESSCLAMP);
  }
 } else CTxdStore::RemoveTxdSlot(slot);
 CTxdStore::PopCurrentTxd();
}
static void UnloadPS2MenuTextures() {
 if(ps2MenuTxd==-1)return;
 for(auto &sprite:ps2MenuSprites)sprite.Delete();
 CTxdStore::RemoveTxdSlot(ps2MenuTxd);ps2MenuTxd=-1;
}
bool CMenuManager::ProcessPS2Tabs() {
 if(!UsePS2Menu() || m_bWaitingForNewKeyBind || m_bStartWaitingForKeyBind ||
    (aScreens[m_nCurrScreen].m_PreviousPage[m_bGameNotLoaded?0:1]==MENUPAGE_DISABLED && m_nCurrScreen!=MENUPAGE_START_MENU))return false;
 CPad *pad=CPad::GetPad(0);int target=-1;
 int count=PS2VisibleCount(m_bGameNotLoaded);
 int hovered=BetaPS2Layout::TabAt(m_nMousePosX,m_nMousePosY,
  MENU_X_LEFT_ALIGNED(BetaPS2Layout::FooterLeft),MENU_X_LEFT_ALIGNED(BetaPS2Layout::FooterRight),
  MENU_Y(BetaPS2Layout::TabTop),MENU_Y(BetaPS2Layout::TabBottom),count);
 if(hovered>=0)hovered=PS2VisibleTab(hovered,m_bGameNotLoaded);
 // A tab owns its full click gesture, including release on the new page.
 // Otherwise the old row hover can activate a button underneath the tab.
 if(ps2TabMouseDown && pad->GetLeftMouseJustUp()) {ps2TabMouseDown=false;return true;}
 if(ps2TabMouseDown && !pad->GetLeftMouse() && !pad->GetLeftMouseJustDown())ps2TabMouseDown=false;
 if(hovered>=0 && pad->GetLeftMouseJustDown()) {
  ps2TabMouseDown=true;
  if(ps2Tabs[hovered].needsGame&&m_bGameNotLoaded)return true;
  target=hovered;
 }
 if(ps2TabMouseDown && target<0)return true;
 int direction=m_nCurrScreen==MENUPAGE_MAP?0:pad->GetLeftShoulder1JustDown()?-1:pad->GetRightShoulder1JustDown()?1:0;
 if(pad->GetTabJustDown())direction=pad->GetShift()?-1:1;
 int action=aScreens[m_nCurrScreen].m_aEntries[m_nCurrOption].m_Action;
 if(m_nCurrScreen!=MENUPAGE_MAP && !direction && (action==MENUACTION_CHANGEMENU || action==MENUACTION_CHECKSAVE || action==MENUACTION_POPULATESLOTS_CHANGEMENU))
  direction=(pad->GetLeftJustDown()||pad->GetDPadLeftJustDown())?-1:(pad->GetRightJustDown()||pad->GetDPadRightJustDown())?1:0;
 if(direction) {
  target=PS2TabForPage(m_nCurrScreen,m_bGameNotLoaded);
  if(target<0)target=direction>0?0:6;
  for(int n=0;n<7;n++) {
   target=(target+direction+7)%7;
   if(!(ps2Tabs[target].needsGame&&m_bGameNotLoaded))break;
  }
  m_bShowMouse=false;
 }
 if(target<0)return false;
 int page=ps2Tabs[target].page;
 if(page!=m_nCurrScreen) {
  ThingsToDoBeforeGoingBack();
  auto &option=aScreens[m_nCurrScreen].m_aEntries[m_nCurrOption];
  if(option.m_Action==MENUACTION_CFO_DYNAMIC && option.m_CFODynamic->buttonPressFunc)
   option.m_CFODynamic->buttonPressFunc(FEOPTION_ACTION_FOCUSLOSS);
  ChangeScreen(page,0,true,true);
  DMAudio.PlayFrontEndSound(SOUND_FRONTEND_MENU_NAVIGATION,0);
 }
 return true; // Consume clicks on the tabs; never activate a content row too.
}
void CMenuManager::DrawPS2Menu() {
 LoadPS2MenuTextures();
 CSprite2d::InitPerFrame();CFont::InitPerFrame();m_nMenuFadeAlpha=255;
 RwRenderStateSet(rwRENDERSTATEZTESTENABLE,(void*)FALSE);
 RwRenderStateSet(rwRENDERSTATEZWRITEENABLE,(void*)FALSE);
 RwRenderStateSet(rwRENDERSTATEVERTEXALPHAENABLE,(void*)TRUE);
 RwRenderStateSet(rwRENDERSTATESRCBLEND,(void*)rwBLENDSRCALPHA);
 RwRenderStateSet(rwRENDERSTATEDESTBLEND,(void*)rwBLENDINVSRCALPHA);
 RwRenderStateSet(rwRENDERSTATETEXTUREFILTER,(void*)rwFILTERLINEAR);
 CSprite2d::DrawRect(CRect(0,0,SCREEN_WIDTH,SCREEN_HEIGHT),CRGBA(0,0,0,255));
 SetPS2OverlayState();
 if(ps2MenuTxd!=-1)ps2MenuSprites[7].Draw(CRect(0,0,SCREEN_WIDTH,SCREEN_HEIGHT),CRGBA(60,60,60,255));
 auto rect=[](float x1,float y1,float x2,float y2){return CRect(MENU_X_LEFT_ALIGNED(x1),MENU_Y(y1),MENU_X_LEFT_ALIGNED(x2),MENU_Y(y2));};
 if(ps2MenuTxd!=-1)
  ps2MenuSprites[8].Draw(rect(BetaPS2Layout::Left,BetaPS2Layout::Top,BetaPS2Layout::Right,BetaPS2Layout::Bottom),CRGBA(255,255,255,220));
 int art=3;
 switch(m_nCurrScreen) {
 case MENUPAGE_NEW_GAME:case MENUPAGE_CHOOSE_LOAD_SLOT:case MENUPAGE_CHOOSE_DELETE_SLOT:case MENUPAGE_CHOOSE_SAVE_SLOT:art=3;break;
 case MENUPAGE_RE3BETA_MULTIPLAYER:case MENUPAGE_RE3BETA_MP_MAPS:art=6;break;
 case MENUPAGE_RE3BETA_MP_HOST:art=2;break;
 case MENUPAGE_RE3BETA_MP_FIND:art=1;break;
 case MENUPAGE_RE3BETA_MP_CONNECT:art=0;break;
 case MENUPAGE_RE3BETA_MP_PLAYER:art=4;break;
 default:
  if(PS2TabForPage(m_nCurrScreen,m_bGameNotLoaded)==3)art=5;
  else if(m_nCurrScreen==MENUPAGE_OPTIONS)art=4;
  break;
 }
 if(ps2MenuTxd!=-1)ps2MenuSprites[art].Draw(rect(BetaPS2Layout::Left+4,BetaPS2Layout::Top+4,BetaPS2Layout::Right-4,BetaPS2Layout::FooterTop),CRGBA(255,255,255,150));
 // The supplied Beta III logo belongs to the unloaded main menu only.
 if(m_bGameNotLoaded && m_nCurrScreen==MENUPAGE_START_MENU && ps2MenuTxd!=-1)
  ps2MenuSprites[9].Draw(rect(438,66,578,66+140.0f*877.0f/1128.0f),CRGBA(255,255,255,255));
 // Clip content and deferred font batches to the panel interior.
 IDirect3DDevice9 *menuDevice=rw::d3d::d3ddevice;
 DWORD oldScissorEnabled;RECT oldScissor;
 menuDevice->GetRenderState(D3DRS_SCISSORTESTENABLE,&oldScissorEnabled);
 menuDevice->GetScissorRect(&oldScissor);
 RECT contentClip={(LONG)MENU_X_LEFT_ALIGNED(BetaPS2Layout::Left+4),(LONG)MENU_Y(BetaPS2Layout::Top+4),
  (LONG)MENU_X_LEFT_ALIGNED(BetaPS2Layout::Right-4),(LONG)MENU_Y(BetaPS2Layout::FooterTop)};
 menuDevice->SetScissorRect(&contentClip);menuDevice->SetRenderState(D3DRS_SCISSORTESTENABLE,TRUE);
 if(m_nCurrScreen==MENUPAGE_SKIN_SELECT)DrawPlayerSetupScreen();
 else if(m_nCurrScreen==MENUPAGE_KEYBOARD_CONTROLS)DrawControllerSetupScreen();
 else Draw();
 SetPS2OverlayState();
 CFont::DrawFonts(); // Flush while clipping remains active.
 menuDevice->SetScissorRect(&oldScissor);menuDevice->SetRenderState(D3DRS_SCISSORTESTENABLE,oldScissorEnabled);
 CSprite2d::DrawRect(rect(BetaPS2Layout::FooterLeft,BetaPS2Layout::FooterTop,BetaPS2Layout::FooterRight,BetaPS2Layout::TabTop),CRGBA(255,190,20,255));
 CFont::SetBackgroundOff();CFont::SetPropOn();CFont::SetJustifyOff();CFont::SetCentreOff();CFont::SetRightJustifyOff();
 CFont::SetFontStyle(FONT_LOCALE(FONT_BANK));CFont::SetScale(MENU_X(0.28f),MENU_Y(0.48f));
 CFont::SetDropShadowPosition(0);CFont::SetWrapx(MENU_X_LEFT_ALIGNED(582));CFont::SetColor(CRGBA(0,0,0,255));
 wchar text[160];AsciiToUnicode(m_nCurrScreen==MENUPAGE_MAP?"Mouse / Left stick: MOVE":"~X~ / Enter: SELECT",text);
 CFont::PrintString(MENU_X_LEFT_ALIGNED(72),MENU_Y(369),text);
 AsciiToUnicode(m_nCurrScreen==MENUPAGE_MAP?"PgUp / PgDn / R1 / R2: ZOOM":m_bGameNotLoaded?"~T~ / Esc: BACK":"~T~ / Esc: BACK    Start: RESUME",text);
 CFont::PrintString(MENU_X_LEFT_ALIGNED(72),MENU_Y(383),text);
 AsciiToUnicode(m_nCurrScreen==MENUPAGE_MAP?"Right click: WAYPOINT   Esc: BACK   Tab: MENU":"L1 / R1 / Tab: MENU     Left / Right: VALUE",text);
 CFont::PrintString(MENU_X_LEFT_ALIGNED(72),MENU_Y(400),text);
 int active=PS2TabForPage(m_nCurrScreen,m_bGameNotLoaded);
 static const char *titles[]={"FEP_STA","FEP_SAV","FEP_BRI","FEP_CON","FEP_AUD","FEP_DIS","FEP_LAN"};
 CFont::SetFontStyle(FONT_LOCALE(FONT_HEADING));
 CFont::SetRightJustifyOn();CFont::SetScale(MENU_X(0.42f),MENU_Y(0.64f));
 CFont::SetRightJustifyWrap(MENU_X_LEFT_ALIGNED(300));
 wchar *title=TheText.Get(active>=0?titles[active]:aScreens[m_nCurrScreen].m_ScreenName);
 float titleWidth=CFont::GetStringWidth(title,true);
 if(titleWidth>MENU_X(200))CFont::SetScale(MENU_X(0.42f)*MENU_X(200)/titleWidth,MENU_Y(0.64f)*MENU_X(200)/titleWidth);
 CFont::PrintString(MENU_X_LEFT_ALIGNED(568),MENU_Y(367),title);
 CFont::SetRightJustifyOff();CFont::SetCentreOn();CFont::SetCentreSize(MENU_X(100));
 CFont::SetFontStyle(FONT_LOCALE(FONT_BANK));
 CFont::SetScale(MENU_X(0.27f),MENU_Y(0.5f));
 int count=PS2VisibleCount(m_bGameNotLoaded);
 float width=(BetaPS2Layout::FooterRight-BetaPS2Layout::FooterLeft)/count;
 for(int slot=0;slot<count;slot++) {
  int i=PS2VisibleTab(slot,m_bGameNotLoaded);
  float x=BetaPS2Layout::FooterLeft+slot*width;
  bool hovered=m_bShowMouse&&CheckHover(MENU_X_LEFT_ALIGNED(x),MENU_X_LEFT_ALIGNED(x+width),MENU_Y(BetaPS2Layout::TabTop),MENU_Y(BetaPS2Layout::TabBottom));
  CSprite2d::DrawRect(rect(x,BetaPS2Layout::TabTop,x+width-1,BetaPS2Layout::TabBottom),i==active?CRGBA(255,190,20,255):hovered?CRGBA(158,150,129,255):CRGBA(93,92,111,255));
  CFont::SetColor(ps2Tabs[i].needsGame&&m_bGameNotLoaded?CRGBA(50,50,62,255):CRGBA(0,0,0,255));
  CFont::SetScale(MENU_X(0.27f),MENU_Y(0.5f));
  float tabTextWidth=CFont::GetStringWidth(TheText.Get(ps2Tabs[i].label),true);
  if(tabTextWidth>MENU_X(width-8))CFont::SetScale(MENU_X(0.27f)*MENU_X(width-8)/tabTextWidth,MENU_Y(0.5f)*MENU_X(width-8)/tabTextWidth);
  CFont::SetCentreSize(MENU_X(width-4));
  CFont::PrintString(MENU_X_LEFT_ALIGNED(x+width/2),MENU_Y(BetaPS2Layout::TabTop+2),TheText.Get(ps2Tabs[i].label));
 }
 CFont::SetCentreOff();SetPS2OverlayState();CFont::DrawFonts();
 SetPS2OverlayState();
 if(m_bShowMouse)m_aMenuSprites[MENUSPRITE_MOUSE].Draw(CRect(m_nMousePosX,m_nMousePosY,m_nMousePosX+MENU_X(35),m_nMousePosY+MENU_Y(35)),CRGBA(255,255,255,255));
}
#else
static bool UsePS2Menu(){return false;}
#endif

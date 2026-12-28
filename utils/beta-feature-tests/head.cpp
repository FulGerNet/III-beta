#include "HeadShim.h"
int main(){
 RwFrame sourceFrame,parentFrame,retailFrame;
 RpAtomic source{&sourceFrame},original{&retailFrame};
 player.atomics={&source};retail.atomics={&original};parentFrame.matrix.marker=42;
 {
  CCutsceneHead head;head.m_pHeadNode=&parentFrame;head.CreateRwObject();
  Check(clones==1&&head.m_betaHead);head.Render();Check(betaRenders==1&&!retailRenders&&renderedMarker==42);
  head.DeleteRwObject();head.DeleteRwObject();Check(destroyed==1&&framesDestroyed==1&&!head.m_betaHead);
 }
 Check(destroyed==1);
 CPlayerSkin::beta=false;
 {CCutsceneHead head;head.m_pHeadNode=&parentFrame;head.CreateRwObject();Check(!head.m_betaHead);head.Render();Check(retailRenders==1);}
 CPlayerSkin::beta=true;CModelInfo::headModel.name="asukah";
 {CCutsceneHead head;head.m_pHeadNode=&parentFrame;head.CreateRwObject();Check(!head.m_betaHead);}
 CModelInfo::headModel.name="luigih";
 {CCutsceneHead head;head.m_pHeadNode=&parentFrame;head.CreateRwObject();Check(!head.m_betaHead);head.Render();}
 Check(clones==1);
 CModelInfo::headModel.name="playerh";player.atomics.clear();
 {CCutsceneHead head;head.m_pHeadNode=&parentFrame;head.CreateRwObject();Check(!head.m_betaHead);}
 Check(destroyed==clones&&framesDestroyed==clones);
 puts("PASS: production cutscene head creates Beta geometry only for active Beta/playerh, follows the body head matrix, preserves other skins/characters and releases clones exactly once.");
}

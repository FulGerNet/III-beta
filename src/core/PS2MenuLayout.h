#pragma once
// One logical canvas for rendering and hit testing, independent of resolution.
namespace BetaPS2Layout {
constexpr float Left=42.0f, Right=598.0f, Top=52.0f, Bottom=432.0f;
constexpr float FooterTop=362.0f, TabTop=418.0f, TabBottom=432.0f;
constexpr float FooterLeft=42.0f, FooterRight=598.0f;
constexpr int TabCount=7;
constexpr float TabWidth=(Right-Left)/TabCount;
inline int TabAt(float x,float y,float left,float right,float top,float bottom,int count=TabCount) {
 if(x<left || x>=right || y<top || y>=bottom || right<=left)return -1;
 int tab=int((x-left)/(right-left)*count);
 return tab>=0&&tab<count?tab:-1;
}
}

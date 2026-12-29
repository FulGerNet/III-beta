#pragma once
namespace SpriteProjection {
inline void Scale(float width,float height,float viewX,float viewY,float depth,float &x,float &y) {
 x=width/(2.0f*viewX*depth);
 y=height/(2.0f*viewY*depth);
}
}

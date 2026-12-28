#pragma once

// SkyGfx's PS2 material path clamps combined light before material modulation;
// librw already implements that order in default/skin/matfx_env shaders.
// This beta mood profile redistributes the existing sun contribution into
// diffuse fill, reducing contrast without touching the timecycle or sky pass.
namespace BetaClassicLighting {
inline void Flatten(float &ambient, float &actorAmbient, float &directional)
{
 const float fill=directional*0.55f;
 ambient=ambient+fill>1.0f?1.0f:ambient+fill;
 actorAmbient=actorAmbient+fill>1.0f?1.0f:actorAmbient+fill;
 directional*=0.45f;
}
}

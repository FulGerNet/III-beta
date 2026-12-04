#include "standardConstants.h"
float3 eye : register(c41);
float3 sunlight : register(c42);
struct VS_in { float4 Position : POSITION; float2 TexCoord : TEXCOORD0; };
struct VS_out {
 float4 Position : POSITION;
 float2 BaseUV : TEXCOORD0;
 float2 ReflectionUV : TEXCOORD1;
 float3 Factors : TEXCOORD2;
};
VS_out main(VS_in input) {
 VS_out output;
 output.Position = mul(combinedMat, input.Position);
 float3 vertex = mul(worldMat, input.Position).xyz;
 float3 view = normalize(eye - vertex);
 float3 halfLight = normalize(view + sunlight);
 output.BaseUV = input.TexCoord;
 output.ReflectionUV = .5 + float2(-view.x, view.y) * .48;
 output.Factors.x = pow(saturate(halfLight.z), 32);
 output.Factors.y = .04 + .65 * pow(1 - abs(view.z), 5);
 output.Factors.z = clamp((output.Position.w - fogEnd)*fogRange, fogDisable, 1);
 return output;
}

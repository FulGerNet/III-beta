// LDR cinematic resolve: highlight bloom, local sharpening and colour grading.
// It runs before HUD/menu composition and does not read a previous frame.
sampler2D scene : register(s0);
float4 texel : register(c10); // inverse backing raster size; visible UV extent
float4 weatherTint : register(c11);
float3 bright(float2 uv) {
 float3 c = tex2D(scene, clamp(uv, texel.xy * 0.5, texel.zw - texel.xy * 0.5)).rgb;
 return c * saturate((max(c.r, max(c.g, c.b)) - 0.70) / 0.30);
}
float4 main(float2 uv : TEXCOORD0) : COLOR0 {
 float3 c = tex2D(scene, uv).rgb;
 float3 neighbours = tex2D(scene, clamp(uv + float2(texel.x, 0), texel.xy*.5, texel.zw-texel.xy*.5)).rgb;
 neighbours += tex2D(scene, clamp(uv - float2(texel.x, 0), texel.xy*.5, texel.zw-texel.xy*.5)).rgb;
 neighbours += tex2D(scene, clamp(uv + float2(0, texel.y), texel.xy*.5, texel.zw-texel.xy*.5)).rgb;
 neighbours += tex2D(scene, clamp(uv - float2(0, texel.y), texel.xy*.5, texel.zw-texel.xy*.5)).rgb;
 c = max(0, c + (c - neighbours * .25) * .22);
 float2 d = texel.xy * 6;
 float3 bloom = bright(uv + d) + bright(uv - d);
 bloom += bright(uv + float2(d.x, -d.y)) + bright(uv + float2(-d.x, d.y));
 d *= 2.5;
 bloom += bright(uv + float2(d.x, 0)) + bright(uv - float2(d.x, 0));
 bloom += bright(uv + float2(0, d.y)) + bright(uv - float2(0, d.y));
 float luminance = dot(c, float3(.2126, .7152, .0722));
 c = lerp(luminance.xxx, c, 1.08);
 // A soft S curve retains black level and keeps bright skies from clipping.
 c = lerp(c, c*c*(3-2*c), .18);
 c *= lerp(float3(1,1,1), weatherTint.rgb * 2, .08 * weatherTint.a);
 c = 1 - (1 - saturate(c)) * (1 - saturate(bloom * .035));
 return float4(saturate(c), 1);
}

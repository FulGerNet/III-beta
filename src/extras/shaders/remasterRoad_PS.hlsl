sampler2D base : register(s0);
sampler2D environment : register(s1);
float4 wetness : register(c1);
float4 main(float2 uv : TEXCOORD0, float2 reflection : TEXCOORD1, float3 factors : TEXCOORD2) : COLOR0 {
 float3 asphalt = tex2D(base, uv).rgb;
 float mask = lerp(.35, .9, dot(asphalt, float3(.2126,.7152,.0722)));
 float3 reflected = tex2D(environment, reflection).rgb;
 float3 light = wetness.yzw * factors.x * (.025 + wetness.x * .22);
 float3 color = reflected * factors.y * wetness.x * .42 + light;
 return float4(color * mask * factors.z, 0);
}

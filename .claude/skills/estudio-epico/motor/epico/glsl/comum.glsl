#version 330
precision highp float;
uniform sampler2D uRuido; uniform float uT;
#define PI 3.14159265
float hs(float n){return fract(sin(n)*43758.5453);} float hs2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
vec2 hs22(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);}
float no(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);vec2 u=(i.xy+vec2(37.,17.)*i.z)+f.xy;vec2 r=textureLod(uRuido,(u+.5)/256.,0.).yx;return mix(r.x,r.y,f.z);}
float no2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return textureLod(uRuido,(i+f+.5)/256.,0.).x;}
float fbm(vec3 p){return no(p)*.5+no(p*2.03+7.)*.26+no(p*4.1+3.)*.14+no(p*8.3)*.1;}
float fbm2(vec2 p){return no2(p)*.5+no2(p*2.03+7.)*.26+no2(p*4.1+3.)*.14+no2(p*8.3)*.1;}
vec3 lin(vec3 c){return pow(max(c,0.),vec3(2.2));}
float lum(vec3 c){return dot(c,vec3(.25,.65,.1));}
mat2 gira(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}

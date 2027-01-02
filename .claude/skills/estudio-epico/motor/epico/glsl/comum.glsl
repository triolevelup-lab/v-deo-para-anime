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
mat2 gira(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
uniform float uVento;
vec3 vento(vec3 p,float f){float a=uT*1.5+p.x*.34+p.y*.21,r=.55+.45*sin(uT*.43+p.x*.05);return vec3(sin(a)*.6*r+sin(uT*3.3+p.x*1.3+p.z*.8)*.22+.35*r,cos(a*.8)*.35*r+sin(uT*2.9+p.y*1.7)*.16,-.12*r)*f*uVento;}
// cartão de folhas: devolve (recorte, tom, nervura)
vec3 folhas(vec2 u,float s){vec2 p=u*2.-1.;float m=0.,t=.5,nv=0.;for(int i=0;i<7;i++){float f=float(i),h=hs(f*7.1+s*13.7),a=f*.8976+h*.9+s*6.28;vec2 q=gira(a)*(p-vec2(.10,.06)*h);float L=.62+.36*h,x=q.x/L;if(x<.02||x>1.)continue;float w=.30*pow(sin(3.1416*pow(x,.72)),.8);if(abs(q.y)<w*L){m=1.;t=.35+.65*hs(f*3.3+s*5.);nv=smoothstep(.05,.0,abs(q.y));}}return vec3(m,t,nv);}
vec3 lin(vec3 c){return pow(max(c,0.),vec3(2.2));}
float lum(vec3 c){return dot(c,vec3(.25,.65,.1));}

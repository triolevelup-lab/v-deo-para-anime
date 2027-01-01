in vec2 u; out vec4 o; uniform sampler2D tC,tD; uniform mat4 uInv; uniform vec3 uCam; uniform vec4 uFoco; uniform float uAsp; // distância, abertura, máximo, proteção perto
float dd(vec2 q){vec4 h=uInv*vec4(vec3(q,texture(tD,q).r)*2.-1.,1.);return min(length(h.xyz/h.w-uCam),400.);}
float co(float d){return clamp(abs(d-uFoco.x)/d*uFoco.y-uFoco.w,0.,uFoco.z);}
void main(){float d=dd(u),c=co(d);vec3 s=texture(tC,u).rgb;float w=1.;float R=uFoco.z;float j=hs2(gl_FragCoord.xy)*6.28;for(int i=0;i<30;i++){float f=sqrt((float(i)+.5)/30.)*R,a=j+float(i)*2.39996;vec2 q=u+vec2(cos(a)*uAsp,sin(a))*f;float dq=dd(q),cq=co(dq);if(dq>d)cq=min(cq,c*1.2);float m=smoothstep(f-.0012,f+.0012,cq);vec3 k=texture(tC,q).rgb;float b=1.+min(lum(k),6.)*.5;s+=k*m*b;w+=m*b;}o=vec4(s/w,1.);}

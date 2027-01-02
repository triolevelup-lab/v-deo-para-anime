in vec2 u; out vec4 o; uniform sampler2D tC,tB0,tB1,tB2,tB3; uniform vec2 uRes; uniform vec4 uCor1,uCor2; uniform vec3 uTomS,uTomL; uniform float uTransp,uQuadro; // (exposição,contraste,saturação,vinheta) (brilho,0,grão,aberração)
vec3 pega(vec2 q){return textureLod(tC,q,0.).rgb;}
vec3 tom(vec3 x){x=max(x,0.);float m=max(x.r,max(x.g,x.b));float k=m>.72?.72+(1.-exp(-(m-.72)/.55))*.28:m;vec3 c=x*(k/max(m,1e-4));return mix(c,vec3(k),smoothstep(1.2,7.,m)*.85);}
void main(){vec4 z=textureLod(tC,u,0.);vec3 c;
 if(uTransp>0.)c=z.rgb/max(z.a,1e-3);
 else{vec2 q=(u-.5)*dot(u-.5,u-.5)*uCor2.w;c=vec3(pega(u-q).r,z.g,pega(u+q).b);c+=(textureLod(tB0,u,0.).rgb*.5+textureLod(tB1,u,0.).rgb*.6+textureLod(tB2,u,0.).rgb*.7+textureLod(tB3,u,0.).rgb*.8)*uCor2.x*.5;}
 c*=uCor1.x;c=tom(c);c=pow(c,vec3(1./2.2));
 float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,uCor1.z);c=mix(c*mix(vec3(1.),uTomS,.9*(1.-smoothstep(0.,.55,l))),c*uTomL,smoothstep(.45,1.,l));c=mix(vec3(.45),c,uCor1.y);
 if(uTransp<=0.){vec2 e=(u-.5)*vec2(1.,1.15);c*=1.-uCor1.w*smoothstep(.25,1.15,dot(e,e)*2.1);c+=(hs2(gl_FragCoord.xy+uQuadro*1.7)-.5)*uCor2.z;}
 o=vec4(clamp(c,0.,1.),uTransp>0.?z.a:1.);}

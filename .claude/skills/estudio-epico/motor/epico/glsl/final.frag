in vec2 u; out vec4 o; uniform sampler2D tC,tB0,tB1,tB2,tB3,tR; uniform vec2 uRes; uniform vec4 uCor1,uCor2; // (exposição,contraste,saturação,vinheta) (bloom,raios,grão,aberração)
uniform vec3 uTomS,uTomL; uniform vec4 uAcao; // (linhas, modo impacto, clarão, zoom borrado)
uniform vec2 uCentro; uniform float uQuadro,uPreto;
vec3 pega(vec2 q){return texture(tC,q).rgb;}
vec3 tom(vec3 x){x=max(x,0.);float m=max(x.r,max(x.g,x.b));vec3 h=x/(1.+.0);float k=m>.72?.72+(1.-exp(-(m-.72)/.55))*.28:m;vec3 c=x*(k/max(m,1e-4));return mix(c,vec3(k),smoothstep(1.2,7.,m)*.85);}
void main(){vec2 d=u-uCentro;vec3 c;
 if(uAcao.w>0.){c=vec3(0.);float j=hs2(gl_FragCoord.xy);for(int i=0;i<12;i++)c+=pega(uCentro+d*(1.-uAcao.w*(float(i)+j)/12.));c/=12.;}
 else if(uCor2.w>0.){vec2 q=(u-.5)*dot(u-.5,u-.5)*uCor2.w;c=vec3(pega(u-q).r,pega(u).g,pega(u+q).b);}
 else c=pega(u);
 c+=(texture(tB0,u).rgb*.5+texture(tB1,u).rgb*.6+texture(tB2,u).rgb*.7+texture(tB3,u).rgb*.8)*uCor2.x*.5+texture(tR,u).rgb*uCor2.y;
 c*=uCor1.x;c=tom(c);c=pow(c,vec3(1./2.2));
 float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,uCor1.z);c=mix(c*mix(vec3(1.),uTomS,.9*(1.-smoothstep(0.,.55,l))),c*uTomL,smoothstep(.45,1.,l));c=mix(vec3(.45),c,uCor1.y);
 vec2 e=(u-.5)*vec2(1.,1.15);c*=1.-uCor1.w*smoothstep(.25,1.15,dot(e,e)*2.1);
 // linhas de ação desenhadas
 if(uAcao.x>0.){vec2 q=d*vec2(uRes.x/uRes.y,1.);float a=atan(q.y,q.x),r=length(q);float f=floor(uQuadro/2.);float n=0.;for(int i=0;i<3;i++){float k=70.+float(i)*53.;float s=(a+PI)/6.28318*k;float h=hs(floor(s)+f*13.+float(i)*71.);float w=abs(fract(s)-.5);n=max(n,step(.72,h)*smoothstep(.5*h,.0,w)*smoothstep(.22+.3*hs(floor(s)*3.1+f),.75,r));}c=mix(c,vec3(1.),n*uAcao.x);}
 int m=int(uAcao.y+.5);if(m>0){float g=dot(c,vec3(.3,.59,.11));float t=.4+.16*(no2(u*vec2(90.,140.)+uQuadro*7.)-.5);float k=smoothstep(t-.03,t+.03,g);if(m==1)c=vec3(k);else if(m==2)c=vec3(1.-k);else if(m==3)c=mix(vec3(.02,.0,.05),mix(uTomL*vec3(1.,.15,.1),vec3(1.),smoothstep(.55,.6,g)),k);else c=mix(vec3(1.),vec3(.05),smoothstep(.10,.04,g));}
 c=mix(c,vec3(1.),clamp(uAcao.z,0.,1.));c*=1.-uPreto;
 c+=(hs2(gl_FragCoord.xy+uQuadro*1.7)-.5)*uCor2.z;o=vec4(clamp(c,0.,1.),1.);}

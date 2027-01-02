uniform vec3 uSol,uSolCor,uZen,uHor,uChaoCeu,uNuvemL,uNuvemS,uNebA,uNebB; uniform vec4 uCeu; // x cobertura de nuvem, y estrelas, z nebulosa, w tamanho do sol
uniform vec4 uCeu2; // x paredão de nuvem, y redemoinho, z velocidade do vento, w aurora
uniform vec4 uPlan[3],uPlanC[3],uPlanD[3]; uniform int uNPlan; uniform vec3 uRede,uRedeC; // planetas: direção+raio, cor+anel, cor2+faixas
float estrelas(vec3 d){float s=0.;vec3 a=abs(d);vec2 u=a.x>a.y&&a.x>a.z?d.yz/a.x:a.y>a.z?d.xz/a.y:d.xy/a.z;float q=a.x>a.y&&a.x>a.z?1.:a.y>a.z?2.:3.;for(int k=0;k<2;k++){vec2 g=u*(46.+60.*float(k))+q*17.;vec2 i=floor(g),f=fract(g)-.5;vec2 h=hs22(i+float(k)*9.);float m=step(.72,hs2(i+3.3));float r=length(f-(h-.5)*.7);s+=m*smoothstep(.12*(.4+h.x),0.,r)*(.35+1.6*h.y*h.y)*(.75+.25*sin(uT*3.+h.x*40.));}return s;}
float bolas(vec2 p){vec2 i=floor(p),f=fract(p);float m=1.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y),o=hs22(i+g)*.8+.1;vec2 r=g+o-f;m=min(m,dot(r,r)*(1.1+.5*o.x));}return 1.-sqrt(m);}
float mass(vec2 p){float a=no2(p*.55+3.)*.58+no2(p*1.35)*.42;float w=smoothstep(.30,.62,a);return a*.72+w*(bolas(p*3.1)*.11+bolas(p*7.3+2.)*.11+bolas(p*15.+5.)*.06);}
float torres(vec2 u){return bolas(u)*.50+bolas(u*2.1+4.)*.30+bolas(u*4.7+8.)*.20;}
vec3 ceu(vec3 d,bool cheio){
 float z=d.z;vec3 c=mix(uHor,uZen,pow(clamp(z*1.25,0.,1.),.55));c=mix(c,uChaoCeu,smoothstep(0.,-.25,z));
 float s=max(dot(d,uSol),0.);c+=uSolCor*(pow(s,6.)*.06+pow(s,48.)*.13+pow(s,420.)*.5);
 if(!cheio)return c;
 if(uCeu.z>0.){vec3 q=d*2.6;vec3 w=vec3(fbm(q+3.),fbm(q+11.),fbm(q+19.))-.5;float n=fbm(q*1.5+w*3.2),m=fbm(q*3.4-w*2.);c+=(uNebA*smoothstep(.38,.85,n)*1.5+uNebB*smoothstep(.42,.9,m)*1.2+uNebA*uNebB*pow(n*m*2.3,3.))*uCeu.z;}
 if(uCeu.y>0.)c+=estrelas(d)*uCeu.y*smoothstep(-.08,.2,z+uCeu.z);
 for(int i=0;i<uNPlan;i++){vec3 pd=uPlan[i].xyz;float R=uPlan[i].w,ca=dot(d,pd);vec3 x=normalize(cross(pd,vec3(.15,.1,1.))),y=cross(x,pd);vec2 u=vec2(dot(d,x),dot(d,y))/R;
  if(ca>0.){float r=length(u),anel=uPlanC[i].w;vec2 ur=gira(.42)*u;ur.y*=3.6;float ra=length(ur);float an=anel*smoothstep(1.35,1.42,ra)*smoothstep(2.25,2.15,ra)*(.35+.65*no2(vec2(ra*26.,1.)));
   if(r<1.){vec3 n=x*u.x+y*u.y-pd*sqrt(1.-r*r);float l=smoothstep(-.12,.55,dot(n,normalize(uSol-pd*.35)));vec2 uf=gira(.42)*u;float q=fbm(vec3(uf.x*1.6,uf.y*mix(3.,9.,uPlanD[i].w),float(i)*9.)+fbm(vec3(u*3.,4.))*mix(1.6,.5,uPlanD[i].w));vec3 k=mix(uPlanC[i].rgb,uPlanD[i].rgb,smoothstep(.32,.62,q));k*=.06+1.15*l;k+=uPlanC[i].rgb*pow(r,7.)*(.25+l)*.9;c=mix(c,k,smoothstep(1.,.985,r));}
   else c+=uPlanC[i].rgb*exp(-(r-1.)*9.)*.35;
   if(an>0.&&!(r<1.&&(gira(.42)*u).y>0.))c=mix(c,mix(uPlanC[i].rgb,vec3(1.),.35)*.9,an*.85);}}
 if(uCeu2.y>0.){vec3 a=normalize(uRede),x=normalize(cross(a,vec3(.1,.2,1.))),y=cross(x,a);vec2 u=vec2(dot(d,x),dot(d,y));float r=length(u)+.001,f=step(0.,dot(d,a)),an=atan(u.y,u.x);float g=an+1.1/(r+.12)-uT*.5;vec2 q=vec2(cos(g),sin(g))*(1.4+r*2.);float n=fbm(vec3(q*1.6,r*4.-uT*.6)),b=smoothstep(.42,.72,n+.12*sin(g*3.+uT));vec3 k=mix(uRedeC*.05,uRedeC*1.5,b)+vec3(1.)*pow(b,4.)*.5;k*=smoothstep(.0,.16,r);k+=uRedeC*3.*exp(-abs(r-.13)*34.);k=mix(vec3(.0),k,smoothstep(.05,.13,r));c=mix(c,k,f*uCeu2.y*smoothstep(1.02,.35,r));}
 if(uCeu2.w>0.&&z>0.){vec2 o2=normalize(d.xy+1e-5);float h=no2(o2*3.+uT*.05)*.35+.12;float q=no2(o2*22.+h*9.+uT*.2);c+=mix(vec3(.1,1.,.55),vec3(.5,.2,1.),smoothstep(h,h+.35,z))*smoothstep(h-.02,h+.03,z)*exp(-(z-h)*5.5)*(.35+.9*q)*uCeu2.w;}
 // nuvens de desenho: massa grande + bolinhas na borda; topo claro, barriga azulada
 vec3 ns=mix(uNuvemS,uNuvemL,.20);
 if(uCeu.x>0.&&z>.015){vec2 p=d.xy/(z+.22)*vec2(.95,1.25)+vec2(uT*.010*uCeu2.z,7.);float n=mass(p),lim=.90-uCeu.x*.74;float k=smoothstep(.0,.030,n-lim);if(k>.0){float m=mass(p+normalize(uSol.xy+1e-4)*.13);float e=clamp((n-lim)*3.,0.,1.),l=clamp((n-m)*3.4+.70-.42*e,0.,1.);float q=mix(l,smoothstep(.34,.42,l)*.55+smoothstep(.60,.68,l)*.45,.55);vec3 nc=mix(mix(ns,uZen,.10),uNuvemL,q);nc+=uSolCor*pow(s,14.)*.35*(1.-k*.6);c=mix(c,nc,k*smoothstep(.02,.16,z)*.95);}}
 // paredão de cúmulos no horizonte: torres de bolas
 if(uCeu2.x>0.&&z>-.03&&z<.50){vec2 o2=normalize(d.xy+1e-5)*gira(uT*.003*uCeu2.z);float az=atan(o2.y,o2.x);float ls=sign(uSol.x*o2.y-uSol.y*o2.x);for(int i=0;i<2;i++){float fi=float(i);vec2 p=o2*(2.6-fi*.5)+fi*5.;float h=(no2(p*.9+3.+fi)*.72+no2(p*2.7+9.)*.28);h=max(h-.30,0.)*(.62-.20*fi)*uCeu2.x+.02;if(z>h+.09)continue;vec2 u2=vec2(az*(6.+fi*3.),z*(8.+fi*3.))+fi*9.;float e=torres(u2);float k=smoothstep(0.,.010,h+min((e-.55)*.20,.03+h*.34)-z);if(k<=0.)continue;float g=torres(u2+vec2(ls*-.22,.30));float v=clamp(z/max(h,.02),0.,1.);float l=clamp(.34+(e-g)*1.25+.50*v,0.,1.);float q=mix(l,smoothstep(.36,.44,l)*.5+smoothstep(.62,.70,l)*.5,.55);vec3 nc=mix(ns,uNuvemL,q);nc=mix(nc,uHor,(.55+.25*fi)*smoothstep(.85,.0,v)*smoothstep(.22,.0,z)+.10*fi);c=mix(c,nc,k);}}
 return c;}

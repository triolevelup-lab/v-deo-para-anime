in vec3 vP,vN,vR,vRn; in vec4 vC; flat in vec2 vM; in vec4 vE;
uniform vec3 uCam,uSolM; uniform sampler2DArray uImg; uniform vec4 uCrat[8]; uniform int uNCrat; uniform float uNoite,uMolhado; uniform int uSub,uNSub; uniform sampler2DArray uBon; uniform vec4 uTile[17];
layout(location=0) out vec4 oA; layout(location=1) out vec4 oN; layout(location=2) out vec4 oE; layout(location=3) out vec4 oX; layout(location=4) out vec2 oV; in vec4 vA,vB; // oX: aspereza, brilho/metal, traço, tipo
float alt=0.,bf=0.; vec3 A,E; float ro,sp,li,ti;
vec2 plano(vec3 p,vec3 n){vec3 a=abs(n);return a.z>.7?p.xy:a.x>a.y?p.yz:p.xz;}
float rach(vec2 p){vec2 i=floor(p),f=fract(p);float a=9.,b=9.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y);float d=length(g+hs22(i+g)*.9-f);if(d<a){b=a;a=d;}else b=min(b,d);}return b-a;}
void tijolo(vec2 u,vec3 cb,vec3 cj){u/=vec2(.46,.17);float l=floor(u.y);u.x+=mod(l,2.)*.5;vec2 i=floor(u),f=fract(u);vec2 d=min(f,1.-f)*vec2(.46,.17);float k=smoothstep(.006,.016,min(d.x,d.y)+.006*(no2(u*9.)-.5));float h=hs2(i);A=mix(cj*(.86+.2*no2(u*6.)),cb*(.80+.34*h)*mix(vec3(1.),vec3(1.06,.94,.88),hs2(i+7.)),k);A*=.92+.16*no2(u*vec2(7.,4.));alt=k*.007+no2(u*12.)*.0015;ro=.9;}
void concreto(vec3 p,vec2 u){float a=fbm(p*1.3),b=no(p*11.),c=no(p*47.);float fu=smoothstep(.88,.93,no(p*13.));A*=.86+.24*a+.05*(b-.5)+.05*(c-.5);A*=1.-.30*fu;alt=c*.001-fu*.005;ro=.88;}
void main(){
 int k=int(vM.x+.5);vec3 p=vR,n=normalize(vRn),N=normalize(vN);if(!gl_FrontFacing&&k!=31&&k!=32)N=-N;vec3 V=normalize(uCam-vP);A=lin(vC.rgb);E=vec3(0.);ro=.6;sp=.12;li=1.;ti=0.;float aux=vC.a,d=length(uCam-vP);vec2 u=plano(p,n);
 if(vE.w>0.){float q=no(vR*7.);if(q<vE.w*1.05)discard;E+=vec3(2.5,1.1,.3)*smoothstep(.1,0.,q-vE.w*1.05);}
 if(k==0){ro=.45;A*=.95+.1*no(p*4.);}
 else if(k==1){float t=sin(u.x*900.)*sin(u.y*900.);A*=.93+.12*fbm(p*7.)+.035*t*smoothstep(4.,1.,d);ro=.92;sp=.02;ti=1.;}
 else if(k==2){A*=vec3(1.)+vec3(.02,-.015,-.02)*(no(p*9.)-.5);ro=.5;sp=.06;ti=2.;}
 else if(k==3){li=mix(.55,.82,smoothstep(.34,.70,aux));float f=no(vec3(vR.x*42.,vR.y*3.,1.))*.6+no(vec3(vR.x*90.,vR.y*5.,4.))*.4;A*=mix(.62,1.18,smoothstep(0.,.9,aux))*(.8+.4*f);float b=dot(N,normalize(V+vec3(0.,0.,.75)));float h=smoothstep(.845,.875,b+.05*(f-.5))*smoothstep(.975,.94,b+.06*(f-.5));A=mix(A,A*1.5+.10,h*.75);ro=.4;sp=.1;ti=1.;}
 else if(k==4){A*=.85+.25*no(p*vec3(3.,3.,26.));ro=mix(.22,.55,aux)+.15*(no(p*6.)-.5);sp=1.;}
 else if(k==5)concreto(p,u);
 else if(k==6)tijolo(u,A,vec3(.42,.39,.35));
 else if(k==7){vec3 c=A;float g=fbm(p*.9),w=fbm(p*2.3+5.);float perto=smoothstep(1.3,.0,p.z)*.16;float fa=w+(aux-.62)*.5+perto*aux;float falha=smoothstep(.66,.68,fa);vec3 tc;float a0;tijolo(u,lin(vec3(.72,.38,.27)),vec3(.45,.42,.38));tc=A;a0=alt;A=c*(.90+.18*g)*(.98+.04*no(p*24.));A*=1.-(.06+.2*aux)*smoothstep(.5,.85,no(vec3(u.x*3.,u.y*.35,2.)))*smoothstep(.3,.8,g);A*=mix(1.,.80,smoothstep(.5,0.,p.z));A=mix(A,tc,falha);A*=1.-.35*smoothstep(.02,0.,abs(fa-.67));alt=mix(.012+no(p*24.)*.0008,a0*.7,falha);ro=.9;sp=.03;}
 else if(k==8){float a=fbm(vec3(p.xy*.35,1.)),b=no(vec3(p.xy*34.,2.)),c=no(vec3(p.xy*90.,3.));A*=.84+.3*a+.14*(b-.5)+.14*(c-.5);A*=1.+.07*sin(p.y*3.1416/1.9+.4);vec2 q=p.xy*.33+.5*vec2(no2(p.xy*.9),no2(p.xy*.9+9.));float f=smoothstep(.0,.02+.02*a,rach(q));float mk=smoothstep(.56,.68,no2(p.xy*.17+3.));A*=mix(1.,mix(.55,1.,f),mk);vec2 rm=floor(p.xy/vec2(5.3,2.6));vec2 rf=abs(fract(p.xy/vec2(5.3,2.6))-.5);float re=step(.84,hs2(rm+5.))*smoothstep(.02,.0,max(rf.x-.34,rf.y-.30));A*=1.-.20*re;alt=c*.0015+f*.005*mk;ro=.85;sp=.05;}
 else if(k==9){float a=fbm(vec3(p.xy*.16,2.)),b=no2(p.xy*vec2(38.,13.)),c=no2(p.yx*vec2(31.,9.)+4.),e=no2(p.xy*.9);float q=smoothstep(.36,.62,a+.16*(e-.5));A*=mix(vec3(.74,.84,.74),vec3(1.14,1.08,.82),q)*(.86+(.16*b+.12*c)*smoothstep(26.,4.,d));alt=(b+c)*.005;ro=.95;sp=.0;li=.3;}
 else if(k==10||k==11){float a=fbm(p*1.1),b=no(p*17.);float on=k==11?sin(p.y*9.+4.*fbm(vec3(p.xy*.6,1.)))*.5+.5:0.;A*=.72+.38*a+.22*(b-.5)+.1*on;alt=b*.006+on*.012;ro=.95;sp=.02;}
 else if(k==12){float a=fbm(p*vec3(1.1,1.1,2.6)),b=fbm(p*5.);A*=.5+.75*a+.3*(b-.5);A=mix(A,A*1.25+.02,smoothstep(.3,.9,N.z)*.5);alt=a*.05+b*.02;ro=.9;sp=.05;}
 else if(k==13){vec3 q=p;vec3 an=abs(n);vec2 t=an.z>.7?p.xy:an.x>an.y?p.yz:p.xz;float larg=mix(.09,.16,aux),ta=floor(t.x/larg);float f=fract(t.x/larg);float h=hs(ta+3.);float ve=no2(vec2(t.x*46.+h*40.,t.y*2.2+h*9.));float no_=no2(vec2(t.x*9.+h*7.,t.y*.9+h*3.));A*=(.72+.42*h)*(.72+.36*ve+.25*(no_-.4));float j=smoothstep(0.,.05,min(f,1.-f));A*=mix(.35,1.,j);alt=j*.008+ve*.002;ro=.6;sp=.08;}
 else if(k==14){if(fract((float(uSub)+.5)/float(uNSub)+.5)>.30+.5*pow(1.-abs(dot(N,V)),2.))discard;ro=.06;sp=1.;ti=4.;li=.25;A*=.55;}
 else if(k==15){vec2 q=vec2(u.x/.24,u.y/.34);q.x+=mod(floor(q.y),2.)*.5;vec2 f=fract(q);float h=hs2(floor(q));float c=sqrt(max(0.,1.-pow(f.x*2.-1.,2.)));A*=(.66+.5*h)*(.45+.6*c)*mix(.5,1.,smoothstep(0.,.22,f.y));alt=c*.05*f.y;ro=.8;}
 else if(k==16){float q=no(vR*26.);if(q<.38+.2*aux)discard;A*=(.55+.75*no(vR*7.))*mix(.75,1.25,smoothstep(-.4,.9,N.z));N=normalize(N+.9*(vec3(no(vR*13.),no(vR*13.+5.),no(vR*13.+9.))-.5));ro=.8;sp=.05;ti=3.;li=.35;}
 else if(k==17||k==29){vec4 t=texture(uImg,vec3(vR.xy,floor(vR.z+.5)));A=mix(A,lin(t.rgb/max(t.a,.004)),t.a);if(aux>.5){vec4 g=texture(uImg,vec3(vR.xy,floor(vR.z+1.5)));E+=lin(g.rgb)*g.a*4.;}ro=.55;sp=.05;ti=k==17?2.:0.;if(k==29){A*=.9+.16*no(vP*9.);}}
 else if(k==18){vec2 q=u/mix(.16,.5,aux),f=fract(q);float j=smoothstep(.02,.04,min(min(f.x,1.-f.x),min(f.y,1.-f.y)));A=mix(vec3(.5,.48,.44),A*(.9+.16*hs2(floor(q))),j);alt=j*.004;ro=mix(.9,.18,j);sp=mix(.05,.45,j);}
 else if(k==19){float f=pow(1.-abs(dot(N,V)),2.);float q=fbm(vP*3.+N*2.);E+=A*(.35+1.7*f+.8*smoothstep(.55,.75,q))*(.6+2.*aux);ro=.1;sp=1.;}
 else if(k==20){float q=fbm(p*1.1+vec3(0.,uT*.12,0.)),c=rach(p.xy*.55+q);float l=smoothstep(.16,.0,c-.05)+smoothstep(.62,.8,q)*.5;A=vec3(.035,.02,.02)*(.6+q);E+=mix(vec3(2.6,.35,.03),vec3(5.,2.2,.4),l)*l;alt=-l*.05;ro=.9;}
 else if(k==21){vec2 q=vP.xy;float a=no2(q*1.1+uT*.5),b=no2(q*2.7-uT*.7),c=no2(q*6.+uT);N=normalize(vec3((a-.5)*.25+(b-.5)*.22+(c-.5)*.12,(b-.5)*.25+(a-.5)*.2,1.));ro=.05;sp=1.;ti=5.;li=0.;A*=.6+.5*a;A+=vec3(.5)*smoothstep(.70,.78,fbm2(q*.9+uT*.12)+.22*aux);}
 else if(k==22){E+=A*(1.+aux*9.);A*=.4;li=.3;ro=.5;}
 else if(k==23){A*=.92+.1*fbm(p*2.);E+=vec3(.5,.7,1.)*smoothstep(.985,1.,hs2(floor(p.xy*140.)))*.6;alt=fbm(p*3.)*.03;ro=.7;sp=.15;}
 else if(k==24){float a=no(p*9.),b=no(p*33.);float pd=smoothstep(.62,.68,no(p*23.));A*=.68+.42*a+.25*(b-.5);A=mix(A,vec3(.34,.32,.30)*(.6+.8*b),pd*.7);alt=a*.03+b*.01+pd*.01;ro=.95;sp=.02;}
 else if(k==25){vec3 D=normalize(vP-uCam);vec3 T=abs(n.x)>abs(n.y)?vec3(0,1,0):vec3(1,0,0);vec2 f=vec2(dot(D,T),D.z);float z=max(abs(dot(D,normalize(N))),.05);vec2 s=vec2(dot(p,T),p.z)/vec2(2.6,2.9);vec2 id=floor(s);vec3 q=vec3(fract(s),0.),dd=vec3(f/vec2(2.6,2.9),z/3.2);vec3 t3=(step(0.,dd)-q)/dd;t3.z=(1.-q.z)/dd.z;float t=min(t3.x,min(t3.y,t3.z));vec3 h=q+dd*t;float H=hs2(id+floor(p.xy.x*0.));vec3 pa=mix(vec3(.45,.36,.27),vec3(.3,.38,.45),H)*.7;if(t==t3.z)pa*=.9+.25*step(.45,fract(h.x*3.))*step(h.y,.5);else if(t==t3.y)pa*=dd.y>0.?1.25:.5;else pa*=.72;float ac=step(1.-uNoite*.62,hs2(id+5.));E+=pa*(ac*vec3(2.3,1.55,.8)*(.55+.45*q.y)+.05);A=pa*.12;float ct=smoothstep(.02,0.,abs(fract(s.x)-.5)-.5+mix(.08,.24,hs2(id+2.)));A=mix(A,vec3(.5,.45,.4)*.5,ct);E+=ct*ac*vec3(.55,.33,.15);ro=.04;sp=.85;ti=4.;}
 else if(k==26){vec2 q=p.xy/.62;vec2 f=fract(q);float j=smoothstep(.0,.028,min(min(f.x,1.-f.x),min(f.y,1.-f.y)));A*=(.74+.26*fbm(p*1.6)+.14*(no(p*37.)-.5))*(.9+.18*hs2(floor(q)))*mix(.5,1.,j);alt=j*.01+no(p*37.)*.002;ro=.88;}
 else if(k==27){A*=.82+.34*no(p*21.);ro=.42;sp=.3;ti=1.;}
 else if(k==28){ro=.8;sp=.06;}
 else if(k==30){int q=int(aux*255.+.5);vec4 T=uTile[q];vec2 f=fract(vR.xy),pa=.75/(T.zw*vec2(2048.,2560.));vec4 t=textureGrad(uBon,vec3(T.xy+clamp(f,pa,1.-pa)*T.zw,vR.z),dFdx(vR.xy)*T.zw,dFdy(vR.xy)*T.zw);bool vz=q==7||q==10||q==11||q==13||q==15;
  if(t.a<(vz?fract((float(uSub)+.5)/float(uNSub)+.37*mod(floor(gl_FragCoord.x)+2.*floor(gl_FragCoord.y),4.)/float(uNSub))*.92+.04:.42))discard;
  A=lin(t.rgb)*vC.rgb;E=A*max(vC.r-1.,0.)*.9;ro=.9;sp=.02;li=1.;ti=1.;
  bool neutra=q<2&&min(t.r,min(t.g,t.b))>.45&&max(t.r,max(t.g,t.b))-min(t.r,min(t.g,t.b))<.035; // pano ou manequim pintado na pele não cora
  if(neutra){}else if(q==0){ti=6.;li=.55;}else if(q==1){ti=2.;ro=.6;sp=.03;li=.8;}else if(q>=8&&q<=15&&q!=12){ti=6.;li=0.;if(q==8||q==13||q==14)ti=7.;}else if(q==7)li=.3;
  if(q==5||q==6||q==16||q==7){float l=lum(A);float b=dot(N,normalize(V+vec3(0.,0.,.62)));float w=no(vec3(vR.x*60.,1.,vR.y*2.));float h=smoothstep(.86,.90,b+.07*(w-.5))*smoothstep(.985,.95,b+.05*(w-.5));A=mix(A,A*1.55+.035,h*.62);li=.42;}}
 else if(k==31){vec3 q=folhas(vR.xy,vR.z);if(q.x<.5)discard;A*=(.82+.34*q.y)*(1.-.10*q.z);N=normalize(N);float tr=pow(max(dot(-V,uSolM),0.),2.);E+=A*vec3(1.1,1.15,.4)*.30*tr*(.4+.6*q.y);ro=.8;sp=.0;ti=3.;li=.0;}
 else if(k==32){A*=mix(.72,1.22,vR.z);ro=.9;sp=.0;ti=3.;li=.0;}
 else if(k==33){vec3 an=abs(n);if(an.z<.5){float x=an.x>an.y?p.y:p.x;vec2 mo=aux<.34?vec2(2.4,3.2):aux<.67?vec2(3.6,3.2):vec2(1.5,3.2),q=vec2(x,p.z)/mo,i=floor(q),f=fract(q);vec2 w=aux<.34?vec2(.30,.27):aux<.67?vec2(.40,.24):vec2(.44,.36);vec2 e=abs(f-.5)-w;float j=step(max(e.x,e.y),0.)*step(1.2,p.z);float h=hs2(i+floor(an.x>an.y?p.x*.02:p.y*.02)*17.);vec3 jc=mix(vec3(.10,.16,.24),vec3(.30,.42,.55),h*.6+.4*f.y);float ac=step(1.-uNoite*.55,h);A=mix(A*(.88+.2*fbm(p*.12))*(1.-.18*step(.94,f.y)),jc,j);E+=j*ac*mix(vec3(2.,1.35,.65),vec3(.8,1.2,1.7),step(.86,hs2(i+9.)))*(.35+.5*hs2(i+3.));E*=1.;ro=mix(.9,.2,j);sp=mix(.02,.35,j);}li=.35;}
 // crateras abrem o chão
 if(vM.y<-.5)for(int i=0;i<uNCrat;i++){vec2 q=vP.xy-uCrat[i].xy;float a=atan(q.y,q.x),R=uCrat[i].z;float l=length(q)+R*.24*(no2(vec2(a*2.1+float(i)*7.,2.))-.5)+R*.14*(no2(vec2(a*6.,7.+float(i)))-.5);if(l<R)discard;float g=smoothstep(R*1.9,R,l);float c=rach(vec2(a*2.6,log(l+.2)*2.4)+float(i)*3.);A*=mix(1.,.35+.65*smoothstep(.0,.07*g+.01,c),g*step(.02,g));E+=vec3(1.,.35,.08)*uCrat[i].w*g*smoothstep(.06,0.,c)*3.;}
 if(uMolhado>0.&&N.z>.6&&ti<.5){float q=smoothstep(.45,.62,fbm2(vP.xy*.45));ro=mix(ro,.05,q*uMolhado);sp=mix(sp,.8,q*uMolhado);A*=1.-.45*uMolhado;if(q>.5)N=normalize(mix(N,vec3(0,0,1),.8));}
 if(alt!=0.&&d<45.){vec3 dx=dFdx(vP),dy=dFdy(vP),r1=cross(dy,N),r2=cross(N,dx);float de=dot(dx,r1);float hx=dFdx(alt),hy=dFdy(alt);vec3 g=sign(de)*(hx*r1+hy*r2);if(abs(hx)+abs(hy)<.05)N=normalize(abs(de)*N-g*smoothstep(45.,8.,d));}
 if(vE.z>0.)E+=vec3(3.2,.9,.16)*vE.z*(.4+.9*no(vR*5.));
 oA=vec4(pow(A,vec3(1./2.2)),vE.y);oN=vec4(N,abs(vM.y)+1.);oE=vec4(E,1.);oX=vec4(ro,sp,li,ti/8.);oV=vB.w>.05&&vA.w>.05?clamp((vB.xy/vB.w-vA.xy/vA.w)*.5,-.35,.35):vec2(0.);}

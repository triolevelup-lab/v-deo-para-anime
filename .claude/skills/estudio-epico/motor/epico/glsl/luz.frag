in vec2 u; out vec4 o;
uniform sampler2D tA,tN,tE,tX,tD; uniform sampler2DShadow tS0,tS1; uniform mat4 uInv,uVP,uL0,uL1; uniform vec3 uCam,uAmbC,uAmbB,uSombra,uNevoa,uRim; uniform vec4 uNev; // densidade, altura, sol na névoa, início
uniform vec2 uRes; uniform vec4 uLP[16],uLC[16]; uniform int uNL,uSub,uNSub; uniform float uTraco,uEstilo,uPeso; uniform vec3 uCheia;
vec3 pos(vec2 q,float z){vec4 h=uInv*vec4(vec3(q,z)*2.-1.,1.);return h.xyz/h.w;}
float pcf(sampler2DShadow t,vec3 c,float r){float s=0.;float a=hs2(gl_FragCoord.xy+float(uSub)*3.7)*6.28;int n=uNSub>6?3:5;for(int i=0;i<n;i++){float f=a+float(i)*2.4;s+=texture(t,vec3(c.xy+vec2(cos(f),sin(f))*r*sqrt((float(i)+.5)/float(n)),c.z));}return s/float(n);}
float sombra(vec3 P,vec3 N){vec4 a=uL0*vec4(P+N*.025,1.);vec3 c=a.xyz*.5+.5;vec2 q=abs(c.xy-.5);if(max(q.x,q.y)<.485&&c.z<1.)return pcf(tS0,c-vec3(0,0,.0006),.0011);a=uL1*vec4(P+N*.14,1.);c=a.xyz*.5+.5;q=abs(c.xy-.5);if(max(q.x,q.y)<.49&&c.z<1.)return pcf(tS1,c-vec3(0,0,.0009),.0007);return 1.;}
void main(){
 float z=texture(tD,u).r;vec3 P=pos(u,z),D=normalize(P-uCam);
 if(z>=1.){o=vec4(ceu(D,true),1.)*uPeso;return;}
 vec4 a=texture(tA,u),n=texture(tN,u),x=texture(tX,u);vec3 E=texture(tE,u).rgb,A=lin(a.rgb);A*=1.-.22*smoothstep(.45,.95,lum(A));vec3 N=normalize(n.xyz),V=-D;float ro=x.r,sp=x.g,li=x.b;int ti=int(x.a*8.+.5);float d=length(P-uCam);
 bool gente=ti==1||ti==2||ti>=6;float ndl=dot(N,uSol),sh=ndl>-.2?sombra(P,N):0.;
 float so=gente?.035:mix(.5,.16,uEstilo);if(ti==2)sh=mix(sh,1.,.25);if(ti==6)so=.075;
 float lz=smoothstep(-so,so,ndl-(ti==6?-.08:gente?.06:.12*uEstilo))*sh;if(ti==7)lz=mix(lz,1.,.55);if(!gente)lz=mix(max(ndl,0.)*sh,lz*(.55+.45*max(ndl,0.)),uEstilo);if(ti==3)lz=mix(lz,sh*(.5+.5*ndl),.5);
 if(!gente&&uCeu.x>.05&&uSolCor.r>.05){vec2 q=(P.xy-uSol.xy/max(uSol.z,.25)*P.z)*.021-vec2(uT*.035,0.);float s=smoothstep(.47,.60,no2(q)*.72+no2(q*2.7+4.)*.28);lz*=1.-.42*s*min(uCeu.x*1.6,1.)*smoothstep(15.,42.,d);} // sombra de nuvem passando
 // oclusão
 float ao=0.;{float r=.55,ja=hs2(gl_FragCoord.xy+float(uSub)*7.1)*6.28;float R=clamp(r/d*.9,.004,.09);int na=uNSub>6?5:8;for(int i=0;i<na;i++){float f=ja+float(i)*2.4,q=(float(i)+.7)/float(na);vec2 e=u+vec2(cos(f)*uRes.y/uRes.x,sin(f))*R*q;vec3 w=pos(e,texture(tD,e).r)-P;float l=length(w);ao+=max(dot(w/max(l,.001),N)-.12,0.)*smoothstep(r*2.2,r*.3,l);}ao=clamp(1.-ao/float(na)*2.3,0.,1.);}
 vec3 am=mix(uAmbB,uAmbC,N.z*.5+.5)*mix(.35,1.,ao);if(gente)am=mix(uAmbB,uAmbC,.6+.25*N.z)*mix(.66,1.,ao)*1.5;if(gente)am=mix(am,vec3(lum(am)*1.12),.55);
 bool pl=ti==2||ti>=6;vec3 som=mix(pl?vec3(1.30,.98,1.0):gente?mix(uSombra,vec3(lum(uSombra)*1.12),.45):uSombra,vec3(1.),smoothstep(0.,.9,lz));vec3 C=A*(am*som+uSolCor*lz*mix(1.,ao,.35));
 if(gente){float l=lum(A);C+=(A-l)*am*(1.-lz)*.18;C+=A*(uCheia+uSolCor*(pl?.20:.07)*(1.-lz))*(.55+.45*max(dot(N,V),0.))*mix(.7,1.,ao);} // sombra de anime: mais saturada
 if(ti==2||ti==6)C+=A*vec3(.30,.05,.03)*uSolCor*.25*smoothstep(.0,.5,lz)*smoothstep(1.,.5,lz);
 // recorte de luz na beirada
 float fr=pow(1.-max(dot(N,V),0.),gente?2.6:4.);vec2 nv=normalize((uVP*vec4(N,0.)).xy+1e-5);float dz=texture(tD,u+nv*vec2(uRes.y/uRes.x,1.)*clamp(.018/d*1.7,.0012,.012)).r;float rb=gente?step(.35,length(pos(u+nv*.001,dz)-uCam)-d):0.;float cont=.35+.65*max(0.,dot(-D.xy,-uSol.xy)*-1.);C+=uRim*(rb*.55*cont+fr*.35)*(gente?1.:.3)*mix(.5,1.,ao)*(.35+A);
 // luzes do cenário e da ação
 for(int i=0;i<uNL;i++){vec3 w=uLP[i].xyz-P;float l=length(w),R=uLP[i].w;if(l>R)continue;w/=max(l,.01);float f=pow(1.-l/R,2.)*(gente?smoothstep(-.1,.16,dot(N,w)):max(dot(N,w)*.8+.2,0.));C+=(A+.03)*uLC[i].rgb*f;if(sp>.3)C+=uLC[i].rgb*pow(max(dot(N,normalize(w+V)),0.),40.)*f*.5;}
 vec3 H=normalize(uSol+V);float e=pow(max(dot(N,H),0.),mix(220.,10.,ro))*sp*lz;if(gente)e=smoothstep(.25,.4,e)*.35*sp*3.;C+=uSolCor*e*mix(vec3(1.),A*2.,step(.9,sp)*step(.15,ro));
 if(sp>.5){vec3 R=reflect(D,N);R.z=abs(R.z)*.96+.02;float F=ti==4||ti==5?.05+.95*pow(1.-max(dot(N,V),0.),5.)+(ti==4?.1:0.):.55;vec3 rf;if(ti!=4&&ti!=5&&sp>.95){float h=R.z+.10*R.x;float b=mix(.34,.62,smoothstep(-.02,.06,h))+.75*smoothstep(.30,.36,h)*(1.-smoothstep(.56,.64,h))+.25*smoothstep(.80,.86,h);rf=(mix(vec3(lum(am)),am,.5)*.9+uSolCor*.34*(.35+.65*lz))*b*1.15;}else rf=ceu(R,ro<.3);C=mix(C,rf*(ti==4||ti==5?vec3(1.):A*1.5),clamp(F,0.,1.)*mix(1.,.45,ro)*mix(.6,1.,ao));}
 C+=E;
 // contorno de desenho
 if(uTraco>0.&&li>0.){float w=max(1.,uRes.y/1500.)*mix(1.25,.7,smoothstep(3.,30.,d));vec2 px=w/uRes;float g=0.,idz=0.,nn=0.;float G=n.w;vec2 O[4]=vec2[4](vec2(1,0),vec2(-1,0),vec2(0,1),vec2(0,-1));for(int i=0;i<4;i++){vec2 q=u+O[i]*px;vec4 m=texture(tN,q);float dq=length(pos(q,texture(tD,q).r)-uCam);idz=max(idz,(dq-d)/d);if(m.w!=G&&dq>d-.02)g=1.;if(m.w==G)nn=max(nn,1.-dot(normalize(m.xyz),N));}float lh=li>.5?smoothstep(.5,1.,li):1.;float ed=max(gente?g*lh:0.,smoothstep(.025,.06,idz));ed=max(ed,lh*(gente?mix(.5,.08,smoothstep(1.6,6.5,d))*(1.-.45*lum(A)):.35)*smoothstep(.45,.9,nn));if(gente)ed*=mix(1.,.2,smoothstep(.70,.93,N.z)*(1.-g));ed*=(li>.5?1.:li)*uTraco*(gente?1.:.55)*mix(1.,.0,smoothstep(12.,70.,d));C=mix(C,C*vec3(.16,.13,.2)+A*A*(gente?.11:.05),ed);}
 C=mix(C,vec3(1.6),a.a);
 // ar: névoa com altura e brilho do sol
 float hz=max(D.z,-.5);float q=uNev.x*max(d-uNev.w,0.);float hh=exp(-max(P.z,0.)*uNev.y);float f=1.-exp(-q*mix(.35,1.,hh));vec3 nc=mix(uNevoa,uNevoa+uSolCor*.5,pow(max(dot(D,uSol),0.),5.)*uNev.z);C=mix(C,nc,clamp(f,0.,1.));
 if(any(isnan(C))||any(isinf(C)))C=vec3(0.);o=vec4(clamp(C,0.,40.),1.)*uPeso;}

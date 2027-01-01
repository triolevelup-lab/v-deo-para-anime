in vec2 v; in vec4 vK; flat in vec4 vQ; in vec3 vW;  flat in vec3 vX; out vec4 o; uniform sampler2D tD,tG; uniform mat4 uInv; uniform vec2 uTela; uniform vec3 uCam,uDir,uCima,uAmbC,uAmbB,uNevoa; uniform vec4 uNev; uniform vec4 uLP[16],uLC[16]; uniform int uNL;
void main(){float vZ=length(vW-uCam);int k=int(vQ.x+.5);float id=vQ.y,s=vQ.z,ex=vQ.w,r=length(v);vec4 C=vec4(0.);vec3 c=vK.rgb;float a=vK.a;
 vec2 su=gl_FragCoord.xy/uTela;float z=texture(tD,su).r;vec4 h=uInv*vec4(vec3(su,z)*2.-1.,1.);float zc=length(h.xyz/h.w-uCam);if(zc<vZ)discard;if((k==13||(k==0&&ex>1.))&&texture(tG,su).w>9.5)a*=.22; // a aura não esconde o rosto
 if(k==0){if(r>1.)discard;float g=pow(1.-r,2.4);C=vec4(c*a*g,0.);}
 else if(k==1){ // fumaça e poeira com volume desenhado
  if(r>1.)discard;vec2 q=gira(s*6.28)*v;float n=fbm(vec3(q*1.15+s*9.,id*1.4+s*7.)),m=no(vec3(q*3.6+s*3.,id*2.5));float e=1.-r+(n-.5)*.95+(m-.5)*.28;float lim=mix(.16,.62,id);float al=smoothstep(lim,lim+.16,e)*a;if(al<.004)discard;
  vec3 N=vec3(v+vec2(n-.5,m-.5)*1.1,0.);N.z=sqrt(max(0.,1.-dot(N.xy,N.xy)*.9));vec3 W=normalize(uDir*N.x+uCima*N.y-normalize(vW-uCam)*N.z);float l=dot(W,uSol)*.5+.5;l=smoothstep(.34,.7,l+(m-.5)*.16);vec3 lu=mix(uAmbB,uAmbC,W.z*.5+.5)*1.05+uSolCor*l*.9;for(int i=0;i<uNL;i++){vec3 w=uLP[i].xyz-vW;float d=length(w),R=uLP[i].w*1.25;if(d<R)lu+=uLC[i].rgb*pow(1.-d/R,2.)*(.45+.55*max(dot(W,w/d),0.));}
  c=lin(c)*lu;float fog=1.-exp(-uNev.x*max(vZ-uNev.w,0.));c=mix(c,uNevoa,fog);al*=smoothstep(0.,.6,zc-vZ)*smoothstep(.15,1.1,vZ);if(ex>0.)c+=vec3(3.2,.8,.12)*ex*smoothstep(.45,.75,n)*(1.-id);C=vec4(c*al,al);}
 else if(k==2){ // fogo
  if(r>1.)discard;vec2 q=v;q.y-=.25;float n=fbm(vec3(q.x*1.9+s*5.,q.y*1.5-uT*2.2-s*9.,uT*.9+s)),m=no(vec3(q*5.+s,uT*3.));float e=1.05-length(q*vec2(1.15,1.))+(n-.5)*1.25+(m-.5)*.25-id*.95;float f=smoothstep(.12,.62,e);if(f<.01)discard;vec3 w=mix(vec3(.9,.10,.015),vec3(2.4,.75,.10),smoothstep(.15,.5,f));w=mix(w,vec3(4.2,2.9,1.2),smoothstep(.55,1.,f));w=mix(w,w*c*2.2,ex);float al=f*a*smoothstep(0.,.5,zc-vZ)*smoothstep(.2,1.6,vZ);C=vec4(w*al,al*.55);}
 else if(k==3){float g=pow(max(0.,1.-abs(v.x)),1.6)*smoothstep(-1.,.55,v.y)*smoothstep(1.,.9,v.y);C=vec4(c*a*g+vec3(1.)*lum(c)*a*pow(g,4.)*.5,0.);} // faísca
 else if(k==4){float w=mix(.16,.05,id),g=smoothstep(w,0.,abs(r-.9+w*.5));float n=no(vec3(atan(v.y,v.x)*5.,r*3.,s*9.));g*=mix(1.,smoothstep(.3,.65,n),.65);if(r>1.)discard;C=vec4(c*a*g,g*a*.15);} // anel
 else if(k==5){vec2 q=v;float al=step(abs(q.x),.9*(1.-q.y*q.y)*mix(1.,.55,ex))*step(abs(q.y),1.);if(al<.5)discard;vec3 n=normalize(cross(dFdx(vW),dFdy(vW)));float l=.35+.65*abs(dot(n,uSol));C=vec4(lin(c)*(uAmbC*.9+uSolCor*l)*(1.-.25*step(abs(q.x),.07)),1.)*a;} // folha
 else if(k==6){float an=atan(v.y,v.x);float n=2.+floor(s*3.);float sp=.34+.66*pow(abs(cos(an*n+s*9.)),7.)*(.55+.45*hs(floor((an+s)*3.)));float e=sp*(1.-id*.35)-r;float g=smoothstep(0.,.05,e);if(g<.01)discard;C=vec4(mix(c*1.2,vec3(5.),smoothstep(.06,.24,e))*g*a,g*a);} // estrela de impacto
 else if(k==7){float g=pow(max(0.,1.-abs(v.x)),3.)*smoothstep(1.,.8,abs(v.y));C=vec4((c*g+vec3(2.)*pow(g,5.))*a,0.);} // raio
 else if(k==8){float g=smoothstep(1.,0.,abs(v.x))*smoothstep(1.,.3,abs(v.y));g*=smoothstep(.8,3.,vZ);C=vec4(c*a*g,a*g*.35);} // chuva
 else if(k==9){float an=atan(v.y,v.x)/PI;float cab=mix(-1.,1.,clamp(id*1.6,0.,1.)),cau=mix(-1.,1.,clamp(id*1.6-.75,0.,1.));float f=smoothstep(cau,mix(cau,cab,.9),an)*step(an,cab);float w=.34*f*(1.-.5*id);float e=smoothstep(1.-w,1.-w*.35,r)*smoothstep(1.,.985,r)*f;e*=.55+.45*smoothstep(.3,.6,no(vec3(r*26.,an*3.,s*9.)));if(e<.01)discard;C=vec4(mix(c,vec3(4.),smoothstep(.93,.99,r)*.8)*e*a,e*a*.35);} // corte em arco
 else if(k==10){float n=no(vec3(v.x*3.,v.y*ex*2.-uT*14.,s*9.)),b=abs(v.x)*(1.1+.35*(n-.5));float st=no(vec3(v.x*7.,v.y*ex*.9-uT*22.,s*5.));float g=exp(-b*b*5.)*(.75+.6*st),m=smoothstep(.36,.16,b+(st-.5)*.16);float pt=smoothstep(1.,.96,abs(v.y));C=vec4((c*g*1.5+vec3(3.5)*m)*a*pt,m*a*pt*.8);} // feixe
 else if(k==11){if(r>1.)discard;float g=pow(1.-r,5.)*.9+exp(-abs(v.y)*46.)*pow(1.-abs(v.x),2.)+exp(-abs(v.x)*70.)*pow(1.-abs(v.y),3.)*.5;C=vec4(c*a*g,0.);} // brilho de lente
 else if(k==12){if(r>1.)discard;float n=fbm(vec3(v*1.6+s*4.,uT*1.4)),f=pow(1.-r*r,.5);float e=pow(1.-f,1.6)*1.4+smoothstep(.5,.72,n)*.8;C=vec4((c*e+vec3(2.6)*smoothstep(.55,1.,f)*ex)*a,a*(.25+ex*.6)*smoothstep(1.,.95,r));} // esfera de energia
 else if(k==13){vec2 q=v*vec2(1.,1.);float f=1.-abs(q.x);float n=fbm(vec3(q.x*2.6+s*7.,q.y*1.5-uT*5.,s*5.));float e=f*1.1-(q.y*.5+.5)*.95+(n-.5)*1.15;float g=smoothstep(.12,.5,e)*smoothstep(-1.,-.72,q.y);C=vec4((c*g+vec3(1.4)*pow(g,4.))*a,g*a*.1);} // chama de aura
 else if(k==14){vec2 q=abs(v);if(max(q.x,q.y)>.96)discard;vec3 n=normalize(vX);float l=.4+.6*abs(dot(n,uSol));C=vec4(lin(c)*(uAmbC+uSolCor*l),1.)*a;}
 else if(k==15){if(r>1.)discard;float an=atan(v.y,v.x),q=an+2.6/(r+.28)-uT*1.6;float n=fbm(vec3(cos(q)*1.3,sin(q)*1.3,r*3.-uT*.8+s*7.)),b=smoothstep(.42,.72,n+.10*sin(q*3.));vec3 w=mix(c*.05,c*.9,b*(.35+.65*r))+c*1.6*pow(r,7.)+vec3(1.5,1.6,1.8)*pow(max(0.,1.-r*3.2),2.)*ex;float al=smoothstep(1.,.96,r)*a;C=vec4(w*al,al*.96);} // portal
 if(k==13)C*=mix(.10,1.,smoothstep(.35,1.5,zc-vZ));else if(k==0&&ex>0.)C*=mix(.16,1.,smoothstep(.2*ex,1.6*ex,zc-vZ));
 if(k!=1&&k!=2&&k!=5&&k!=14)C*=smoothstep(.1,.6,vZ);
 if(k!=1&&k!=2&&k!=5&&k!=14)C*=smoothstep(0.,.12,zc-vZ);
 if(any(isnan(C)))discard;o=C;}

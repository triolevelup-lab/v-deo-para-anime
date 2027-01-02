in vec2 u; out vec4 o; uniform sampler2D tC,tV,tD,tM; uniform int uModo; uniform vec2 uRes; uniform float uPeso; uniform int uSub;
// borrão de movimento contínuo: cada pixel se espalha no caminho que ele mesmo andou (sem cópias fantasmas)
float dl(vec2 q){return .06/max(1.-texture(tD,q).r,6e-5);}
float cone(float d,float v){return clamp(1.-d/max(v,.01),0.,1.);} float cil(float d,float v){return 1.-smoothstep(.9*v,1.1*v+.01,d);}
void main(){
 if(uModo==0){ivec2 b=ivec2(gl_FragCoord.xy)*16;vec2 m=vec2(0.);float l=0.;for(int y=0;y<16;y+=2)for(int x=(y&2)>>1;x<16;x+=2){vec2 v=texelFetch(tV,min(b+ivec2(x,y),ivec2(uRes)-1),0).xy;float q=dot(v*uRes,v*uRes);if(q>l){l=q;m=v;}}o=vec4(m,0.,1.);return;}
 if(uModo==1){ivec2 b=ivec2(gl_FragCoord.xy),t=textureSize(tM,0)-1;vec2 m=vec2(0.);float l=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 v=texelFetch(tM,clamp(b+ivec2(x,y),ivec2(0),t),0).xy;float q=dot(v*uRes,v*uRes);if(q>l){l=q;m=v;}}o=vec4(m,0.,1.);return;}
 vec3 c=texelFetch(tC,ivec2(gl_FragCoord.xy),0).rgb;float j=hs2(gl_FragCoord.xy+float(uSub)*5.3);vec2 vn=texture(tM,u+(vec2(j,fract(j*7.3))-.5)*10./uRes).xy;float L=length(vn*uRes);
 if(L<1.2){o=vec4(c,1.)*uPeso;return;}
 vec2 vc=texelFetch(tV,ivec2(gl_FragCoord.xy),0).xy;float lc=max(length(vc*uRes)*.5,.5),zc=dl(u);int K=int(clamp(L*.45,4.,14.));float w=1./lc;vec3 s=c*w;
 for(int i=0;i<K;i++){float t=(float(i)+j)/float(K)-.5;vec2 q=u+vn*t;if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)continue;float zs=dl(q),d=abs(t)*L,ls=max(length(texture(tV,q).xy*uRes)*.5,.5);float f=clamp(1.-(zs-zc)/(.02*zc),0.,1.),b=clamp(1.-(zc-zs)/(.02*zc),0.,1.);float a=f*cone(d,ls)+b*cone(d,lc)+cil(d,ls)*cil(d,lc)*2.;s+=texture(tC,q).rgb*a;w+=a;}
 o=vec4(s/w,1.)*uPeso;}

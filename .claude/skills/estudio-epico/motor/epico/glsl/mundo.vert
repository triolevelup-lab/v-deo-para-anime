uniform mat4 uVP,uVP2; uniform sampler2D uOssos,uOssos2; uniform vec3 uCam; uniform int uMede;
in vec3 p,n,r; in vec4 c; in vec2 m; in uvec4 b; in vec4 w;
out vec3 vP,vN,vR,vRn; out vec4 vC; flat out vec2 vM; out vec4 vE; out vec4 vA,vB;
mat4 osso(sampler2D t,uint i){ivec2 q=ivec2(int(i%512u)*4,int(i/512u));return mat4(texelFetch(t,q,0),texelFetch(t,q+ivec2(1,0),0),texelFetch(t,q+ivec2(2,0),0),texelFetch(t,q+ivec2(3,0),0));}
mat4 mistura(sampler2D t){mat4 a=osso(t,b.x);if(w.x<.999){a*=w.x;if(w.y>0.)a+=osso(t,b.y)*w.y;if(w.z>0.)a+=osso(t,b.z)*w.z;if(w.w>0.)a+=osso(t,b.w)*w.w;}return a;}
void main(){mat4 a=mistura(uOssos);
 // linhas 0-2 = matriz 3x4; linha 3 = (visível, clarão, calor, dissolve)
 vec4 q=vec4(p,1.);vP=vec3(dot(a[0],q),dot(a[1],q),dot(a[2],q));if(m.x>30.5&&m.x<32.5)vP+=vento(vP,c.a);vN=vec3(dot(a[0].xyz,n),dot(a[1].xyz,n),dot(a[2].xyz,n));vR=r;vRn=n;vC=c;vM=m;vE=a[3];
 gl_Position=a[3].x>.5?uVP*vec4(vP,1.):vec4(2.,2.,2.,1.);vA=gl_Position;vB=vA;
 if(uMede>0){if(b.x==0u||(m.x>30.5&&m.x<32.5))vB=uVP2*vec4(vP,1.);else{mat4 d=mistura(uOssos2);if(d[3].x>.5)vB=uVP2*vec4(dot(d[0],q),dot(d[1],q),dot(d[2],q),1.);}}
 // sobrancelha e cílio aparecem por cima da franja, como no desenho
 if(m.x>29.5&&a[3].x>.5){int k=int(c.a*255.+.5);float e=k==15?.034:k==10||k==11?.02:0.;if(e>0.){vec4 z=uVP*vec4(vP+normalize(uCam-vP)*e*length(a[0].xyz),1.);gl_Position.z=z.z/z.w*gl_Position.w;}}}

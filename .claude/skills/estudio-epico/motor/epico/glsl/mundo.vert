uniform mat4 uVP; uniform sampler2D uOssos;
in vec3 p,n,r; in vec4 c; in vec2 m; in uvec4 b; in vec4 w;
out vec3 vP,vN,vR,vRn; out vec4 vC; flat out vec2 vM; out vec4 vE;
mat4 osso(uint i){ivec2 q=ivec2(int(i%512u)*4,int(i/512u));return mat4(texelFetch(uOssos,q,0),texelFetch(uOssos,q+ivec2(1,0),0),texelFetch(uOssos,q+ivec2(2,0),0),texelFetch(uOssos,q+ivec2(3,0),0));}
void main(){mat4 a=osso(b.x);if(w.x<.999){a*=w.x;if(w.y>0.)a+=osso(b.y)*w.y;if(w.z>0.)a+=osso(b.z)*w.z;if(w.w>0.)a+=osso(b.w)*w.w;}
 // linhas 0-2 = matriz 3x4; linha 3 = (visível, clarão, calor, dissolve)
 vec4 q=vec4(p,1.);vP=vec3(dot(a[0],q),dot(a[1],q),dot(a[2],q));vN=vec3(dot(a[0].xyz,n),dot(a[1].xyz,n),dot(a[2].xyz,n));vR=r;vRn=n;vC=c;vM=m;vE=a[3];
 gl_Position=a[3].x>.5?uVP*vec4(vP,1.):vec4(2.,2.,2.,1.);}

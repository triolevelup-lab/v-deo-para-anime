uniform mat4 uVP; uniform vec3 uDir,uCima,uCam;
in vec2 p; in vec3 c; in vec4 t; in vec4 k; in vec4 q; in vec3 x; // centro, (larg,alt,giro,modo), cor, (tipo,idade,semente,extra), eixo
out vec2 v; out vec4 vK; flat out vec4 vQ; out vec3 vW; out float vZ; flat out vec3 vX;
void main(){vec3 a=uDir,b=uCima;if(t.w>1.5){vec3 n=normalize(x);a=normalize(cross(n,abs(n.z)<.9?vec3(0,0,1):vec3(0,1,0)));b=cross(n,a);}else if(t.w>.5){vec3 d=normalize(c-uCam);b=x;a=normalize(cross(d,x)+1e-6);}
 float s=sin(t.z),h=cos(t.z);vec2 e=t.w>.5&&t.w<1.5?p:vec2(p.x*h-p.y*s,p.x*s+p.y*h);vW=c+a*e.x*t.x+b*e.y*t.y;v=p;vK=k;vQ=q;vX=x;gl_Position=uVP*vec4(vW,1.);vZ=length(vW-uCam);}

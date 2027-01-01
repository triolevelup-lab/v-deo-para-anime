in vec2 u; out vec4 o; uniform sampler2D tC,tF; uniform vec4 uOnda[6]; uniform int uNOnda; uniform float uAsp; uniform sampler2D tD; uniform vec4 uFaz; // uFaz: tamanho da camada de efeitos, 1/tela
float dl(vec2 q){return .06/max(1.-texture(tD,q).r,6e-5);}
// a camada de efeitos é menor que a tela: aumenta respeitando a profundidade, para não serrilhar em volta do corpo
vec4 sobe(vec2 q){vec2 g=q*uFaz.xy-.5,b=floor(g),f=g-b;float z=dl(q);vec4 s=vec4(0.);float w=0.;for(int i=0;i<4;i++){vec2 o=vec2(i&1,i>>1),c=(b+o+.5)/uFaz.xy;float k=mix(1.-f.x,f.x,o.x)*mix(1.-f.y,f.y,o.y)+.02;k/=.01+abs(dl(c)-z)/z;s+=texelFetch(tF,clamp(ivec2(b+o),ivec2(0),ivec2(uFaz.xy)-1),0)*k;w+=k;}return s/w;}
vec4 fx(vec2 q){vec4 f=texture(tF,q);if(uFaz.x<1.)return f;vec2 e=.75/uFaz.xy;float z=dl(q),a=dl(q+e),b=dl(q-e),c=dl(q+vec2(e.x,-e.y)),d=dl(q-vec2(e.x,-e.y));if(max(max(abs(a-z),abs(b-z)),max(abs(c-z),abs(d-z)))<.03*z)return f;vec2 p=uFaz.zw*.33;return .25*(sobe(q+p)+sobe(q-p)+sobe(q+vec2(p.x,-p.y))+sobe(q-vec2(p.x,-p.y)));}
void main(){vec2 q=u;for(int i=0;i<uNOnda;i++){vec2 d=(u-uOnda[i].xy)*vec2(1.,uAsp);float r=length(d),R=uOnda[i].z;float w=.05+R*.16;float e=exp(-pow((r-R)/w,2.))*uOnda[i].w;q-=normalize(d+1e-5)*e*.045/vec2(1.,uAsp);}
 vec3 c=texture(tC,q).rgb;vec4 f=fx(q);o=vec4(c*(1.-clamp(f.a,0.,1.))+f.rgb,1.);}

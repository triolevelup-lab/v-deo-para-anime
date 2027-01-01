in vec2 u; out vec4 o; uniform sampler2D tC,tF; uniform vec4 uOnda[6]; uniform int uNOnda; uniform float uAsp;
void main(){vec2 q=u;for(int i=0;i<uNOnda;i++){vec2 d=(u-uOnda[i].xy)*vec2(1.,uAsp);float r=length(d),R=uOnda[i].z;float w=.05+R*.16;float e=exp(-pow((r-R)/w,2.))*uOnda[i].w;q-=normalize(d+1e-5)*e*.045/vec2(1.,uAsp);}
 vec3 c=texture(tC,q).rgb;vec4 f=texture(tF,q);o=vec4(c*(1.-clamp(f.a,0.,1.))+f.rgb,1.);}

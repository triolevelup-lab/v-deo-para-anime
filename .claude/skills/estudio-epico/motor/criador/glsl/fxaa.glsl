in vec2 u; out vec4 o; uniform sampler2D t; uniform vec2 uPx;
float l(vec2 e){return dot(textureLod(t,u+e*uPx,0.).rgb,vec3(.3,.59,.11));}
void main(){float a=l(vec2(-1.,-1.)),b=l(vec2(1.,-1.)),c=l(vec2(-1.,1.)),d=l(vec2(1.,1.)),m=l(vec2(0.)),mi=min(m,min(min(a,b),min(c,d))),ma=max(m,max(max(a,b),max(c,d)));vec2 v=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float q=max((a+b+c+d)*.03125,.0078);v=clamp(v/(min(abs(v.x),abs(v.y))+q),-8.,8.)*uPx;
 vec3 x=.5*(textureLod(t,u-v*.1667,0.).rgb+textureLod(t,u+v*.1667,0.).rgb),y=x*.5+.25*(textureLod(t,u-v*.5,0.).rgb+textureLod(t,u+v*.5,0.).rgb);float n=dot(y,vec3(.3,.59,.11));o=vec4(n<mi||n>ma?x:y,1.);}

in vec2 u; out vec4 o; uniform sampler2D t; uniform vec2 uPx; uniform int uModo; uniform float uLim;
void main(){vec3 c=vec3(0.);
 if(uModo==0){for(int i=0;i<4;i++){vec2 e=vec2(i%2,i/2)*2.-1.;c+=textureLod(t,u+e*uPx*.9,0.).rgb;}c*=.25;if(uLim>0.){c=min(c,vec3(30.));float l=max(c.r,max(c.g,c.b));c*=smoothstep(uLim*.75,uLim*1.6,l);}}
 else{float w=0.;for(int i=-4;i<5;i++){float g=exp(-float(i*i)*.11);c+=textureLod(t,u+uPx*float(i),0.).rgb*g;w+=g;}c/=w;}
 o=vec4(c,1.);}

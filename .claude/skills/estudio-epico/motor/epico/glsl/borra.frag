in vec2 u; out vec4 o; uniform sampler2D t,tD; uniform vec2 uPx; uniform int uModo; uniform float uLim; uniform vec2 uC;
void main(){vec3 c=vec3(0.);
 if(uModo==0){for(int i=0;i<4;i++){vec2 e=vec2(i%2,i/2)*2.-1.;c+=texture(t,u+e*uPx*.9).rgb;}c*=.25;if(uLim>0.){c=min(c,vec3(30.));float l=max(c.r,max(c.g,c.b));c*=smoothstep(uLim*.75,uLim*1.6,l);}}
 else if(uModo==1){float w=0.;for(int i=-4;i<5;i++){float g=exp(-float(i*i)*.11);c+=texture(t,u+uPx*float(i)).rgb*g;w+=g;}c/=w;}
 else if(uModo==3){for(int i=0;i<4;i++){vec2 e=u+(vec2(i%2,i/2)*2.-1.)*uPx*.9;c+=min(texture(t,e).rgb,vec3(6.))*step(1.,texture(tD,e).r);}c*=.25*smoothstep(.5,1.1,max(c.r,max(c.g,c.b))*.25);}
 else {vec2 d=(uC-u)/26.;vec2 q=u;float w=1.;for(int i=0;i<26;i++){q+=d;vec3 s=texture(t,q).rgb;c+=s*w*step(0.,q.x)*step(q.x,1.)*step(0.,q.y)*step(q.y,1.);w*=.95;}c/=30.;}
 o=vec4(c,1.);}

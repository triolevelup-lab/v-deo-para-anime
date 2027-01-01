in vec3 vP,vN,vR,vRn; in vec4 vC; flat in vec2 vM; in vec4 vE; uniform sampler2DArray uImg;
void main(){int k=int(vM.x+.5);if(k==14)discard;if(k==16){if(no(vR*26.)<.38+.2*vC.a)discard;}if(vE.w>0.&&no(vR*7.)<vE.w*1.05)discard;}

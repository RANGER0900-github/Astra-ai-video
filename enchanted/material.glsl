#version 330
in vec3 p,n,local;in vec4 col,sc;uniform vec3 eye,sun,sky,base;uniform sampler2DShadow depth;uniform sampler2D panorama,stone,moss;uniform float clock;out vec4 fc;
void main(){
vec3 N=normalize(n),V=normalize(eye-p);float d=length(eye-p);
if(col.a<-.5){
 vec2 coord=vec2(atan(-V.x,V.z)/6.283+.57+clock*.00086,.452+asin(V.y)/3.14159);
 vec3 air=texture(panorama,coord).rgb;
 float h=clamp(-V.y*1.65+.18,0.,1.);
 vec3 cloud=mix(base,sky,h)*(.34+air.r*1.14)+air*air*.23;
 float glow=pow(max(dot(-V,normalize(vec3(-.35,.29,-1.))),0.),42.);
 fc=vec4(cloud+glow*vec3(.75,.44,.13),1);return;
}
vec3 uv=sc.xyz*.5+.5;float s=texture(depth,uv-vec3(0,0,.002));if(any(greaterThan(abs(uv.xy-.5),vec2(.493))))s=1.;
float rim=pow(1.-abs(dot(N,V)),3.),diff=max(0.,dot(N,sun));
float sp=pow(max(0.,dot(N,normalize(sun+V))),36.);
vec3 C=col.rgb;float metal=clamp(col.a,0.,1.);
if(col.a>2.5){
 vec2 tex=p.xz*.31;
 if(abs(N.y)<.64)tex=vec2(p.x+p.z,-p.y)*.29;
 if(col.a<3.5) C*=texture(stone,tex).rgb*1.49;
 else C*=texture(moss,tex*2.3).rgb*1.98;
 metal=0.;
}else if(col.a<-.1){
 vec2 u=vec2(local.x+local.z,local.y);
 float folds=sin(u.x*18.+sin(u.y*5.)*1.3+clock*.45);
 float thread=sin(u.x*131.)*sin(u.y*217.);
 C*=.86+.105*folds+.075*thread;
}else if(col.a>.25&&col.a<1.4){
 vec3 R=reflect(-V,N);
 C*=.46+.62*smoothstep(-.2,.14,R.y)+.29*pow(1.-abs(R.y),9.)+.29*texture(moss,local.xy*.35).r;
}
vec3 c=C*(vec3(.5,.51,.63)+.13*N.y+diff*(.15+.78*s)*vec3(1.15,.99,.75))+vec3(1,.79,.51)*(sp*(.065+.74*metal)*s+rim*.29);
c+=metal*C*(.13+.15*sin(8.*N.y+2.*N.z)) + rim*metal*.17;
c+=vec3(1,.68,.36)*pow(max(0.,dot(N,normalize(vec3(.68,.32,-.8)))),3.)*(.1+.61*rim);
if(col.a>1.5&&col.a<2.5)c=C*1.24;
c=mix(c,base,smoothstep(5.,35.,d)*.88);
fc=vec4(c,1);}

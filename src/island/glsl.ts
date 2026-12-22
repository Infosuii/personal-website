// Shared GLSL. Every material in the world includes `common`, so wind, light and
// air agree between a blade of grass at your feet and a ridge two kilometres away.
export const noise = /* glsl */`
#define PI 3.14159265359
#define sat(x) clamp(x,0.,1.)
float sq(float x){return x*x;}
float hash12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 hash22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
vec3 hash32(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yzz)*q.zyx);}
// Value and gradient, so callers can follow the slope without extra taps.
vec3 noised(vec2 p){
  vec2 i=floor(p),f=fract(p);
  vec2 u=f*f*f*(f*(f*6.-15.)+10.),du=30.*f*f*(f*(f-2.)+1.);
  vec2 a=hash22(i)*2.-1.,b=hash22(i+vec2(1,0))*2.-1.,c=hash22(i+vec2(0,1))*2.-1.,d=hash22(i+vec2(1,1))*2.-1.;
  float va=dot(a,f),vb=dot(b,f-vec2(1,0)),vc=dot(c,f-vec2(0,1)),vd=dot(d,f-vec2(1,1));
  return vec3(va+u.x*(vb-va)+u.y*(vc-va)+u.x*u.y*(va-vb-vc+vd),
    a+u.x*(b-a)+u.y*(c-a)+u.x*u.y*(a-b-c+d)+du*(u.yx*(va-vb-vc+vd)+vec2(vb,vc)-va));
}
float fbm(vec2 p){
  float s=0.,a=.5;
  for(int i=0;i<5;i++){s+=a*noised(p).x;p=mat2(1.6,1.2,-1.2,1.6)*p+17.3;a*=.5;}
  return s;
}
`;

export const common = /* glsl */`
${noise}
uniform float uTime;
uniform vec2 uWindOffset;
uniform sampler2D uNoise;
uniform vec3 uSunDir,uSunColor,uZenith,uHorizon,uGlow,uSkyAmb,uGroundAmb,uFogTint;
uniform vec4 uFog;      // low mist, falloff, base height, distance haze
uniform vec4 uSkyShape; // gradient power, glow width, glow strength, night
uniform vec4 uWind;     // direction xz, strength, gust phase
uniform vec4 uGust;     // guiding gust origin xz, age, power
uniform vec4 uTouch[6]; // moving bodies in the grass: xz, radius, strength
uniform float uWorld;
uniform sampler2D uLand;

vec2 landUv(vec2 p){return p/uWorld+.5;}
vec4 landAt(vec2 p){
  vec4 t=textureLod(uLand,landUv(p),0.);
  return vec4(t.x*8.+t.y,normalize(vec3(t.z,sqrt(max(.05,1.-dot(t.zw,t.zw))),t.w)));
}

vec3 skyBase(vec3 d){
  float h=sat(d.y+.015);
  float s=max(dot(d,uSunDir),0.);
  vec3 c=mix(uHorizon,uZenith,1.-pow(1.-h,uSkyShape.x));
  float low=exp(-h*5.2);
  float side=sat(dot(normalize(d.xz+1e-5),normalize(uSunDir.xz+1e-5))*.5+.5);
  c=mix(c,uGlow,sat(uSkyShape.z*(low*pow(side,uSkyShape.y)*.9+.45*pow(s,26.))));
  return c;
}

vec3 airTint(vec3 dir){
  vec3 c=skyBase(normalize(vec3(dir.x,max(dir.y,0.)*.35+.015,dir.z)));
  return mix(c,uFogTint,.35);
}
float airDepth(vec3 world){
  vec3 ray=world-cameraPosition;
  float d=length(ray),k=ray.y*uFog.y;
  float mist=uFog.x*exp(-uFog.y*max(cameraPosition.y-uFog.z,-2.))*d*(abs(k)>.002?(1.-exp(-k))/k:1.-.5*k);
  return 1.-exp(-min(mist,14.)-uFog.w*d);
}
vec3 air(vec3 c,vec3 world){
  return mix(c,airTint(normalize(world-cameraPosition)),airDepth(world));
}

// Cloud shadows sliding over the land.
uniform float uInked;
uniform vec4 uDapple; // depth, drift xz
float dapple(vec2 p){
  float n=textureLod(uNoise,p*.0031+uDapple.yz,0.).r*.72+textureLod(uNoise,p*.0093+uDapple.zy*1.7,0.).r*.28;
  return mix(1.,smoothstep(.41,.57,n),uDapple.x);
}

// Travelling gusts. x: bend in the wind direction, y: how bright the wave crest is.
float windCall(vec2 p){
  float ring=length(p-uGust.xy)-uGust.z*34.;
  return uGust.w*exp(-ring*ring*.006);
}
vec2 windAt(vec2 p){
  vec2 q=p-uWindOffset;
  float broad=textureLod(uNoise,q*.0062,2.).r;
  float fine=textureLod(uNoise,q*.024+vec2(.31,.17),3.).r;
  float wave=smoothstep(.35,.73,broad*.73+fine*.27);
  // Cat's paws: quicker ripples that race through the gust they belong to.
  float paw=smoothstep(.42,.78,textureLod(uNoise,(p-uWindOffset*1.24)*.0088,2.).g),call=windCall(p);
  return vec2(uWind.z*(.16+.72*wave+.74*wave*paw)+call*.63,wave*(.45+.95*paw)*uWind.z+call*.65);
}

// What the wind has done to things with weight: how far each patch leans and how fast it is swinging.
uniform sampler2D uSway,uSwayHeavy;
uniform vec4 uSwayBox; // middle xz, half width, width
vec4 swung(sampler2D map,vec2 p){
  vec2 e=abs(p-uSwayBox.xy)/uSwayBox.z;
  float out_=smoothstep(.9,.99,max(e.x,e.y));
  vec4 s=textureLod(map,p/uSwayBox.w,0.);
  return out_>0.?mix(s,vec4(uWind.xy*windAt(p).x,0.,0.),out_):s;
}
`;

const shadowHead = /* glsl */`
uniform highp sampler2DShadow uShadow;
uniform mat4 uShadowMatrix;
uniform vec4 uShadowInfo; // texel, strength, fade start, fade end
`;
export const shadowed = shadowHead + /* glsl */`
float mapped(vec3 world,float taps){
  vec4 s=uShadowMatrix*vec4(world,1.);
  vec3 c=s.xyz/s.w;
  vec2 e=abs(c.xy-.5)*2.;
  float edge=smoothstep(uShadowInfo.w,uShadowInfo.z,max(e.x,e.y));
  if(edge<=0.||c.z>1.)return 1.;
  float r=uShadowInfo.x*1.6,sum=0.;
  if(taps<2.){sum=texture(uShadow,c);}
  else{
    float a=hash12(gl_FragCoord.xy)*6.2832;
    for(int i=0;i<6;i++){
      float t=(float(i)+.5)/6.;
      float an=a+float(i)*2.39996;
      sum+=texture(uShadow,vec3(c.xy+vec2(cos(an),sin(an))*sqrt(t)*r*1.7,c.z));
    }
    sum/=6.;
  }
  return mix(1.,sum,edge*uShadowInfo.y);
}
float shadowAt(vec3 world,float taps){return mapped(world,taps)*dapple(world.xz);}
`;
export const shadowedVertex = shadowHead + /* glsl */`
float mappedVertex(vec3 world){
  vec4 s=uShadowMatrix*vec4(world,1.);
  vec3 c=s.xyz/s.w;
  vec2 e=abs(c.xy-.5)*2.;
  float edge=smoothstep(uShadowInfo.w,uShadowInfo.z,max(e.x,e.y));
  if(edge<=0.||c.z>1.)return 1.;
  return mix(1.,textureLod(uShadow,c,0.),edge*uShadowInfo.y);
}
float shadowVertex(vec3 world){return mappedVertex(world)*dapple(world.xz);}
`;

export const lamps = /* glsl */`
uniform vec4 uLamps[8]; // xyz, reach
uniform vec3 uLampColor[8];
uniform int uLampCount;
vec3 lampLight(vec3 world,vec3 n){
  vec3 sum=vec3(0.);
  for(int i=0;i<8;i++){
    if(i>=uLampCount)break;
    vec3 v=uLamps[i].xyz-world;
    float d=dot(v,v),r=uLamps[i].w;
    float f=sq(sat(1.-sq(d/(r*r))))/(1.+d*2.2/r);
    sum+=uLampColor[i]*f*(.35+.65*sat(dot(n,v)*inversesqrt(d+1e-4)*.7+.3));
  }
  return sum;
}
`;

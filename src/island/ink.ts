import * as T from "three";
import { Pass, shared } from "./globals";

const read = /* glsl */`
varying vec2 vUv;
uniform sampler2D uMap;
uniform vec2 uTexel;
`;

/** What the painter sees: how light it is, how red, and how far away. */
const look = /* glsl */`
${read}
uniform sampler2D uDepth;
uniform float uExposure;
uniform vec2 uLens; // near, far
vec3 film(vec3 x){return clamp((x*(2.36*x+.03))/(x*(2.26*x+.62)+.14),0.,1.);}
void main(){
  vec3 c=vec3(0.);
  for(int i=0;i<4;i++)c+=film(texture2D(uMap,vUv+(vec2(i&1,i>>1)-.5)*uTexel).rgb*uExposure);
  c*=.25;
  float red=smoothstep(.4,.64,(c.r-max(c.g,c.b))/max(c.r,.02))*smoothstep(.02,.09,c.r);
  float z=texture2D(uDepth,vUv).r;
  gl_FragColor=vec4(pow(dot(c,vec3(.2627,.678,.0593)),.5263),red,uLens.x*uLens.y/(uLens.y-z*(uLens.y-uLens.x)),z<.99999?1.:0.);
}`;

/** Which way each form runs. Tone and distance both have a say, so a dark trunk against dark trees still counts. */
const grain = /* glsl */`
${read}
vec2 at(vec2 o){vec4 t=texture2D(uMap,vUv+o*uTexel*1.5);return vec2(t.x+t.y*.4,log2(t.z)*.35);}
void main(){
  vec2 a=at(vec2(-1,-1)),b=at(vec2(0,-1)),c=at(vec2(1,-1)),d=at(vec2(-1,0)),e=at(vec2(1,0)),f=at(vec2(-1,1)),g=at(vec2(0,1)),h=at(vec2(1,1));
  vec2 x=(c+2.*e+h-a-2.*d-f)*.25,y=(f+2.*g+h-a-2.*b-c)*.25;
  y.y=clamp(y.y,-.3,.3);x.y=clamp(x.y,-.3,.3);
  gl_FragColor=vec4(dot(x,x),dot(x,y),dot(y,y),1.);
}`;

const settle = /* glsl */`
${read}
uniform vec2 uWay;
void main(){
  vec4 s=texture2D(uMap,vUv)*.2;
  s+=(texture2D(uMap,vUv+uWay*uTexel*1.4)+texture2D(uMap,vUv-uWay*uTexel*1.4))*.24;
  s+=(texture2D(uMap,vUv+uWay*uTexel*3.3)+texture2D(uMap,vUv-uWay*uTexel*3.3))*.16;
  gl_FragColor=s;
}`;

/** Where a pixel is in the world, so pigment stays on the thing it was painted on while the camera moves. */
export const anchored = /* glsl */`
uniform mat4 uUnproject;
uniform vec3 uEye;
vec4 pigment(vec2 uv,float dist,float solid,float size){
  vec4 far=uUnproject*vec4(uv*2.-1.,1.,1.);
  vec3 ray=normalize(far.xyz/far.w-uEye);
  if(solid<.5)return texture2D(uNoise,ray.xz/(ray.y+.35)*1.3*size);
  vec3 forward=normalize((uUnproject*vec4(0.,0.,1.,1.)).xyz/(uUnproject*vec4(0.,0.,1.,1.)).w-uEye);
  vec3 p=uEye+ray*dist/max(.2,dot(ray,forward));
  // Texture in powers of two, blended, so its scale on the paper hardly changes with distance.
  float o=log2(max(dist,.5)),lo=floor(o),k=smoothstep(.2,.8,o-lo),f=size*1.5*exp2(-lo);
  vec2 q=p.xz+p.y*vec2(.83,-.47);
  return mix(texture2D(uNoise,q*f),texture2D(uNoise,q*f*.5+.37),k);
}
`;

/** Each touch of the brush is an ellipse laid along the form. It takes the calmest side of what it covers, so edges stay crisp and noise melts. */
const strokes = /* glsl */`
${read}
uniform sampler2D uFlow,uNoise;
uniform float uSize;
${anchored}
vec2 along(vec2 uv){
  vec3 g=texture2D(uFlow,uv).xyz;
  float l=.5*(g.x+g.z+sqrt((g.x-g.z)*(g.x-g.z)+4.*g.y*g.y));
  vec2 t=vec2(l-g.x,-g.y);
  return dot(t,t)>1e-9?normalize(t):vec2(0.,1.);
}
void main(){
  vec4 here=texture2D(uMap,vUv);
  vec3 g=texture2D(uFlow,vUv).xyz;
  float root=sqrt((g.x-g.z)*(g.x-g.z)+4.*g.y*g.y),sure=root/(g.x+g.z+1e-4);
  vec2 t=along(vUv),n=vec2(-t.y,t.x);
  // Broad washes far off, small touches up close.
  float wide=uSize*mix(2.1,3.4,smoothstep(6.,90.,here.z));
  vec2 long_=t*wide*(1.+1.3*sure)*uTexel,short_=n*wide/(1.+.9*sure)*uTexel;
  vec3 sum=vec3(0.);
  float total=0.;
  for(int s=0;s<6;s++){
    float a=float(s)*1.0472;
    vec2 m=vec2(0.);
    float v=0.;
    for(int i=0;i<5;i++){
      float r=i==0?.25:i<3?.62:1.,b=a+(i==1||i==3?-.3:i==2||i==4?.3:0.);
      vec2 q=texture2D(uMap,vUv+cos(b)*r*long_+sin(b)*r*short_).xy;
      m+=q;v+=q.x*q.x;
    }
    m*=.2;v=abs(v*.2-m.x*m.x);
    float w=1./(1.+pow(v*900.,2.));
    sum+=vec3(m,1.)*w;total+=w;
  }
  // Bristles: the same grain dragged along the stroke.
  float hair=pigment(vUv,here.z,here.w,1.9).g,laid=1.;
  vec2 p=vUv,q=vUv,tp=t,tq=t;
  for(int i=0;i<5;i++){
    p+=tp*uTexel*2.6*uSize;q-=tq*uTexel*2.6*uSize;
    vec2 u=along(p),w=along(q);
    tp=dot(u,tp)<0.?-u:u;tq=dot(w,tq)<0.?-w:w;
    hair+=pigment(p,here.z,here.w,1.9).g+pigment(q,here.z,here.w,1.9).g;laid+=2.;
  }
  gl_FragColor=vec4(sum.xy/total,clamp((hair/laid-.5)*2.4+.5,0.,1.),here.z*(here.w>.5?1.:-1.));
}`;

/** Paper, washes and line. Runs at full size inside the last pass. `LINED` says how much of the line to draw. */
export const painted = /* glsl */`
#ifndef LINED
#define LINED 1.
#endif
uniform sampler2D uWash,uDepth,uGrain;
uniform vec2 uLens;
${anchored}
float reach(vec2 uv){float z=texture2D(uDepth,uv).r;return (uLens.y-z*(uLens.y-uLens.x))/(uLens.x*uLens.y);}
// A flat surface has a straight 1/depth across the screen, whatever its slope. Only real edges and folds bend it.
float contour(vec2 uv,vec2 px,float mid){
  float a=reach(uv+vec2(px.x,0.))+reach(uv-vec2(px.x,0.))-2.*mid,b=reach(uv+vec2(0.,px.y))+reach(uv-vec2(0.,px.y))-2.*mid;
  vec2 d=px*.7071;
  float c=reach(uv+d)+reach(uv-d)-2.*mid,e=reach(uv+vec2(d.x,-d.y))+reach(uv+vec2(-d.x,d.y))-2.*mid;
  // The line belongs to whatever is in front.
  return max(max(-a,-b),max(-c,-e))/mid;
}
vec3 inked(vec2 uv){
  vec2 px=uPixel/uSize,sheet=uv*vec2(uAspect,1.);
  vec4 first=texture2D(uWash,uv);
  float dist=abs(first.w),solid=step(0.,first.w);
  vec4 g=pigment(uv,dist,solid,.55),f=pigment(uv,dist,solid,2.3);
  // A hand is never quite steady.
  vec2 hand=uv+(g.rg-.5)*px*4.5+(f.rg-.5)*px*1.6;
  vec4 w=texture2D(uWash,hand);
  float l=w.x,hair=w.z,near=exp(-dist*.011)*solid;
  // Thirsty brush: where the pigment runs out the streaks open up.
  float t=l+(hair-.5)*mix(.1,.3,near)+(g.r-.5)*.2+(f.g-.5)*.07;
  // Near things take the dark ink, far things the water.
  t-=mix(-.1,.13,near)*(1.-smoothstep(.62,.95,l))+.02;
  float pale=1.-smoothstep(.6,.79,t),middle=1.-smoothstep(.37,.49,t),deep=1.-smoothstep(.17,.27,t);
  float ink=.13*pale+.3*middle+deep*mix(.2,.56,smoothstep(.36,.62,hair*.62+g.g*.38));
  // Wet pigment gathers at the shore of each pool.
  ink+=(.1*exp(-sq((t-.62)/.025))+.13*exp(-sq((t-.385)/.02))+.1*exp(-sq((t-.18)/.018)))*(.35+.65*g.g);
  ink*=mix(.5,1.,smoothstep(.0,.8,near+.25));
  float line=0.;
  {
    // Leaves and grass have no outline of their own. Only a form that runs one way for a while earns a line.
    vec3 way=texture2D(uGrain,hand).xyz;
    float order=sqrt((way.x-way.z)*(way.x-way.z)+4.*way.y*way.y)/(way.x+way.z+2e-4);
    order=smoothstep(.3,.72,order);
    float mid=reach(hand),d=1./mid,press=mix(.7,1.9,sat(g.g*1.5-.25))*mix(.8,1.7,exp(-d*.06));
    // Loaded at the start of a stroke, starved at the end of it.
    float dry=smoothstep(.2,.5,hair+.55*(g.r-.4)+.4*exp(-d*.05));
    float small=smoothstep(.045,.16,contour(hand,px*press,mid)),big=smoothstep(.1,.45,contour(hand,px*press*2.2,mid));
    line=(small*.7*order+big*.62*mix(.3,1.,order))*dry*mix(.16,1.,exp(-d*.012))*step(d,900.)*LINED;
  }
  float red=smoothstep(.3,.7,w.y);
  ink=1.-(1.-sat(ink))*(1.-sat(line)*(1.-.45*red));
  vec4 fibre=texture2D(uNoise,sheet*1.7),tooth=texture2D(uNoise,sheet*6.3+.3);
  float weave=(fibre.b-.35)*.03+(tooth.g-.5)*.045+(h(floor(gl_FragCoord.xy/uPixel*.8))-.5)*.02;
  vec3 paper=vec3(.957,.94,.893)+weave;
  // Thin ink is cool, thick ink is warm and never quite black.
  vec3 wet=mix(vec3(.40,.425,.45),vec3(.05,.047,.05),smoothstep(.12,.8,ink));
  vec3 c=mix(paper,wet,sat(ink*1.12+(tooth.g-.5)*.16*ink*(1.-ink)*4.));
  float body=sat(l*1.2+(hair-.5)*.5+(g.r-.5)*.25);
  vec3 rouge=mix(vec3(.36,.035,.03),vec3(.76,.1,.055),smoothstep(.12,.42,body));
  rouge=mix(rouge,vec3(.9,.3,.19),smoothstep(.5,.92,body)*.8);
  rouge=mix(rouge,vec3(.09,.03,.03),sat(line)*.6);
  return mix(c,mix(rouge,paper,.12*smoothstep(.55,.8,hair))+weave*.6,red);
}
`;

export function ink(renderer: T.WebGLRenderer, scene: T.WebGLRenderTarget) {
  const opts = { type: T.HalfFloatType, depthBuffer: false } as const;
  const seen = new T.WebGLRenderTarget(4, 4, opts), wash = new T.WebGLRenderTarget(4, 4, opts), flow = [0, 1].map(() => new T.WebGLRenderTarget(4, 4, opts));
  const lens = { value: new T.Vector2(.12, 5200) }, unproject = { value: new T.Matrix4() }, eye = { value: new T.Vector3() }, exposure = { value: 1 };
  const map = () => ({ uMap: { value: null as T.Texture | null }, uTexel: { value: new T.Vector2() } });
  const first = new Pass({ uniforms: { ...map(), uDepth: { value: scene.depthTexture }, uExposure: exposure, uLens: lens }, fragmentShader: look });
  const tensor = new Pass({ uniforms: map(), fragmentShader: grain });
  const blur = new Pass({ uniforms: { ...map(), uWay: { value: new T.Vector2() } }, fragmentShader: settle });
  const brush = new Pass({ uniforms: { ...map(), uFlow: { value: flow[0].texture }, uNoise: shared.uNoise, uSize: { value: 1 }, uUnproject: unproject, uEye: eye }, fragmentShader: strokes });
  for (const pass of [first, tensor, blur, brush]) pass.prepare(renderer);
  const run = (p: Pass, from: T.WebGLRenderTarget, to: T.WebGLRenderTarget) => { p.uniforms.uMap.value = from.texture; p.uniforms.uTexel.value.set(1 / from.width, 1 / from.height); p.render(renderer, to); };
  return {
    /** What the last pass needs to finish the sheet. */
    uniforms: { uWash: { value: wash.texture }, uGrain: { value: flow[0].texture }, uDepth: { value: scene.depthTexture }, uLens: lens, uUnproject: unproject, uEye: eye },
    resize(w: number, h: number) {
      const a = Math.max(2, w >> 1), b = Math.max(2, h >> 1);
      seen.setSize(a, b);
      wash.setSize(a, b);
      flow.forEach(t => t.setSize(Math.max(2, a >> 1), Math.max(2, b >> 1)));
      brush.uniforms.uSize.value = Math.max(.7, b / 540);
    },
    render(camera: T.PerspectiveCamera, light: number) {
      exposure.value = light;
      lens.value.set(camera.near, camera.far);
      unproject.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse);
      eye.value.setFromMatrixPosition(camera.matrixWorld);
      run(first, scene, seen);
      run(tensor, seen, flow[0]);
      for (const [from, to, x, y] of [[0, 1, 1, 0], [1, 0, 0, 1]]) { blur.uniforms.uWay.value.set(x, y); run(blur, flow[from], flow[to]); }
      run(brush, seen, wash);
    },
    dispose() { [seen, wash, ...flow].forEach(t => t.dispose()); [first, tensor, blur, brush].forEach(p => p.material.dispose()); },
  };
}

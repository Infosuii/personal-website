import * as T from "three";
import { Pass, shared } from "./globals";

export const grade = {
  uExposure: { value: 1 },
  uLift: { value: new T.Color(0, 0, 0) },
  uGain: { value: new T.Color(1, 1, 1) },
  uTone: { value: new T.Vector4(1, 1, .5, .5) }, // contrast, saturation, bloom, rays
  uFilm: { value: new T.Vector4(0, .035, 0, 0) }, // black and white, grain, fade, letterbox
  uVeil: { value: new T.Vector4(0, .42, .5, 0) }, // text mist: amount, reach, softness, from below
  uVeilColor: { value: new T.Color() },
  uInk: { value: 0 },
  /** The last look, on its way out: origin, progress, and how straight the edge is. */
  uTurn: { value: new T.Vector4(.5, .5, 1, 0) },
};

const down = `
varying vec2 vUv;
uniform sampler2D uMap;
uniform vec2 uTexel;
void main(){
  vec3 c=texture2D(uMap,vUv).rgb*4.;
  c+=texture2D(uMap,vUv+uTexel).rgb+texture2D(uMap,vUv-uTexel).rgb;
  c+=texture2D(uMap,vUv+vec2(uTexel.x,-uTexel.y)).rgb+texture2D(uMap,vUv+vec2(-uTexel.x,uTexel.y)).rgb;
  gl_FragColor=vec4(c/8.,1.);
}`;
const up = `
varying vec2 vUv;
uniform sampler2D uMap,uPrev;
uniform vec2 uTexel;
uniform float uMix;
void main(){
  vec2 t=uTexel;
  vec3 c=texture2D(uMap,vUv+vec2(-t.x*2.,0.)).rgb+texture2D(uMap,vUv+vec2(t.x*2.,0.)).rgb;
  c+=texture2D(uMap,vUv+vec2(0.,t.y*2.)).rgb+texture2D(uMap,vUv-vec2(0.,t.y*2.)).rgb;
  c+=2.*(texture2D(uMap,vUv+t).rgb+texture2D(uMap,vUv-t).rgb+texture2D(uMap,vUv+vec2(t.x,-t.y)).rgb+texture2D(uMap,vUv+vec2(-t.x,t.y)).rgb);
  gl_FragColor=vec4(texture2D(uPrev,vUv).rgb+c/12.*uMix,1.);
}`;
const bright = `
varying vec2 vUv;
uniform sampler2D uMap,uDepth;
uniform vec2 uTexel;
vec3 tap(vec2 o){vec3 c=min(texture2D(uMap,vUv+o*uTexel).rgb,vec3(24.));return c/(1.+max(c.r,max(c.g,c.b)));}
void main(){
  vec3 c=tap(vec2(-1.))+tap(vec2(1.))+tap(vec2(1.,-1.))+tap(vec2(-1.,1.));
  c*=.25;c=c/(1.-min(.985,max(c.r,max(c.g,c.b))));
  float sky=step(.99999,texture2D(uDepth,vUv).r);
  gl_FragColor=vec4(c,sky);
}`;
const threshold = `
varying vec2 vUv;
uniform sampler2D uMap;
void main(){
  vec3 c=texture2D(uMap,vUv).rgb;
  float l=max(c.r,max(c.g,c.b));
  gl_FragColor=vec4(c*smoothstep(.75,2.2,l),1.);
}`;
// Light shafts: smear the uncovered sky away from the sun.
const shafts = `
varying vec2 vUv;
uniform sampler2D uMap;
uniform vec3 uSun; // screen position, visibility
uniform float uStep,uAspect;
uniform bool uFirst;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){
  vec2 to=(uSun.xy-vUv)*uStep;
  vec3 sum=vec3(0.);
  float j=h(gl_FragCoord.xy),w=1.,total=0.;
  for(int i=0;i<10;i++){
    vec2 p=vUv+to*(float(i)+j);
    vec4 t=texture2D(uMap,p);
    // Only the sky around the sun counts, so torches and pale clouds don't throw beams of their own.
    vec3 s=t.rgb;
    if(uFirst){vec2 o=(p-uSun.xy)*vec2(uAspect,1.);s=clamp(s-.7,0.,2.4)*t.a*exp(-dot(o,o)*22.);}
    sum+=s*w;
    total+=w;w*=.93;
  }
  gl_FragColor=vec4(sum/total,1.);
}`;
const composite = `
varying vec2 vUv;
uniform sampler2D uMap,uBloom,uRays,uNoise;
uniform float uExposure,uTime,uAspect,uRayFade;
uniform vec3 uLift,uGain,uVeilColor;
uniform vec4 uTone,uFilm,uVeil;
uniform vec2 uPixel,uSize;
uniform float uInk;
uniform vec4 uTurn;
uniform sampler2D uBefore;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
// Filmic curve fitted by Krzysztof Narkowicz, with a softer shoulder.
vec3 film(vec3 x){return clamp((x*(2.36*x+.03))/(x*(2.26*x+.62)+.14),0.,1.);}
// Half per channel, half by brightness, so a red field keeps its petals instead of clipping to one flat red.
vec3 tone(vec3 c){
  float m=max(c.r,max(c.g,max(c.b,1e-4))),t=film(vec3(m)).r;
  // Only real light, well past white, burns out to warm white.
  vec3 kept=mix(c/m*t,vec3(1.,.93,.8)*t,.12*smoothstep(.72,1.,t)+.6*smoothstep(1.3,5.5,m));
  return mix(film(c),kept,.6);
}
float luma(vec3 c){return dot(c,vec3(.2627,.678,.0593));}
// Brush and wash. Each patch takes the calmest of its four neighbouring sectors, then
// brightness becomes ink on paper. Anything truly red keeps its pigment.
vec3 brush(vec2 uv,vec2 px){
  vec3 best=vec3(0.);
  float low=1e9;
  for(int s=0;s<4;s++){
    vec2 d=vec2(s==0||s==3?-1.:1.,s<2?-1.:1.);
    vec3 m=vec3(0.),v=vec3(0.);
    for(int i=0;i<5;i++){
      vec2 o=i==0?vec2(0.):i==1?vec2(1.,0.):i==2?vec2(0.,1.):i==3?vec2(1.,1.):vec2(2.,2.);
      vec3 t=film(texture2D(uMap,uv+d*o*px).rgb*uExposure);
      m+=t;v+=t*t;
    }
    m/=5.;v=abs(v/5.-m*m);
    float e=v.r+v.g+v.b;
    if(e<low){low=e;best=m;}
  }
  return best;
}
vec3 inked(vec2 uv){
  vec2 p=uv*vec2(uAspect,1.),px=1.35*uPixel/uSize;
  vec4 n=texture2D(uNoise,p*1.9),f=texture2D(uNoise,p*7.1+.3),b=texture2D(uNoise,p*.6+.6);
  // The bristles wander, so edges never run perfectly true.
  vec2 w=uv+(vec2(n.r,n.g)-.5)*px*3.2+(vec2(f.r,f.g)-.5)*px*1.6;
  vec3 c=brush(w,px);
  float red=smoothstep(.44,.66,(c.r-max(c.g,c.b))/max(c.r,.02))*smoothstep(.02,.09,c.r);
  float l=pow(luma(c),1./1.9);
  float x=pow(luma(film(texture2D(uMap,w+vec2(px.x*1.6,0.)).rgb*uExposure)),1./1.9),y=pow(luma(film(texture2D(uMap,w+vec2(0.,px.y*1.6)).rgb*uExposure)),1./1.9);
  float line=smoothstep(.04,.3,abs(x-l)+abs(y-l));
  // Streaks along the stroke, where a dry brush skips over the grain.
  float streak=texture2D(uNoise,p*vec2(1.3,7.5)+n.r*.12).g;
  float dry=(streak-.5)*.42+(n.r-.5)*.26+(b.r-.5)*.16;
  // Four pools of wash with soft shores.
  float t=l+dry*.38;
  float pool=.05+.17*smoothstep(.1,.2,t)+.22*smoothstep(.29,.4,t)+.24*smoothstep(.5,.62,t)+.32*smoothstep(.72,.86,t);
  float wash=mix(l,pool,.62);
  wash=clamp(wash-line*.4*(1.-.5*l),0.,1.);
  float grain=(f.g-.5)*.05+(h(floor(gl_FragCoord.xy/uPixel*.8))-.5)*.022+(b.g-.5)*.035;
  vec3 paper=vec3(.952,.936,.89)+grain,ink=vec3(.062,.07,.076);
  vec3 o=mix(ink,paper,smoothstep(.05,.9,wash));
  float rl=clamp(l*1.25+dry*.55-line*.3,0.,1.);
  vec3 rouge=mix(vec3(.17,.03,.035),vec3(.62,.07,.05),smoothstep(.12,.4,rl));
  rouge=mix(rouge,vec3(.86,.2,.12),smoothstep(.38,.74,rl));
  rouge=mix(rouge,paper,smoothstep(.95,1.3,rl)*.5);
  return mix(o,rouge+grain,red*.96);
}
void main(){
  vec2 uv=vUv,q=uv-.5;
  float r2=dot(q*vec2(uAspect,1.)/max(uAspect,1.),q*vec2(uAspect,1.)/max(uAspect,1.));
  vec2 ca=q*r2*.0036;
  vec3 c=vec3(texture2D(uMap,uv-ca).r,texture2D(uMap,uv).g,texture2D(uMap,uv+ca).b);
  c+=texture2D(uBloom,uv).rgb*uTone.z*.2;
  c+=texture2D(uRays,uv).rgb*uTone.w*uRayFade;
  // A bank of mist behind the words. Its edge is torn by the same noise as the clouds.
  if(uVeil.x>0.){
    float n=texture2D(uNoise,uv*vec2(uAspect,1.)*.23+vec2(-uTime*.004,0.)).r*.65+texture2D(uNoise,uv*vec2(uAspect,1.)*.71+vec2(-uTime*.009,.2)).r*.35;
    float along=mix(uv.x,uv.y,uVeil.w);
    float m=1.-smoothstep(uVeil.y-uVeil.z,uVeil.y+uVeil.z*.55,along+(n-.5)*.34);
    c=mix(c,uVeilColor*(.94+.12*n),m*uVeil.x);
  }
  c*=uExposure*(1.-.62*r2*r2-.34*r2);
  c=tone(c);
  float l=dot(c,vec3(.2627,.678,.0593));
  c=mix(vec3(l),c,uTone.y);
  c=mix(c,c*c*(3.-2.*c),uTone.x-1.);
  c=uLift+c*(uGain-uLift);
  if(uFilm.x>0.){
    // Kurosawa mode: a red-sensitive stock, deep blacks, a flickering gate.
    float g=dot(c,vec3(.46,.42,.12));
    g=smoothstep(.015,.93,g);
    g=mix(g,g*g*(3.-2.*g),.55)*(1.+.02*sin(uTime*47.)*sin(uTime*13.));
    c=mix(c,vec3(g)*vec3(1.,.985,.95),uFilm.x);
  }
  float grain=h(floor(gl_FragCoord.xy/uPixel)+fract(uTime*7.13)*413.)-.5;
  c=pow(max(c,0.),vec3(1./2.2));
  c+=grain*mix(uFilm.y,.13,uFilm.x)*(1.-.5*c);
  if(uInk>.5){
    c=inked(uv);
    float v=smoothstep(.2,.62,length(q*vec2(1.06,1.22))+.1*(texture2D(uNoise,uv*vec2(uAspect,1.)*.9).r-.5));
    c=mix(c,vec3(.946,.93,.882),v*.34);
    if(uVeil.x>0.){
      float along=mix(uv.x,uv.y,uVeil.w),n=texture2D(uNoise,uv*vec2(uAspect,1.)*.4).r;
      c=mix(c,vec3(.952,.936,.89),(1.-smoothstep(uVeil.y-uVeil.z,uVeil.y+uVeil.z*.5,along+(n-.5)*.4))*uVeil.x);
    }
  }
  if(uTurn.z<1.){
    // The new look spreads like ink dropped on wet paper.
    vec2 p=uv*vec2(uAspect,1.),o=uTurn.xy*vec2(uAspect,1.);
    float n=texture2D(uNoise,p*.42).r*.6+texture2D(uNoise,p*1.6+.2).g*.28+texture2D(uNoise,p*5.3).r*.12;
    float d=mix(length(p-o)/length(vec2(uAspect,1.)),mix(uv.x,1.-uv.x,step(.5,uTurn.x)),uTurn.w)+(n-.5)*.42;
    float edge=uTurn.z*1.5-.24,m=1.-smoothstep(edge-.018,edge+.018,d);
    vec3 was=texture2D(uBefore,uv).rgb;
    float rim=(1.-smoothstep(0.,.055,abs(d-edge)))*(1.-uTurn.z*.6);
    c=mix(was,c,m)*(1.-rim*.5);
  }
  c*=1.-uFilm.z;
  gl_FragColor=vec4(c,1.);
}`;

export function post(renderer: T.WebGLRenderer, software: boolean) {
  const opts = { type: T.HalfFloatType, depthBuffer: false } as const;
  // Eleven bits a channel and no alpha: the same light in half the memory traffic.
  const compact = renderer.extensions.has("EXT_color_buffer_float");
  const slim = { format: compact ? T.RGBFormat : T.RGBAFormat, type: compact ? T.UnsignedInt101111Type : T.HalfFloatType, depthBuffer: false } as const;
  const scene = new T.WebGLRenderTarget(4, 4, { ...slim, depthBuffer: true, samples: software ? 0 : 4, depthTexture: new T.DepthTexture(4, 4) });
  const half = new T.WebGLRenderTarget(4, 4, opts);
  const mips = Array.from({ length: software ? 4 : 6 }, () => new T.WebGLRenderTarget(4, 4, slim));
  const ups = mips.slice(1).map(() => new T.WebGLRenderTarget(4, 4, slim));
  const ray = [new T.WebGLRenderTarget(4, 4, slim), new T.WebGLRenderTarget(4, 4, slim)];
  const map = () => ({ uMap: { value: null as T.Texture | null }, uTexel: { value: new T.Vector2() } });
  const brightPass = new Pass({ uniforms: { ...map(), uDepth: { value: scene.depthTexture } }, fragmentShader: bright });
  const cut = new Pass({ uniforms: map(), fragmentShader: threshold });
  const downPass = new Pass({ uniforms: map(), fragmentShader: down });
  const upPass = new Pass({ uniforms: { ...map(), uPrev: { value: null as T.Texture | null }, uMix: { value: 1 } }, fragmentShader: up });
  const shaft = new Pass({
    uniforms: { ...map(), uSun: { value: new T.Vector3() }, uStep: { value: .1 }, uAspect: { value: 1 }, uFirst: { value: true } }, fragmentShader: shafts,
  });
  const before = new T.WebGLRenderTarget(4, 4, { depthBuffer: false });
  const final = new Pass({
    uniforms: {
      ...grade, uMap: { value: scene.texture }, uBloom: { value: ups[0].texture }, uRays: { value: ray[1].texture },
      uNoise: shared.uNoise, uTime: shared.uTime, uAspect: { value: 1 }, uRayFade: { value: 0 }, uPixel: { value: new T.Vector2(1, 1) }, uSize: { value: new T.Vector2(1, 1) }, uBefore: { value: before.texture },
    },
    fragmentShader: composite,
  });
  const sun = new T.Vector3(), forward = new T.Vector3();

  function pass(p: Pass, source: T.WebGLRenderTarget, target: T.WebGLRenderTarget) {
    p.uniforms.uMap.value = source.texture;
    p.uniforms.uTexel.value.set(1 / source.width, 1 / source.height);
    p.render(renderer, target);
  }

  return {
    scene,
    resize(w: number, h: number) {
      scene.setSize(w, h);
      half.setSize(Math.ceil(w / 2), Math.ceil(h / 2));
      mips.forEach((m, i) => m.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1))));
      ups.forEach((m, i) => m.setSize(mips[i].width, mips[i].height));
      ray.forEach(m => m.setSize(Math.max(2, w >> 2), Math.max(2, h >> 2)));
      final.uniforms.uAspect.value = shaft.uniforms.uAspect.value = w / h;
      final.uniforms.uPixel.value.setScalar(Math.max(1, h / 1080));
      final.uniforms.uSize.value.set(w, h);
      before.setSize(w, h);
    },
    render(camera: T.PerspectiveCamera, target: T.WebGLRenderTarget | null = null) {
      pass(brightPass, scene, half);
      pass(cut, half, mips[0]);
      for (let i = 1; i < mips.length; i++) pass(downPass, mips[i - 1], mips[i]);
      for (let i = ups.length - 1; i >= 0; i--) {
        upPass.uniforms.uPrev.value = mips[i].texture;
        upPass.uniforms.uMix.value = 1.15;
        pass(upPass, i === ups.length - 1 ? mips[i + 1] : ups[i + 1], ups[i]);
      }
      camera.getWorldDirection(forward);
      const facing = forward.dot(shared.uSunDir.value);
      let fade = 0;
      if (facing > .05 && grade.uTone.value.w > .01) {
        sun.copy(shared.uSunDir.value).multiplyScalar(1000).add(camera.position).project(camera);
        const reach = Math.max(Math.abs(sun.x), Math.abs(sun.y));
        fade = T.MathUtils.smoothstep(facing, .05, .5) * (1 - T.MathUtils.smoothstep(reach, 1.1, 2.4));
        if (fade > .005) {
          shaft.uniforms.uSun.value.set(sun.x * .5 + .5, sun.y * .5 + .5, 1);
          shaft.uniforms.uFirst.value = true;
          shaft.uniforms.uStep.value = .085;
          pass(shaft, half, ray[0]);
          shaft.uniforms.uFirst.value = false;
          shaft.uniforms.uStep.value = .011;
          pass(shaft, ray[0], ray[1]);
        }
      }
      final.uniforms.uRayFade.value = fade;
      final.render(renderer, target);
    },
    samples(n: number) {
      if (software || scene.samples === n) return;
      scene.samples = n;
      scene.dispose();
    },
    /** Keep the picture on screen as it is, so the next one can spread over it. */
    hold(x: number, y: number, straight = 0) {
      const turn = grade.uTurn.value;
      turn.z = 1;
      // A texture can't be read while it is being drawn into.
      final.uniforms.uBefore.value = null;
      final.render(renderer, before);
      final.uniforms.uBefore.value = before.texture;
      renderer.setRenderTarget(null);
      turn.set(x, y, straight ? .09 : 0, straight);
    },
    /** Begin on a blank sheet and let the first picture soak through. */
    paper(x: number, y: number) {
      renderer.setRenderTarget(before);
      renderer.setClearColor(new T.Color(.952, .936, .89), 1);
      renderer.clear();
      renderer.setClearColor(0, 1);
      renderer.setRenderTarget(null);
      grade.uTurn.value.set(x, y, 0, 0);
    },
    dispose() {
      [before, scene, half, ...mips, ...ups, ...ray].forEach(t => t.dispose());
      [brightPass, cut, downPass, upPass, shaft, final].forEach(p => p.material.dispose());
    },
  };
}

import * as T from "three";
import { Pass, shared } from "../island/globals";
import { ink, painted } from "../island/ink";

const frames = /* glsl */`
varying vec2 vUv;
uniform sampler2D uTop,uUnder,uNearTop,uNearUnder;
uniform float uMix;
uniform vec4 uFit; // scale, offset
uniform vec2 uDeep,uLean; // which of the two has depth, and how far the closest things slide
// Catmull-Rom in nine reads: a film a little smaller than the window stays crisp instead of going soft.
vec3 sharp(sampler2D s,vec2 uv){
  vec2 uGrid=vec2(textureSize(s,0)),p=uv*uGrid,c=floor(p-.5)+.5,f=p-c;
  vec2 a=f*(-.5+f*(1.-.5*f)),b=1.+f*f*(-2.5+1.5*f),d=f*(.5+f*(2.-1.5*f)),e=f*f*(-.5+.5*f),m=b+d;
  vec2 l=(c-1.)/uGrid,h=(c+2.)/uGrid,o=(c+d/m)/uGrid;
  vec3 r=textureLod(s,vec2(o.x,l.y),0.).rgb*m.x*a.y+textureLod(s,vec2(l.x,o.y),0.).rgb*a.x*m.y+textureLod(s,o,0.).rgb*m.x*m.y
    +textureLod(s,vec2(h.x,o.y),0.).rgb*e.x*m.y+textureLod(s,vec2(o.x,h.y),0.).rgb*m.x*e.y;
  return clamp(r/(m.x*a.y+a.x*m.y+m.x*m.y+e.x*m.y+m.x*e.y),0.,1.);
}
// Look back from near to far until something in the picture is in the way: close things slide further than distant ones.
vec3 deep(sampler2D s,sampler2D near,vec2 p,vec2 w){
  float h=1.,was=1.,gap=1e-4;
  if(dot(uLean,uLean)>1e-9)for(int i=0;i<13;i++){
    float g=h-textureLod(near,p-uLean*h,0.).r;
    if(g<=0.){h=mix(was,h,gap/(gap-g));break;}
    was=h;gap=g;h-=1./12.;
  }
  vec2 q=p-uLean*max(h,0.),n=w*vec2(textureSize(s,0));
  float many=max(n.x,n.y);
  return many>1.02?textureLod(s,q,max(0.,log2(many)-.3)).rgb:sharp(s,q);
}
vec3 frame(vec2 uv){
  vec2 p=uv*uFit.xy+uFit.zw,w=fwidth(p);
  vec3 c=uDeep.x>.5?deep(uTop,uNearTop,p,w):sharp(uTop,p);
  if(uMix<1.)c=mix(uDeep.y>.5?deep(uUnder,uNearUnder,p,w):sharp(uUnder,p),c,uMix);
  return c;
}`;

/** Turns a finished frame back into light, with a rough guess at how far away everything is, for the ink painter. */
const plate = /* glsl */`
${frames}
uniform mat4 uUnproject;
uniform vec3 uEye,uAhead;
uniform vec2 uLens;
uniform float uDusk,uReach;
void main(){
  vec3 c=frame(vUv);
  // At dusk everything is lit red. Only what stays red with the light taken out gets the red ink.
  float side=max(c.g,c.b)/max(c.r,.02),tone=dot(c,vec3(.2627,.678,.0593));
  float red=(1.-smoothstep(mix(.35,.15,uDusk),mix(.48,.23,uDusk),side))*smoothstep(.03,.1,c.r);
  float glow=pow(clamp(max(c.g*1.9,c.b*3.6),0.,1.),.8);
  float light=mix(tone,glow,uDusk);
  c=mix(vec3(light),vec3(c.r*mix(1.,.85,uDusk),c.r*.12,c.r*.1),red);
  vec3 y=min(pow(c,vec3(2.2)),.97),a=2.36-2.26*y,b=.62*y-.03;
  gl_FragColor=vec4((b+sqrt(b*b+.56*a*y))/(2.*a),1.);
  vec4 far=uUnproject*vec4(vUv*2.-1.,1.,1.);
  vec3 way=normalize(far.xyz/far.w-uEye);
  float ground=way.y<-.004?-uEye.y/way.y:1e4;
  float d=min(ground,260.)*max(.1,dot(way,uAhead));
  if(uDeep.x>.5){ // a still knows how far everything is
    float n=textureLod(uNearTop,vUv*uFit.xy+uFit.zw,0.).r;
    d=uReach/max(n*n,1e-5);
    ground=d;
  }
  if(ground>(uDeep.x>.5?900.:320.)&&red<.5&&light>mix(.42,.5,uDusk))gl_FragDepth=1.;
  else gl_FragDepth=clamp((uLens.y-uLens.x*uLens.y/max(d,.3))/(uLens.y-uLens.x),0.,.9999);
}`;

const composite = /* glsl */`
${frames}
uniform sampler2D uNoise,uBefore;
uniform float uTime,uAspect,uInk,uGrit;
uniform vec3 uVeilColor;
uniform vec4 uVeil,uTurn;
uniform vec2 uPixel,uSize;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float sq(float x){return x*x;}
float sat(float x){return clamp(x,0.,1.);}
// Forms get an outline only where it is known how far away they are.
#define LINED mix(uDeep.y,uDeep.x,uMix)
${painted}
vec3 sheet(vec2 uv,vec2 q){
  vec3 c=inked(uv),paper=vec3(.952,.936,.89);
  vec2 p=uv*vec2(uAspect,1.);
  float n=texture2D(uNoise,p*.9).r*.6+texture2D(uNoise,p*3.7+.2).g*.4;
  float v=smoothstep(.47,.64,length(q*vec2(.9,.98))+.34*(n-.5));
  c=mix(c,paper,v*.85);
  return mix(c,paper,(1.-smoothstep(uVeil.y-uVeil.z,uVeil.y+uVeil.z*.5,uv.x+(n-.5)*.4))*uVeil.x);
}
void main(){
  vec2 uv=vUv,q=uv-.5;
  vec3 c;
  if(uInk>.5)c=sheet(uv,q);
  else{
    c=frame(uv);
    // A bank of mist behind the words. Its edge is torn like the clouds.
    vec2 w=uv*vec2(uAspect,1.);
    float n=texture2D(uNoise,w*.23+vec2(-uTime*.004,0.)).r*.65+texture2D(uNoise,w*.71+vec2(-uTime*.009,.2)).r*.35;
    float m=1.-smoothstep(uVeil.y-uVeil.z,uVeil.y+uVeil.z*.55,uv.x+(n-.5)*.34);
    float menu=(1.-smoothstep(.03,.2,1.-uv.y+(n-.5)*.16))*uVeil.w;
    c=mix(c,uVeilColor*(.96+.08*n),1.-(1.-m*uVeil.x)*(1.-menu));
    c+=(h(floor(gl_FragCoord.xy/uPixel)+fract(uTime*7.13)*413.)-.5)*uGrit*(1.-.5*c);
  }
  if(uTurn.z<1.){
    // The new look spreads like ink dropped on wet paper.
    vec2 p=uv*vec2(uAspect,1.),o=uTurn.xy*vec2(uAspect,1.);
    float n=texture2D(uNoise,p*.42).r*.6+texture2D(uNoise,p*1.6+.2).g*.28+texture2D(uNoise,p*5.3).r*.12;
    float d=mix(length(p-o)/length(vec2(uAspect,1.)),mix(uv.x,1.-uv.x,step(.5,uTurn.x)),uTurn.w)+(n-.5)*.42;
    float edge=uTurn.z*1.5-.24,m=1.-smoothstep(edge-.018,edge+.018,d);
    float rim=(1.-smoothstep(0.,.055,abs(d-edge)))*(1.-uTurn.z*.6);
    c=mix(texture2D(uBefore,uv).rgb,c,m)*(1.-rim*.5);
  }
  gl_FragColor=vec4(c,1.);
}`;

/** Puts the film on screen: fitted to the window, misted behind the words, or painted in ink. */
export function picture(renderer: T.WebGLRenderer) {
  const scene = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, depthTexture: new T.DepthTexture(4, 4) }), before = new T.WebGLRenderTarget(4, 4, { depthBuffer: false });
  const sumi = ink(renderer, scene), none = () => ({ value: null as T.Texture | null });
  const film = {
    uTop: none(), uUnder: none(), uNearTop: none(), uNearUnder: none(), uMix: { value: 1 }, uFit: { value: new T.Vector4(1, 1, 0, 0) },
    uDeep: { value: new T.Vector2() }, uLean: { value: new T.Vector2() },
  };
  const look = {
    uVeil: { value: new T.Vector4(0, .33, .4, 0) }, uVeilColor: { value: new T.Vector3() }, uInk: { value: 0 }, uGrit: { value: .03 },
    /** The last look, on its way out: origin, progress, and how straight the edge is. */
    uTurn: { value: new T.Vector4(.5, .5, 1, 0) },
  };
  const ahead = { value: new T.Vector3() }, dusk = { value: 0 }, reach = { value: 1 };
  const lit = new Pass({ uniforms: { ...film, uUnproject: sumi.uniforms.uUnproject, uEye: sumi.uniforms.uEye, uLens: sumi.uniforms.uLens, uAhead: ahead, uDusk: dusk, uReach: reach }, fragmentShader: plate, depthTest: true, depthWrite: true, depthFunc: T.AlwaysDepth });
  const final = new Pass({
    uniforms: { ...film, ...look, ...sumi.uniforms, uNoise: shared.uNoise, uTime: shared.uTime, uAspect: { value: 1 }, uPixel: { value: new T.Vector2(1, 1) }, uSize: { value: new T.Vector2(1, 1) }, uBefore: { value: before.texture as T.Texture | null } },
    fragmentShader: composite,
  });
  for (const pass of [final, lit]) pass.prepare(renderer);
  return {
    film, look, dusk, reach,
    resize(w: number, h: number) {
      scene.setSize(w, h);
      before.setSize(w, h);
      sumi.resize(w, h);
      final.uniforms.uAspect.value = w / h;
      final.uniforms.uPixel.value.setScalar(Math.max(1, h / 1080));
      final.uniforms.uSize.value.set(w, h);
    },
    render(camera: T.PerspectiveCamera) {
      if (look.uInk.value > .5) {
        sumi.uniforms.uLens.value.set(camera.near, camera.far);
        sumi.uniforms.uUnproject.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse);
        sumi.uniforms.uEye.value.setFromMatrixPosition(camera.matrixWorld);
        camera.getWorldDirection(ahead.value);
        lit.render(renderer, scene);
        sumi.render(camera, 1);
      }
      final.render(renderer, null);
    },
    /** Keeps the picture on screen as it is, so the next one can spread over it. */
    hold(x: number, y: number, straight = 0) {
      const turn = look.uTurn.value;
      turn.z = 1;
      final.uniforms.uBefore.value = null;
      final.render(renderer, before);
      final.uniforms.uBefore.value = before.texture;
      renderer.setRenderTarget(null);
      turn.set(x, y, straight ? .09 : 0, straight);
    },
    /** Begins on a blank sheet and lets the first picture soak through. */
    paper(x: number, y: number) {
      renderer.setRenderTarget(before);
      renderer.setClearColor(new T.Color(.952, .936, .89), 1);
      renderer.clear();
      renderer.setRenderTarget(null);
      look.uTurn.value.set(x, y, 0, 0);
    },
    dispose() { sumi.dispose(); scene.dispose(); before.dispose(); lit.material.dispose(); final.material.dispose(); },
  };
}

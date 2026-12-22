import * as T from "three";
import { common } from "./glsl";
import { clamp, mix, Pass, shared, smooth } from "./globals";

const cells = 384, cell = .8, span = cells * cell;

/**
 * Everything rooted in the ground is a weight on a spring. The wind pushes, the stem gives, then swings
 * back past upright and settles. Two textures that travel with the camera hold how far each patch has bent
 * and how fast it is moving: one for grass and flowers, a slower one for branches.
 */
export function breeze(renderer: T.WebGLRenderer) {
  const make = () => new T.WebGLRenderTarget(cells, cells, {
    count: 2, type: T.HalfFloatType, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping,
  });
  let now = make(), next = make(), fresh = true;
  const light = { value: null as T.Texture | null }, heavy = { value: null as T.Texture | null };
  const corner = { value: new T.Vector2() }, last = { value: new T.Vector2() }, step = { value: 0 };
  const pass = new Pass({
    uniforms: { ...shared, uLight: light, uHeavy: heavy, uCorner: corner, uLast: last, uStep: step },
    fragmentShader: `
      layout(location=1) out vec4 oHeavy;
      ${common}
      uniform sampler2D uLight,uHeavy;
      uniform vec2 uCorner,uLast;
      uniform float uStep;
      vec4 swing(vec4 s,vec2 target,float w,float damp){
        // The damped spring solved exactly, so 40 and 240 frames a second move alike.
        float d=w*sqrt(1.-damp*damp),e=exp(-damp*w*uStep),c=cos(d*uStep),n=sin(d*uStep)/d;
        vec2 x=s.xy-target,v=s.zw;
        return vec4(target+e*(x*c+(v+damp*w*x)*n),e*(v*c-(damp*w*v+w*w*x)*n));
      }
      void main(){
        vec2 id=floor(gl_FragCoord.xy),at=uCorner+mod(id-uCorner,${cells}.),p=(at+.5)*${cell};
        vec2 wind=windAt(p),side=vec2(-uWind.y,uWind.x);
        // Gusts veer a little as they pass, so a field never leans in one straight line.
        float veer=textureLod(uNoise,(p-uWindOffset*.9)*.017+.6,2.).r-.5;
        vec2 push=uWind.xy*wind.x+side*veer*wind.x*1.7;
        vec2 ring=p-uGust.xy;
        push+=normalize(ring+1e-3)*windCall(p)*.5;
        for(int i=4;i<6;i++){
          vec4 t=uTouch[i];
          vec2 v=p-t.xy;
          push+=v*inversesqrt(dot(v,v)+.6)*t.w*exp(-dot(v,v)/(t.z*t.z*1.4))*.9;
        }
        vec2 old=at-uLast;
        bool known=uStep>0.&&min(old.x,old.y)>=0.&&max(old.x,old.y)<${cells}.;
        gl_FragColor=known?swing(texelFetch(uLight,ivec2(id),0),push,6.1,.2):vec4(push,0.,0.);
        oHeavy=known?swing(texelFetch(uHeavy,ivec2(id),0),push,2.7,.17):vec4(push,0.,0.);
      }`,
  });
  return {
    /** Forget how everything was moving and stand it in today's wind. */
    settle() { fresh = true; },
    update(x: number, z: number, dt: number) {
      if (!dt && !fresh) return;
      last.value.copy(corner.value);
      corner.value.set(Math.floor(x / cell) - cells / 2, Math.floor(z / cell) - cells / 2);
      step.value = fresh ? 0 : dt;
      fresh = false;
      [light.value, heavy.value] = now.textures;
      pass.render(renderer, next);
      renderer.setRenderTarget(null);
      [now, next] = [next, now];
      [shared.uSway.value, shared.uSwayHeavy.value] = now.textures;
      shared.uSwayBox.value.set((corner.value.x + cells / 2) * cell, (corner.value.y + cells / 2) * cell, span / 2, span);
    },
    dispose() { now.dispose(); next.dispose(); pass.material.dispose(); },
  };
}

const n = 128;
let grain: Float32Array | undefined;

/** Keeps a small copy of the wind's noise, so cloth on the processor feels the same gusts as the grass around it. */
export function listen(renderer: T.WebGLRenderer, texture: T.Texture) {
  const small = new T.WebGLRenderTarget(n, n, { depthBuffer: false });
  const copy = new Pass({ uniforms: { uMap: { value: texture } }, fragmentShader: "varying vec2 vUv;uniform sampler2D uMap;void main(){gl_FragColor=textureLod(uMap,vUv,2.);}" });
  copy.render(renderer, small);
  const bytes = new Uint8Array(n * n * 4);
  renderer.readRenderTargetPixels(small, 0, 0, n, n, bytes);
  renderer.setRenderTarget(null);
  grain = Float32Array.from(bytes, b => b / 255);
  small.dispose();
  copy.material.dispose();
}

/** One channel of that noise, blended between its neighbours. */
export function hiss(u: number, v: number, channel: 0 | 1) {
  if (!grain) return .5;
  const x = (u - Math.floor(u)) * n, y = (v - Math.floor(v)) * n, i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j;
  const a = (i % n + j % n * n) * 4 + channel, b = ((i + 1) % n + j % n * n) * 4 + channel, c = (i % n + (j + 1) % n * n) * 4 + channel, d = ((i + 1) % n + (j + 1) % n * n) * 4 + channel;
  return mix(mix(grain[a], grain[b], f), mix(grain[c], grain[d], f), g);
}

/** The strength of the wind at a spot, as `windAt` works it out on the graphics card. */
export function gustAt(x: number, z: number) {
  const { uWindOffset: { value: o }, uWind: { value: w }, uGust: { value: g } } = shared;
  const broad = hiss((x - o.x) * .0062, (z - o.y) * .0062, 0), fine = hiss((x - o.x) * .024 + .31, (z - o.y) * .024 + .17, 0);
  const wave = smooth(.35, .73, broad * .73 + fine * .27), paw = smooth(.42, .78, hiss((x - o.x * 1.24) * .0088, (z - o.y * 1.24) * .0088, 1));
  const ring = Math.hypot(x - g.x, z - g.y) - g.z * 34;
  return w.z * (.16 + .72 * wave + .74 * wave * paw) + clamp(g.w * Math.exp(-ring * ring * .006)) * .63;
}

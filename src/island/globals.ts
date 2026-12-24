import * as T from "three";

const u = <V>(value: V) => ({ value });

/** One uniform bag shared by every material, so a palette change reaches the whole island at once. */
export const shared = {
  uTime: u(0),
  uWindOffset: u(new T.Vector2()),
  uWindTrail: u(Array.from({ length: 18 }, () => new T.Vector2())),
  uNoise: u<T.Texture | null>(null),
  uClump: u<T.Texture | null>(null),
  uSunDir: u(new T.Vector3(0, .3, -1).normalize()),
  uSunColor: u(new T.Color()),
  uZenith: u(new T.Color()),
  uHorizon: u(new T.Color()),
  uGlow: u(new T.Color()),
  uSkyAmb: u(new T.Color()),
  uGroundAmb: u(new T.Color()),
  uFogTint: u(new T.Color()),
  uFog: u(new T.Vector4(.01, .12, 4, .001)),
  uSkyShape: u(new T.Vector4(3, 4, 1, 0)),
  uWind: u(new T.Vector4(1, 0, .6, 0)),
  uSway: u<T.Texture | null>(null),
  uSwayHeavy: u<T.Texture | null>(null),
  uSwayBox: u(new T.Vector4(0, 0, 150, 300)),
  uInked: u(0),
  uDapple: u(new T.Vector4(.7, 0, 0, 0)),
  uGust: u(new T.Vector4(0, 0, 99, 0)),
  uTouch: u(Array.from({ length: 6 }, () => new T.Vector4(0, 0, 1, 0))),
  uWorld: u(1024),
  uFieldReach: u(132),
  uStemReach: u(95),
  uLand: u<T.Texture | null>(null),
  uTip: u<T.Texture | null>(null),
  uRoot: u<T.Texture | null>(null),
  uSoil: u<T.Texture | null>(null),
  uKind: u<T.Texture | null>(null),
  uShadow: u<T.Texture | null>(null),
  uShadowMatrix: u(new T.Matrix4()),
  uShadowInfo: u(new T.Vector4(1 / 2048, 1, .75, .98)),
  uLamps: u(Array.from({ length: 8 }, () => new T.Vector4())),
  uLampCount: u(0),
  uLampColor: u(Array.from({ length: 8 }, () => new T.Color(0, 0, 0))),
};

export type Shared = typeof shared;

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const smooth = (a: number, b: number, x: number) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
/** Frame-rate independent approach to a target. */
export const approach = (rate: number, dt: number) => 1 - Math.exp(-rate * dt);

export function dice(seed: number) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const fullscreen = new T.BufferGeometry()
  .setAttribute("position", new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3))
  .setAttribute("uv", new T.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
fullscreen.boundingSphere = new T.Sphere(new T.Vector3(), Infinity);

export const flat = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);

/** Draws one shader over a target. */
export class Pass {
  readonly scene = new T.Scene();
  readonly material: T.ShaderMaterial;
  constructor(params: T.ShaderMaterialParameters) {
    this.material = new T.ShaderMaterial({
      depthTest: false, depthWrite: false, toneMapped: false,
      vertexShader: "varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}",
      ...params,
    });
    const mesh = new T.Mesh(fullscreen, this.material);
    mesh.frustumCulled = false;
    this.scene.add(mesh);
  }
  get uniforms() { return this.material.uniforms; }
  /** Has the graphics card get ready for it, so the first time doesn't take longer than the others. */
  prepare(renderer: T.WebGLRenderer) { renderer.compile(this.scene, flat); }
  render(renderer: T.WebGLRenderer, target: T.WebGLRenderTarget | null) {
    renderer.setRenderTarget(target);
    renderer.render(this.scene, flat);
  }
}

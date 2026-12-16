import * as T from "three";

export const smooth = (a: number, b: number, x: number) => T.MathUtils.smoothstep(x, a, b);
export const mix = T.MathUtils.lerp;

// Deterministic placement keeps the same silhouette when the renderer restarts.
export function dice(seed: number) {
  return () => {
    seed = Math.imul(seed, 1664525) + 1013904223 | 0;
    return (seed >>> 0) / 4294967296;
  };
}

export function uniforms() {
  return {
    uTime: { value: 0 },
    uPath: { value: 0 },
    uAspect: { value: 1 },
    uMouse: { value: new T.Vector2(.5, .5) },
    uBreeze: { value: 0 },
    uTouch: { value: 0 },
    uRush: { value: 0 },
    uDusk: { value: 0 },
    uLake: { value: 0 },
    uHorizon: { value: 0.5 },
    uSkyPan: { value: 0 },
    uScale: { value: 1 },
    uMirror: { value: 0 },
    uPaper: { value: new T.Texture() },
    uValley: { value: new T.Texture() },
  };
}
export type Air = ReturnType<typeof uniforms>;

export function quad(uniforms: Record<string,T.IUniform>, fragmentShader: string) {
  const mesh = new T.Mesh(new T.PlaneGeometry(2,2), new T.ShaderMaterial({
    uniforms,
    vertexShader: `
      varying vec2 vUv;
      void main(){
        vUv=uv;
        gl_Position=vec4(position.xy, .99999, 1.);
      }
    `,
    fragmentShader, depthTest:false, depthWrite:false,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = -10;
  return mesh;
}

export const atmosphere = `
  uniform float uTime, uPath, uAspect, uBreeze, uTouch, uRush, uDusk, uLake;
  uniform float uHorizon, uSkyPan, uScale, uMirror;
  uniform vec2 uMouse;
  uniform sampler2D uPaper, uValley;
  float sq(float k) { return k*k; }
  float bell(vec2 v) { return exp(-dot(v,v)); }
  vec4 harbourMist(vec3 c) {
    float density=smoothstep(0.,.535,uLake);
    c=mix(vec3(.93,.936,.902),c,density);
    return vec4(c*c,density);
  }
  vec2 cursor(vec4 clip) {
    return (clip.xy / max(.01,clip.w) * .5 + .5 - uMouse) * vec2(uAspect,1.);
  }
`;

// A single draw call for an entire canopy or hillside. Only the roots and
// variation per plant are uploaded; the GPU bends the shared strip in place.
export function instances(plane: T.PlaneGeometry, roots: number[], traits: number[], mat: T.Material) {
  const geo = new T.InstancedBufferGeometry();
  geo.index = plane.index;
  geo.setAttribute("position", plane.attributes.position);
  geo.setAttribute("uv", plane.attributes.uv);
  geo.setAttribute("root", new T.InstancedBufferAttribute(new Float32Array(roots), 3));
  geo.setAttribute("trait", new T.InstancedBufferAttribute(new Float32Array(traits), 4));
  geo.instanceCount = roots.length / 3;
  const mesh = new T.Mesh(geo, mat);
  mesh.frustumCulled = false;
  return mesh;
}

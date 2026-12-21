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
  vec4 harbourMist(vec3 c, float depth) {
    float mist=.035+.38*smoothstep(18.,70.,depth);
    c=mix(c,vec3(.93,.936,.902),mist);
    return vec4(c*c,1.);
  }
  vec2 cursor(vec4 clip) {
    return (clip.xy / max(.01,clip.w) * .5 + .5 - uMouse) * vec2(uAspect,1.);
  }
`;

// Software WebGL pays a high cost for each tiny instance. Give it the same
// shader inputs in one indexed batch, expanded once rather than every frame.
function batch(plane: T.PlaneGeometry, roots: number[], traits: number[]) {
  const geometry = new T.BufferGeometry();
  const count = roots.length / 3;
  const { position, uv } = plane.attributes;
  const faces = plane.index!.array;
  const vertices = position.count * count;
  const indices = new Uint32Array(faces.length * count);
  const xyz = new Float32Array(vertices * 3), st = new Float32Array(vertices * 2);
  const root = new Float32Array(vertices * 3), trait = new Float32Array(vertices * 4);
  for (let i=0; i<count; i++) {
    const start = i * position.count;
    xyz.set(position.array, start * 3);
    st.set(uv.array, start * 2);
    for (let j=0; j<faces.length; j++) indices[i*faces.length+j] = start + faces[j];
    for (let j=start; j<start+position.count; j++) {
      for (let k=0; k<3; k++) root[j*3+k] = roots[i*3+k];
      for (let k=0; k<4; k++) trait[j*4+k] = traits[i*4+k];
    }
  }
  geometry.setIndex(new T.BufferAttribute(indices, 1));
  geometry.setAttribute("position", new T.BufferAttribute(xyz, 3));
  geometry.setAttribute("uv", new T.BufferAttribute(st, 2));
  geometry.setAttribute("root", new T.BufferAttribute(root, 3));
  geometry.setAttribute("trait", new T.BufferAttribute(trait, 4));
  return geometry;
}

export function instances(plane: T.PlaneGeometry, roots: number[], traits: number[], mat: T.Material, software=false) {
  if (software) {
    const mesh = new T.Mesh(batch(plane, roots, traits), mat);
    mesh.frustumCulled = false;
    return mesh;
  }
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

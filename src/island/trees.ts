import * as T from "three";
import { common, lamps, shadowed, shadowedVertex } from "./glsl";
import { leafKinds } from "./foliage";
import { dice, mix, shared } from "./globals";
import type { Land } from "./land";

export type Species = typeof leafKinds[number];

type Habit = {
  trunk: [height: number, radius: number]; lean: number; twist: number;
  limbs: number; from: number; reach: [number, number]; rise: [number, number]; droop: number;
  forks: number; pad: [width: number, height: number]; cards: number; card: [number, number];
  bark: string; light: string; dark: string;
};

const habits: Record<Exclude<Species, "bamboo" | "cedar">, Habit> = {
  maple: {
    trunk: [3, .44], lean: .7, twist: .8, limbs: 12, from: .4, reach: [3.4, 6], rise: [.2, 1.2], droop: .46,
    forks: 4, pad: [1.62, .5], cards: 84, card: [.3, .56], bark: "#33262a", light: "#ff3f1c", dark: "#5c0a12",
  },
  sakura: {
    trunk: [2.3, .44], lean: .7, twist: .6, limbs: 9, from: .5, reach: [3.6, 5.8], rise: [.4, 1.1], droop: .75,
    forks: 4, pad: [1.7, .62], cards: 90, card: [.34, .6], bark: "#3b2f31", light: "#ffe3ea", dark: "#e39ab4",
  },
  ginkgo: {
    trunk: [8.6, .36], lean: .25, twist: .16, limbs: 17, from: .22, reach: [1.7, 3.6], rise: [.5, .9], droop: .16,
    forks: 1, pad: [1.35, .98], cards: 46, card: [.5, .82], bark: "#5a4c3e", light: "#ffcf2e", dark: "#d18a10",
  },
  pine: {
    trunk: [4.6, .34], lean: 1.4, twist: .9, limbs: 9, from: .38, reach: [1.7, 3.6], rise: [.02, .3], droop: .1,
    forks: 2, pad: [1.15, .3], cards: 46, card: [.5, .78], bark: "#463229", light: "#6f8f4e", dark: "#22402e",
  },
};

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);

class Wood {
  position: number[] = []; normal: number[] = []; uv: number[] = []; index: number[] = [];
  /** A tapering tube with a little grain in its cross-section. */
  tube(path: T.Vector3[], r0: number, r1: number, sides: number, steps: number, rand: () => number, power = 1, gnarl = .1) {
    const curve = new T.CatmullRomCurve3(path), first = this.position.length / 3;
    let axis = V(1, 0, .13).normalize(), length = 0, previous = path[0];
    const phase = rand() * 6;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps, at = curve.getPoint(t), along = curve.getTangent(t);
      length += at.distanceTo(previous);
      previous = at;
      const across = V().crossVectors(along, axis).normalize();
      axis = V().crossVectors(across, along).normalize();
      const r = mix(r0, r1, t ** power);
      for (let j = 0; j <= sides; j++) {
        const a = j / sides * Math.PI * 2, w = r * (1 + gnarl * Math.sin(a * 3 + length * 1.7 + phase) + gnarl * .7 * Math.sin(a * 5 - length * 2.6));
        const n = axis.clone().multiplyScalar(Math.cos(a)).addScaledVector(across, Math.sin(a));
        this.position.push(at.x + n.x * w, at.y + n.y * w, at.z + n.z * w);
        this.normal.push(n.x, n.y, n.z);
        this.uv.push(j / sides * Math.max(1, Math.round(r0 * 7)), length * .5);
        if (i && j) {
          const b = first + i * (sides + 1) + j, c = b - sides - 1;
          this.index.push(c - 1, b - 1, b, b, c, c - 1);
        }
      }
    }
    return curve;
  }
  build() {
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(this.position, 3));
    g.setAttribute("normal", new T.Float32BufferAttribute(this.normal, 3));
    g.setAttribute("uv", new T.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.index);
    return g;
  }
}

class Leaves {
  position: number[] = []; corner: number[] = []; normal: number[] = []; trait: number[] = []; index: number[] = [];
  card(p: T.Vector3, n: T.Vector3, size: number, light: number, rand: () => number) {
    const k = this.position.length / 3, turn = rand() * 6.2832, pick = Math.floor(rand() * 4) + rand() * .99;
    for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      this.position.push(p.x, p.y, p.z);
      this.corner.push(x, y);
      this.normal.push(n.x, n.y, n.z);
      this.trait.push(size, turn, pick, light);
    }
    this.index.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  /** The span of the crown, so light falls across the whole tree. */
  low = 0; high = 1;
  private lift(y: number) { return Math.min(1, Math.max(0, (y - this.low) / (this.high - this.low))); }
  pad(center: T.Vector3, w: number, h: number, count: number, size: [number, number], rand: () => number) {
    const sprays = Math.max(5, Math.round(count / 9));
    for (let i = 0; i < sprays; i++) {
      const a = i * 2.39996 + rand() * .8, r = Math.sqrt((i + .5) / sprays) * (.86 + .3 * rand());
      const dome = Math.sqrt(Math.max(0, 1 - Math.min(1, r * r))), level = dome * (.25 + .85 * rand()) - .3 * rand();
      const spread = w * (.2 + .12 * rand()), each = Math.round(count / sprays * (.7 + .6 * rand()));
      for (let k = 0; k < each; k++) {
        const b = rand() * Math.PI * 2, q = Math.sqrt(rand()) * spread, y = level * h - q * q / w * .55 + (rand() - .5) * h * .3;
        const p = V(Math.cos(a) * r * w + Math.cos(b) * q, y, Math.sin(a) * r * w + Math.sin(b) * q);
        const n = V(p.x / w * .75, .55 + y / h * .5, p.z / w * .75).normalize();
        const high = Math.min(1, Math.max(0, (y / h + .55) / 1.5)) * .6 + this.lift(p.y + center.y) * .4;
        this.card(p.add(center), n, mix(size[0], size[1], rand()) * (q > spread * .75 ? .82 : 1), mix(.26, 1, high) * mix(.72, 1.1, rand()), rand);
      }
    }
  }
  build() {
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(this.position, 3));
    g.setAttribute("corner", new T.Float32BufferAttribute(this.corner, 2));
    g.setAttribute("normal", new T.Float32BufferAttribute(this.normal, 3));
    g.setAttribute("trait", new T.Float32BufferAttribute(this.trait, 4));
    // In random order, so drawing only the first part thins the crown evenly.
    const cards = this.index.length / 6, order = Array.from({ length: cards }, (_, i) => i), rand = dice(cards);
    for (let i = cards - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
    g.setIndex(order.flatMap(i => this.index.slice(i * 6, i * 6 + 6)));
    return g;
  }
}

export type Form = { wood: T.BufferGeometry; leaves: T.BufferGeometry };

export function grow(species: Species, seed: number, detail = 1): Form {
  const rand = dice(seed), wood = new Wood(), leaves = new Leaves();
  if (species === "bamboo") {
    const height = 9 + rand() * 4, lean = V((rand() - .5) * 2.2, 0, (rand() - .5) * 2.2), r = .05 + rand() * .025;
    const path = [0, .3, .6, .85, 1].map(t => V(lean.x * t ** 2.6, height * (t - .04 * t ** 4), lean.z * t ** 2.6).add(V(0, -.2, 0)));
    const curve = wood.tube(path, r, r * .3, 7, 14, rand, 1.3, 0);
    for (let i = 0; i < 46 * detail; i++) {
      const t = .4 + .6 * rand() ** .8, at = curve.getPoint(t), a = rand() * 6.28, l = (.35 + rand() * .95) * (1.25 - t * .55);
      const p = V(Math.cos(a) * l, -.1 - l * .22 + rand() * .3, Math.sin(a) * l).add(at);
      leaves.card(p, V(Math.cos(a) * .6, .75, Math.sin(a) * .6).normalize(), .42 + rand() * .36, .5 + .55 * rand(), rand);
    }
    return { wood: wood.build(), leaves: leaves.build() };
  }
  if (species === "cedar") {
    const height = 15 + rand() * 7, r = .3 + rand() * .1;
    const path = [0, .35, .7, 1].map(t => V(Math.sin(t * 3 + seed) * .18, height * t - .3, Math.cos(t * 2.3 + seed) * .18));
    const distant = detail < .4;
    const curve = wood.tube(path, r * 1.2, .03, distant ? 5 : 9, distant ? 5 : 12, rand, .8, .06);
    const n = 200 * detail;
    for (let i = 0; i < n; i++) {
      const k = i / n, t = .24 + .76 * k, a = i * 2.39996 + rand(), spread = mix(2.7, .12, k ** .82) * (.45 + .55 * rand());
      const p = V(Math.cos(a) * spread, -.28 * spread + rand() * .2, Math.sin(a) * spread).add(curve.getPoint(t));
      const size = mix(.95, .46, k) * (.8 + .4 * rand()) * (distant ? 1.82 : 1);
      leaves.card(p, V(Math.cos(a) * .75, .55, Math.sin(a) * .75).normalize(), size, mix(.4, 1, spread / mix(2.7, .3, k)) * (.8 + .3 * rand()), rand);
    }
    return { wood: wood.build(), leaves: leaves.build() };
  }

  const h = habits[species], [height, radius] = h.trunk;
  const a0 = rand() * 6.28;
  const trunk = [0, .28, .55, .8, 1].map((t, i) => V(
    Math.cos(a0) * h.lean * t * t + (i % 4 ? Math.sin(t * 5 + seed) * h.twist * .3 : 0), height * t - (i ? 0 : .3),
    Math.sin(a0) * h.lean * t * t + (i % 4 ? Math.cos(t * 4.2 + seed) * h.twist * .3 : 0)));
  const stem = wood.tube(trunk, radius * 1.12, species === "ginkgo" ? .05 : radius * .55, 12, 18, rand, .75, .11);
  for (let i = 0; i < 6; i++) { // roots
    const a = i / 6 * 6.28 + rand() * .7, l = radius * (2.3 + rand() * 1.6);
    wood.tube([V(0, radius * .9, 0), V(Math.cos(a) * l * .42, radius * .5, Math.sin(a) * l * .42), V(Math.cos(a) * l, -.16, Math.sin(a) * l)], radius * .5, radius * .1, 7, 6, rand);
  }
  const pads: [T.Vector3, number][] = [];
  for (let i = 0; i < h.limbs; i++) {
    const k = i / Math.max(1, h.limbs - 1), t = mix(h.from, 1, k ** .9), a = a0 + i * 2.39996 + (rand() - .5) * .5;
    const tall = species === "ginkgo";
    const reach = mix(h.reach[0], h.reach[1], rand()) * (tall ? mix(1.05, .34, k ** 1.5) * mix(.75, 1, Math.min(1, k * 6)) : mix(1, .58, k * k));
    const rise = mix(h.rise[0], h.rise[1], tall ? k : .25 + .75 * k * (.7 + .3 * rand()));
    const at = stem.getPoint(t), d = V(Math.cos(a), 0, Math.sin(a)), s = V(-d.z, 0, d.x);
    const bend = (rand() - .5) * 2.4;
    const point = (q: number) => at.clone().addScaledVector(d, reach * q).addScaledVector(s, bend * Math.sin(q * 2.6) * reach * .2)
      .add(V(0, reach * (rise * 1.45 * q - (rise * .62 + h.droop * .3) * q * q), 0));
    const r = radius * mix(.4, .2, k) * (tall ? .7 : 1);
    const limb = wood.tube([0, .25, .5, .75, 1].map(point), r, .025, 8, 11, rand, .8, .08);
    const flat = tall ? mix(1.15, .6, k) : 1;
    pads.push([limb.getPoint(.97).add(V(0, .12, 0)), flat * mix(.8, 1.12, rand())]);
    if (!tall || k < .8) pads.push([limb.getPoint(.64).add(V(0, h.pad[1] * .55, 0)), flat * mix(.6, .85, rand())]);
    for (let f = 0; f < h.forks; f++) {
      const q = .4 + .5 * (f + rand() * .6) / h.forks, side = f % 2 ? 1 : -1, b = a + side * (.55 + rand() * .6), l = reach * mix(.3, .5, rand());
      const root = limb.getPoint(q), e = V(Math.cos(b) * l, l * (rise * .5 + .06), Math.sin(b) * l).add(root);
      wood.tube([root, root.clone().lerp(e, .5).add(V(0, .12 * l, 0)), e], r * .42, .015, 6, 5, rand);
      pads.push([e.add(V(0, .1, 0)), flat * mix(.55, .95, rand())]);
    }
  }
  if (species !== "ginkgo") pads.push([stem.getPoint(1).add(V(0, species === "pine" ? .15 : height * .5, 0)), .9]);
  leaves.low = Math.min(...pads.map(([p]) => p.y)) - h.pad[1];
  leaves.high = Math.max(...pads.map(([p]) => p.y)) + h.pad[1];
  for (const [p, s] of pads) leaves.pad(p, h.pad[0] * s, h.pad[1] * s, Math.round(h.cards * detail * s), h.card, rand);
  return { wood: wood.build(), leaves: leaves.build() };
}

const branchWind = /* glsl */`
float bendBranch(inout vec4 c,vec2 root){
  float high=smoothstep(0.,12.,position.y);
  float wind=windAt(mix(root,c.xz,.62)).x;
  float scale=min(1.25,length(instanceMatrix[1].xyz));
  c.xz+=uWind.xy*wind*scale*(.18*sat(position.y*.16)+.36*high);
  return wind;
}`;

const leafVertex = (depth: boolean) => /* glsl */`
${common}${branchWind}${depth ? "" : shadowedVertex + lamps}
attribute vec2 corner;
attribute vec4 trait;
uniform float uPuff;
${depth ? "" : "uniform float uRow;uniform vec3 uLight,uDark;uniform float uThrough;varying vec3 vLit;varying vec4 vHaze;"}
varying vec2 vTex;
void main(){
  mat4 m=modelMatrix*instanceMatrix;
  vec4 c=m*vec4(position,1.);
  float grown=length(m[1].xyz);
  float wind=bendBranch(c,m[3].xz);
  float phase=trait.y+c.x*.7+c.z*.5;
  c.xz+=uWind.xy*(.022+.055*wind)*sin(uTime*1.7+phase);
  c.y+=.05*wind*sin(uTime*2.3+phase*1.3);
  vec4 v=viewMatrix*c;
  float a=trait.y+.16*wind*sin(uTime*(2.4+fract(trait.y))+phase);
  vec3 n=normalize(mat3(m)*normal);
  vec2 card=mat2(cos(a),sin(a),-sin(a),cos(a))*corner;
  // Near sprays follow the branch plane; distant tufts keep their full silhouette.
  float dist=length(v.xyz),near=1.-smoothstep(9.,36.,dist);
  vec2 slope=(mat3(viewMatrix)*n).xy;
  float fold=dot(card,slope)*near;
  v.xyz+=vec3(card-.36*fold*slope,-.76*fold)*trait.x*grown*uPuff*smoothstep(1.8,4.8,dist);
  vTex=vec2((floor(trait.z)+corner.x*.5+.5)*.25,corner.y*.5+.5);
  ${depth ? "" : `
  // A card is one tuft, so it takes one light. The painting on it carries the detail.
  float own=hash12(floor(m[3].xz*3.)+3.),light=trait.w,shade=shadowVertex(c.xyz+uSunDir*.55*grown);
  vec3 to=normalize(cameraPosition-c.xyz);
  float pick=fract(trait.z)-.5;
  vec3 albedo=mix(uDark,uLight,sat(light*.72+.4*pick+.22*(own-.5)))*1.25;
  // Sunlit tips turn to orange, the hollows between the pads stay deep.
  albedo*=mix(vec3(.62,.5,.62),vec3(1.05,1.28,1.),smoothstep(.35,1.05,light+.25*pick));
  // Blossom is painted in thinned red, like the seal.
  if(uInked>.5&&uRow>1.5&&uRow<2.5)albedo*=vec3(1.35,.5,.52);
  float d=sat(dot(n,uSunDir)*.62+.38),back=pow(sat(dot(-to,uSunDir)*.5+.5),4.);
  vec3 sun=uSunColor*(shade*d*d*.95+mix(.2,1.,shade)*back*uThrough*(.45+.75*light));
  vec3 amb=mix(uGroundAmb,uSkyAmb,n.y*.5+.5)*mix(.22,1.05,light);
  vLit=albedo*(sun+amb+lampLight(c.xyz,n)*1.3)*(1.+.16*fold);
  vHaze=vec4(airTint(-to),airDepth(c.xyz));`}
  gl_Position=projectionMatrix*v;
}`;

const leafFragment = /* glsl */`
uniform sampler2DArray uLeaves;
uniform float uRow;
varying vec2 vTex;
varying vec3 vLit;
varying vec4 vHaze;
void main(){
  vec4 t=texture(uLeaves,vec3(vTex,uRow));
  // Fine needles occupy a smaller fraction of a pixel on a distant ridge.
  float far=smoothstep(45.,145.,1./gl_FragCoord.w),cut=mix(.32,.13,far);
  if(t.a<cut)discard;
  vec3 tint=t.rgb/t.a;
  gl_FragColor=vec4(mix(vLit*tint*tint,vHaze.rgb,vHaze.a),smoothstep(cut,cut+.28,t.a));
}`;

const woodVertex = /* glsl */`
${common}${branchWind}
varying vec3 vN,vWorld;
varying vec2 vUv;
void main(){
  mat4 m=modelMatrix*instanceMatrix;
  vec4 c=m*vec4(position,1.);
  bendBranch(c,m[3].xz);
  vWorld=c.xyz;
  vN=normalize(mat3(m)*normal);
  vUv=uv;
  gl_Position=projectionMatrix*viewMatrix*c;
}`;

const woodFragment = /* glsl */`
${common}${shadowed}${lamps}
uniform vec3 uBark;
uniform float uSmoothBark;
varying vec3 vN,vWorld;
varying vec2 vUv;
void main(){
  vec4 g=texture2D(uNoise,vUv*vec2(.16,.09)),f=texture2D(uNoise,vUv*vec2(.9,.21)+.3);
  float ridge=mix(smoothstep(.02,.5,f.b),1.,uSmoothBark);
  vec3 n=normalize(vN+vec3(f.r-.5,0.,f.g-.5)*.9*(1.-uSmoothBark));
  vec3 albedo=uBark*(.45+.75*ridge)*(.7+.6*g.r);
  if(uSmoothBark>.5){float ring=fract(vUv.y*1.15);albedo*=mix(.55,1.,smoothstep(0.,.045,ring))*(1.+.5*smoothstep(.08,.045,ring)*step(.045,ring));}
  else albedo=mix(albedo,vec3(.1,.13,.055),.5*sat(n.y*1.2)*smoothstep(.45,.7,g.g));
  float shade=shadowAt(vWorld,2.);
  vec3 eye=normalize(cameraPosition-vWorld);
  float rim=pow(1.-sat(dot(n,eye)),3.)*sat(dot(-eye,uSunDir)*.5+.5);
  vec3 c=albedo*(uSunColor*shade*(sat(dot(n,uSunDir)*.85+.15)+rim*.7)+mix(uGroundAmb,uSkyAmb,n.y*.5+.5)*.8+lampLight(vWorld,n));
  gl_FragColor=vec4(air(c,vWorld),1.);
}`;

const hollow = "void main(){gl_FragColor=vec4(1.);}";
const depthLeaf = `uniform sampler2DArray uLeaves;uniform float uRow;varying vec2 vTex;void main(){if(texture(uLeaves,vec3(vTex,uRow)).a<.45)discard;gl_FragColor=vec4(1.);}`;

export type Grove = { group: T.Group; shade: T.Mesh[]; thin(share: number): void };

/** Stands above the meadows and along the outer rim. They belong to the
 * island, not a stop, so the skyline survives handing over to another site. */
export function woodland(land: Land, leaves: T.Texture) {
  const group = new T.Group(), rand = dice(375), form = grow("cedar", 88, .22);
  const sectors = Array.from({ length: 16 }, (): T.Matrix4[] => []);
  for (let i = 0; i < 180; i++) {
    const a = rand() * Math.PI * 2, inner = i % 3 === 0;
    const radius = inner ? 130 + rand() * 46 : 348 + rand() * 76;
    const trees = 6 + Math.floor(rand() * 11), size = .28 + rand() * .37;
    const sector = sectors[Math.floor(a * 8 / (Math.PI * 2)) + (inner ? 0 : 8)];
    for (let j = 0; j < trees; j++) {
      const angle = a + (rand() - .5) * 42 / radius, r = radius + (rand() - .5) * 14;
      const x = r * Math.cos(angle), z = r * Math.sin(angle), y = land.at(x, z);
      if (y < 2 || y > 42 || Math.abs(land.at(x + 3, z) - y) + Math.abs(land.at(x, z + 3) - y) > 2.8) continue;
      const height = size * (.58 + .64 * rand()), width = height * (1.2 + .67 * rand());
      sector.push(new T.Matrix4().makeRotationY(rand() * 6.28).scale(V(width, height, width)).setPosition(x, y - .85, z));
    }
  }
  for (const at of sectors) {
    if (at.length) group.add(plant("cedar", form, at, leaves, { light: "#557355", dark: "#152b26" }).group);
  }
  return group;
}

/** Every tree of one form in a single pair of draw calls. */
export function plant(species: Species, form: Form, at: T.Matrix4[], leaves: T.Texture, colours?: { light?: string; dark?: string }): Grove {
  const h = species === "bamboo" ? { bark: "#6f8a3c", light: "#a9c65a", dark: "#3f6a34" }
    : species === "cedar" ? { bark: "#4a332a", light: "#5d7d50", dark: "#17302a" } : habits[species];
  const uniforms = {
    ...shared, uLeaves: { value: leaves }, uRow: { value: leafKinds.indexOf(species) }, uPuff: { value: 1 },
    uLight: { value: new T.Color(colours?.light ?? h.light) }, uDark: { value: new T.Color(colours?.dark ?? h.dark) },
    uBark: { value: new T.Color(h.bark) }, uSmoothBark: { value: species === "bamboo" ? 1 : 0 },
    uThrough: { value: species === "pine" || species === "cedar" ? .35 : 1.05 },
  };
  const make = (geometry: T.BufferGeometry, material: T.Material) => {
    const mesh = new T.InstancedMesh(geometry, material, at.length);
    at.forEach((m, i) => mesh.setMatrixAt(i, m));
    mesh.computeBoundingSphere();
    mesh.boundingSphere!.radius += 2;
    return mesh;
  };
  const group = new T.Group();
  group.add(
    make(form.wood, new T.ShaderMaterial({ uniforms, vertexShader: woodVertex, fragmentShader: woodFragment })),
    make(form.leaves, new T.ShaderMaterial({ uniforms, vertexShader: leafVertex(false), fragmentShader: leafFragment, side: T.DoubleSide, alphaToCoverage: true })),
  );
  const shade = [
    make(form.wood, new T.ShaderMaterial({ uniforms, vertexShader: woodVertex, fragmentShader: hollow })),
    make(form.leaves, new T.ShaderMaterial({ uniforms: { ...uniforms, uPuff: { value: .9 } }, vertexShader: leafVertex(true), fragmentShader: depthLeaf, side: T.DoubleSide })),
  ];
  return {
    group, shade,
    thin(share) {
      // The shadow needs fewer leaves than the tree does.
      form.leaves.setDrawRange(0, Math.floor(form.leaves.index!.count / 6 * share) * 6);
      uniforms.uPuff.value = share ** -.4;
    },
  };
}

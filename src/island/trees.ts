import * as T from "three";
import { common, lamps, shadowed, shadowedVertex } from "./glsl";
import { leafKinds } from "./foliage";
import { dice, mix, shared } from "./globals";
import type { Land } from "./land";

export type Species = typeof leafKinds[number];
type Tree = Exclude<Species, "fern">;

type Habit = {
  trunk: [height: number, radius: number]; lean: number; twist: number;
  limbs: number; from: number; reach: [number, number]; rise: [number, number]; droop: number;
  forks: number; pad: [width: number, height: number]; cards: number; card: [number, number];
  bark: string; light: string; dark: string;
};

const habits: Record<Exclude<Tree, "bamboo" | "cedar">, Habit> = {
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

/** Where a branch leaves the trunk, and its own beat. Everything on it swings about that point. */
type Limb = [root: T.Vector3, beat: number];

class Wood {
  limb: number[] = []; position: number[] = []; normal: number[] = []; uv: number[] = []; index: number[] = [];
  /** A tapering tube with a little grain in its cross-section. */
  tube(path: T.Vector3[], r0: number, r1: number, sides: number, steps: number, rand: () => number, power = 1, gnarl = .1, own?: Limb) {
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
        this.limb.push(...own ? [own[0].x, own[0].y, own[0].z, own[1]] : [0, 0, 0, -1]);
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
    g.setAttribute("limb", new T.Float32BufferAttribute(this.limb, 4));
    g.setIndex(this.index);
    return g;
  }
}

class Leaves {
  limb: number[] = []; position: number[] = []; corner: number[] = []; normal: number[] = []; trait: number[] = []; index: number[] = [];
  card(p: T.Vector3, n: T.Vector3, size: number, light: number, rand: () => number, own: Limb) {
    const k = this.position.length / 3, turn = rand() * 6.2832, pick = Math.floor(rand() * 4) + rand() * .99;
    for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      this.position.push(p.x, p.y, p.z);
      this.corner.push(x, y);
      this.normal.push(n.x, n.y, n.z);
      this.trait.push(size, turn, pick, light);
      this.limb.push(own[0].x, own[0].y, own[0].z, own[1]);
    }
    this.index.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  /** The span of the crown, so light falls across the whole tree. */
  low = 0; high = 1;
  private lift(y: number) { return Math.min(1, Math.max(0, (y - this.low) / (this.high - this.low))); }
  pad(center: T.Vector3, w: number, h: number, count: number, size: [number, number], rand: () => number, own: Limb) {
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
        this.card(p.add(center), n, mix(size[0], size[1], rand()) * (q > spread * .75 ? .82 : 1), mix(.26, 1, high) * mix(.72, 1.1, rand()), rand, own);
      }
    }
  }
  build() {
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(this.position, 3));
    g.setAttribute("corner", new T.Float32BufferAttribute(this.corner, 2));
    g.setAttribute("normal", new T.Float32BufferAttribute(this.normal, 3));
    g.setAttribute("trait", new T.Float32BufferAttribute(this.trait, 4));
    g.setAttribute("limb", new T.Float32BufferAttribute(this.limb, 4));
    // In random order, so drawing only the first part thins the crown evenly.
    const cards = this.index.length / 6, order = Array.from({ length: cards }, (_, i) => i), rand = dice(cards);
    for (let i = cards - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
    g.setIndex(order.flatMap(i => this.index.slice(i * 6, i * 6 + 6)));
    return g;
  }
}

export type Form = { wood: T.BufferGeometry; leaves: T.BufferGeometry };

export function grow(species: Tree, seed: number, detail = 1): Form {
  const rand = dice(seed), wood = new Wood(), leaves = new Leaves();
  if (species === "bamboo") {
    const height = 9 + rand() * 4, lean = V((rand() - .5) * 2.2, 0, (rand() - .5) * 2.2), r = .05 + rand() * .025;
    const path = [0, .3, .6, .85, 1].map(t => V(lean.x * t ** 2.6, height * (t - .04 * t ** 4), lean.z * t ** 2.6).add(V(0, -.2, 0)));
    const curve = wood.tube(path, r, r * .3, 7, 14, rand, 1.3, 0);
    for (let i = 0; i < 46 * detail; i++) {
      const t = .4 + .6 * rand() ** .8, at = curve.getPoint(t), a = rand() * 6.28, l = (.35 + rand() * .95) * (1.25 - t * .55);
      const p = V(Math.cos(a) * l, -.1 - l * .22 + rand() * .3, Math.sin(a) * l).add(at);
      leaves.card(p, V(Math.cos(a) * .6, .75, Math.sin(a) * .6).normalize(), .42 + rand() * .36, .5 + .55 * rand(), rand, [at, i % 9 * .7]);
    }
    return { wood: wood.build(), leaves: leaves.build() };
  }
  if (species === "cedar") {
    const height = 15 + rand() * 7, r = .3 + rand() * .1;
    const path = [0, .35, .7, 1].map(t => V(Math.sin(t * 3 + seed) * .18, height * t - .3, Math.cos(t * 2.3 + seed) * .18));
    const distant = detail < .4;
    const curve = wood.tube(path, r * 1.2, .03, distant ? 5 : 9, distant ? 5 : 12, rand, .8, .06);
    if (distant) {
      const n = 200 * detail;
      for (let i = 0; i < n; i++) {
        const k = i / n, t = .24 + .76 * k, a = i * 2.39996 + rand(), spread = mix(2.7, .12, k ** .82) * (.45 + .55 * rand());
        const p = V(Math.cos(a) * spread, -.28 * spread + rand() * .2, Math.sin(a) * spread).add(curve.getPoint(t)), own: Limb = [curve.getPoint(t), i % 17 * .37];
        leaves.card(p, V(Math.cos(a) * .75, .55, Math.sin(a) * .75).normalize(), mix(.95, .46, k) * (.8 + .4 * rand()) * 1.82, mix(.4, 1, spread / mix(2.7, .3, k)) * (.8 + .3 * rand()), rand, own);
      }
      return { wood: wood.build(), leaves: leaves.build() };
    }
    // Boughs leave the trunk level, sag under their own weight and lift again at the tip.
    const boughs = Math.round(96 * detail);
    for (let i = 0; i < boughs; i++) {
      const k = i / boughs, t = .2 + .78 * k, a = i * 2.39996 + rand() * .7, reach = mix(3.5, .35, k ** .9) * (.72 + .4 * rand());
      const root = curve.getPoint(t), own: Limb = [root, i % 17 * .37], d = V(Math.cos(a), 0, Math.sin(a)), sag = .2 + .16 * rand();
      const point = (q: number) => root.clone().addScaledVector(d, reach * q).add(V(0, reach * (.1 * q - sag * 1.9 * q * q + sag * q ** 3), 0));
      if (reach > .9) wood.tube([0, .5, 1].map(point), .05 * (1 - .6 * k), .01, 4, 3, rand, 1, 0, own);
      const bunches = Math.max(2, Math.round(reach * 2.1));
      for (let j = 0; j < bunches; j++) {
        const q = mix(.26, 1, (j + .5) / bunches), wide = (1 - q * .7) * reach * .24;
        const p = point(q).add(V((rand() - .5) * wide * 2, -.1 - rand() * .16, (rand() - .5) * wide * 2));
        leaves.card(p, V(d.x * .8, .5, d.z * .8).normalize(), mix(.74, .4, k) * mix(1.12, .8, q) * (.8 + .4 * rand()), mix(.24, 1, q ** 1.4) * mix(.72, 1.08, rand()), rand, own);
      }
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
  const pads: [T.Vector3, number, Limb][] = [];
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
    const own: Limb = [at.clone(), i * 1.7 % 6.28];
    const limb = wood.tube([0, .25, .5, .75, 1].map(point), r, .025, 8, 11, rand, .8, .08, own);
    const flat = tall ? mix(1.15, .6, k) : 1;
    pads.push([limb.getPoint(.97).add(V(0, .12, 0)), flat * mix(.8, 1.12, rand()), own]);
    if (!tall || k < .8) pads.push([limb.getPoint(.64).add(V(0, h.pad[1] * .55, 0)), flat * mix(.6, .85, rand()), own]);
    for (let f = 0; f < h.forks; f++) {
      const q = .4 + .5 * (f + rand() * .6) / h.forks, side = f % 2 ? 1 : -1, b = a + side * (.55 + rand() * .6), l = reach * mix(.3, .5, rand());
      const root = limb.getPoint(q), e = V(Math.cos(b) * l, l * (rise * .5 + .06), Math.sin(b) * l).add(root);
      wood.tube([root, root.clone().lerp(e, .5).add(V(0, .12 * l, 0)), e], r * .42, .015, 6, 5, rand, 1, .1, own);
      pads.push([e.add(V(0, .1, 0)), flat * mix(.55, .95, rand()), own]);
    }
  }
  if (species !== "ginkgo") pads.push([stem.getPoint(1).add(V(0, species === "pine" ? .15 : height * .5, 0)), .9, [stem.getPoint(1), .5]]);
  leaves.low = Math.min(...pads.map(([p]) => p.y)) - h.pad[1];
  leaves.high = Math.max(...pads.map(([p]) => p.y)) + h.pad[1];
  for (const [p, s, own] of pads) leaves.pad(p, h.pad[0] * s, h.pad[1] * s, Math.round(h.cards * detail * s), h.card, rand, own);
  return { wood: wood.build(), leaves: leaves.build() };
}

// The trunk gives a little, each limb swings about its own root and rebounds, and the leaves shiver last.
const branchWind = /* glsl */`
attribute vec4 limb;
float bendBranch(mat4 m,inout vec4 c){
  vec2 root=m[3].xz;
  float scale=min(1.25,length(m[1].xyz)),high=smoothstep(0.,12.,position.y);
  vec4 trunk=swung(uSwayHeavy,root);
  vec2 lean=trunk.xy*scale*(.12*sat(position.y*.16)+.3*high);
  if(limb.w>=0.){
    vec3 at=(m*vec4(limb.xyz,1.)).xyz,arm=c.xyz-at;
    float reach=length(arm),beat=limb.w;
    vec4 s=swung(uSwayHeavy,at.xz+vec2(cos(beat),sin(beat))*4.5);
    float gust=length(s.xy),own=sin(uTime*(1.25+.13*beat)+beat*2.3+root.x);
    // The push that turns the arm. What runs along it only stretches it, so that part goes.
    vec3 push=vec3(s.xy+.12*gust*own*vec2(-uWind.y,uWind.x),0.).xzy;
    push.y=-.34*gust+.2*dot(s.zw,uWind.xy)+.16*gust*own;
    vec3 along=arm/max(reach,.05);
    c.xyz+=(push-along*dot(push,along))*min(reach,6.)*.15;
  }
  c.xz+=lean;
  return length(trunk.xy);
}`;

const leafVertex = (depth: boolean) => /* glsl */`
${common}${branchWind}${depth ? "" : shadowedVertex + lamps}
attribute vec2 corner;
attribute vec4 trait;
uniform float uPuff,uHang;
${depth ? "" : "uniform float uRow;uniform vec3 uLight,uDark;uniform float uThrough,uNative;uniform sampler2D uTip,uRoot;varying vec3 vLit;varying vec4 vHaze;"}
varying vec2 vTex;
void main(){
  mat4 m=modelMatrix*instanceMatrix;
  vec4 c=m*vec4(position,1.);
  float grown=length(m[1].xyz);
  bendBranch(m,c);
  vec4 air_=swung(uSway,c.xz);
  float wind=min(1.6,length(air_.xy)*.7+length(air_.zw)*.22);
  float phase=trait.y+c.x*.7+c.z*.5;
  // Twigs answer the quick spring, and every leaf has its own shiver on top.
  c.xz+=air_.xy*.1+uWind.xy*(.012+.035*wind)*sin(uTime*3.1+phase);
  c.y+=.045*wind*sin(uTime*4.3+phase*1.3);
  vec4 v=viewMatrix*c;
  float a=mix(trait.y,(fract(trait.y*.159)-.5)*.9,uHang)+.2*wind*sin(uTime*(4.6+2.*fract(trait.y))+phase);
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
  vec3 light_=uLight,dark_=uDark;
  if(uNative>0.){
    // Scrub takes the colours of the ground it grows from, so it changes with the country.
    vec2 here=landUv(m[3].xz);
    vec3 a_=textureLod(uTip,here,0.).rgb,b_=textureLod(uRoot,here,0.).rgb;
    light_=mix(uLight,a_*a_*(.8+.5*own),uNative);dark_=mix(uDark,b_*b_*.6,uNative);
  }
  vec3 albedo=mix(dark_,light_,sat(light*.72+.4*pick+.22*(own-.5)))*1.25;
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
  bendBranch(m,c);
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
export function woodland(land: Land, leaves: T.Texture, lanes: [number, number][], seats: [number, number][]) {
  const group = new T.Group(), rand = dice(375);
  const open = (x: number, z: number, gap: number, yard: number) => lanes.every(([a, b]) => Math.hypot(a - x, b - z) > gap) && seats.every(([a, b]) => Math.hypot(a - x, b - z) > yard);
  const steep = (x: number, z: number, y: number) => Math.abs(land.at(x + 3, z) - y) + Math.abs(land.at(x, z + 3) - y);
  const sectors = (n: number) => Array.from({ length: n }, (): T.Matrix4[] => []);
  const near = sectors(8), rim = sectors(8), between = sectors(16), scrub = sectors(20);
  const slot = (a: number, n: number) => Math.floor((a / (Math.PI * 2) % 1 + 1) % 1 * n);
  const stand = (into: T.Matrix4[][], a: number, radius: number, trees: number, size: number, spread: number, gap: number, yard: number) => {
    for (let j = 0; j < trees; j++) {
      const angle = a + (rand() - .5) * spread * 3 / radius, r = radius + (rand() - .5) * spread;
      const x = r * Math.cos(angle), z = r * Math.sin(angle), y = land.at(x, z);
      if (y < 2 || y > 42 || steep(x, z, y) > 2.8 || !open(x, z, gap, yard)) continue;
      const height = size * (.58 + .64 * rand()), width = height * (1.2 + .67 * rand());
      into[slot(a, into.length)].push(new T.Matrix4().makeRotationY(rand() * 6.28).scale(V(width, height, width)).setPosition(x, y - .85, z));
    }
  };
  for (let i = 0; i < 180; i++) {
    const a = rand() * Math.PI * 2, inner = i % 3 === 0;
    stand(inner ? near : rim, a, inner ? 130 + rand() * 46 : 348 + rand() * 76, 6 + Math.floor(rand() * 11), .28 + rand() * .37, 14, 9, 0);
  }
  // The country between two stops: copses on the hills, thinning out where the path runs.
  for (let i = 0; i < 90; i++) stand(between, rand() * Math.PI * 2, 182 + rand() * 160, 4 + Math.floor(rand() * 9), .42 + rand() * .4, 13, 15, 62);
  // Low growth in drifts over every open slope.
  for (let i = 0; i < 620; i++) {
    const a = rand() * Math.PI * 2, r0 = Math.sqrt(mix(105 ** 2, 400 ** 2, rand())), cx = Math.cos(a) * r0, cz = Math.sin(a) * r0;
    for (let j = 0, n = 3 + Math.floor(rand() * 7); j < n; j++) {
      const b = rand() * 6.28, q = 7.5 * Math.sqrt(rand()), x = cx + Math.cos(b) * q, z = cz + Math.sin(b) * q, y = land.at(x, z);
      if (y < 1.4 || y > 46 || steep(x, z, y) > 4.4 || !open(x, z, 4.2, 27)) continue;
      const s = .55 + .95 * rand() ** 2;
      scrub[slot(a, scrub.length)].push(new T.Matrix4().makeRotationY(rand() * 6.28).scale(V(s * (1 + .5 * rand()), s, s * (1 + .5 * rand()))).setPosition(x, y - .18, z));
    }
  }
  // Round crowns over the far hills, where a bare slope shows for miles.
  for (let i = 0; i < 1500; i++) {
    const a = rand() * Math.PI * 2, r = 300 + rand() * 150, x = Math.cos(a) * r, z = Math.sin(a) * r, y = land.at(x, z);
    if (y < 2.5 || y > 40 || steep(x, z, y) > 4 || !open(x, z, 30, 78)) continue;
    const s = 1.9 + 2.3 * rand();
    scrub[slot(a, scrub.length)].push(new T.Matrix4().makeRotationY(rand() * 6.28).scale(V(s * 1.15, s * (.9 + .5 * rand()), s * 1.15)).setPosition(x, y + .2 * s, z));
  }
  const far = grow("cedar", 88, .22), mid = grow("cedar", 91, .32), low = bush();
  const green = { light: "#557355", dark: "#152b26" };
  for (const [ring, form] of [[near, far], [rim, far], [between, mid]] as const) for (const at of ring) if (at.length) group.add(plant("cedar", form, at, leaves, green).group);
  for (const at of scrub) if (at.length) group.add(plant("maple", low, at, leaves, { light: "#7a8a4a", dark: "#1d2a18" }, .85).group);
  return group;
}

/** A low shrub: three overlapping mounds of leaf, no trunk worth drawing. */
function bush(): Form {
  const rand = dice(17), wood = new Wood(), leaves = new Leaves();
  leaves.high = 1.5;
  for (const [x, z, w, h] of [[0, 0, 1, .95], [.95, .35, .74, .66], [-.72, .62, .66, .56]]) {
    const own: Limb = [V(x, 0, z), rand() * 6];
    wood.tube([V(x * .4, 0, z * .4), V(x * .8, h * .5, z * .8), V(x, h, z)], .05, .02, 4, 2, rand, 1, .1, own);
    leaves.pad(V(x, h * .52, z), w, h * .9, Math.round(44 * w), [.24, .42], rand, own);
  }
  return { wood: wood.build(), leaves: leaves.build() };
}

/** Every tree of one form in a single pair of draw calls. */
export function plant(species: Tree, form: Form, at: T.Matrix4[], leaves: T.Texture, colours?: { light?: string; dark?: string }, native = 0): Grove {
  const h = species === "bamboo" ? { bark: "#6f8a3c", light: "#a9c65a", dark: "#3f6a34" }
    : species === "cedar" ? { bark: "#4a332a", light: "#5d7d50", dark: "#17302a" } : habits[species];
  const uniforms = {
    ...shared, uLeaves: { value: leaves }, uRow: { value: leafKinds.indexOf(species) }, uPuff: { value: 1 }, uHang: { value: species === "cedar" ? 1 : 0 }, uNative: { value: native },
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

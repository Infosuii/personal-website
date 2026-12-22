import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { shared } from "./globals";

type Entry = {
  count: number; index: number; wide: boolean; pieces: number; lo: number[]; span: number[];
  p: number; n: number; c: number; uv: number; k: number; piece: number; i: number;
};
const loaded = new Map<string, Promise<T.BufferGeometry>>();

/** Unpacks one of art/island/kit.py's models. */
export function loadModel(name: string) {
  let ready = loaded.get(name);
  if (!ready) loaded.set(name, ready = fetchModel(new URL(`./files/kit/${name}.bin`, import.meta.url).href));
  return ready;
}

async function fetchModel(url: string) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url}: ${response.status}`);
  const raw = new Uint8Array(await response.arrayBuffer());
  // Some hosts decode gzip on the way, so check the signature first.
  const data = raw[0] === 31 && raw[1] === 139
    ? await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer() : raw.buffer;
  const size = new DataView(data).getUint32(0, true), base = 4 + size;
  const m: Entry = JSON.parse(new TextDecoder().decode(new Uint8Array(data, 4, size)));
  const g = new T.BufferGeometry(), n = m.count;
  const packed = new Uint16Array(data, base + m.p, n * 3), position = new Float32Array(n * 3);
  for (let i = 0; i < position.length; i++) position[i] = m.lo[i % 3] + packed[i] / 65535 * m.span[i % 3];
  const oct = new Int8Array(data, base + m.n, n * 2), normal = new Int8Array(n * 4);
  for (let i = 0; i < n; i++) {
    let x = oct[i * 2] / 127, z = oct[i * 2 + 1] / 127;
    const y = 1 - Math.abs(x) - Math.abs(z), t = Math.max(-y, 0);
    x += x >= 0 ? -t : t;
    z += z >= 0 ? -t : t;
    const l = 127 / Math.hypot(x, y, z);
    normal.set([x * l, y * l, z * l], i * 4);
  }
  g.setAttribute("position", new T.BufferAttribute(position, 3));
  g.setAttribute("normal", new T.BufferAttribute(normal, 4, true));
  g.setAttribute("tone", new T.BufferAttribute(new Uint8Array(data, base + m.c, n * 4), 4, true));
  const uv = new Int16Array(data, base + m.uv, n * 2), metres = new Float32Array(n * 2);
  for (let i = 0; i < metres.length; i++) metres[i] = uv[i] / 256;
  g.setAttribute("uv", new T.BufferAttribute(metres, 2));
  const kind = new Uint8Array(data, base + m.k, n * 2), piece = new Uint16Array(data, base + m.piece, n), part = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) part.set([kind[i * 2], piece[i]], i * 2);
  g.setAttribute("part", new T.BufferAttribute(part, 2));
  g.setIndex(new T.BufferAttribute(m.wide ? new Uint32Array(data, base + m.i, m.index) : new Uint16Array(data, base + m.i, m.index), 1));
  g.computeBoundingSphere();
  g.computeBoundingBox();
  return g;
}

/** Adds each piece's middle and its place in the build order, so a shader can put the thing together. */
export function inPieces(source: T.BufferGeometry) {
  const g = source.clone(), position = g.getAttribute("position"), part = g.getAttribute("part"), n = position.count;
  const sums = new Map<number, [number, number, number, number]>();
  for (let i = 0; i < n; i++) {
    const s = sums.get(part.getY(i)) ?? [0, 0, 0, 0];
    s[0] += position.getX(i); s[1] += position.getY(i); s[2] += position.getZ(i); s[3]++;
    sums.set(part.getY(i), s);
  }
  const middle = [...sums].map(([id, [x, y, z, k]]) => ({ id, x: x / k, y: y / k, z: z / k }));
  middle.sort((a, b) => a.y - b.y);
  const seat = new Float32Array(n * 4);
  const where = new Map(middle.map((m, i) => [m.id, [m.x, m.y, m.z, i / (middle.length - 1)]]));
  for (let i = 0; i < n; i++) seat.set(where.get(part.getY(i))!, i * 4);
  g.setAttribute("seat", new T.BufferAttribute(seat, 4));
  return { geometry: g, middle };
}

const surface = /* glsl */`
${common}${shadowed}${lamps}
uniform float uEmber,uSnow,uMoss;
uniform vec3 uEmberTint;
varying vec3 vN,vWorld;
varying vec4 vTone;
varying vec2 vUv,vPart;
varying float vHeat;
void main(){
  float kind=floor(vPart.x+.5);
  vec3 n=normalize(vN),eye=normalize(cameraPosition-vWorld);
  float dist=distance(vWorld,cameraPosition);
  vec3 albedo=vTone.rgb*vTone.rgb;
  float ao=vTone.a,near=1.-smoothstep(25.,90.,dist),gloss=.08;
  vec4 g=texture2D(uNoise,vWorld.xz*.11+vWorld.y*vec2(.07,.13)),f=texture2D(uNoise,vUv*.37+vWorld.y*.11);
  vec3 glow=vec3(0.);
  if(kind==1.){ // round tiles in courses
    float x=vUv.x/.3,y=vUv.y/.38;
    float round_=abs(fract(x)-.5)*2.,lip=fract(y);
    albedo*=mix(1.,.42+.75*(1.-round_*round_)+.0,near)*(1.-.35*near*smoothstep(.86,1.,lip))*(.75+.5*g.g);
    n=normalize(n+near*.55*vec3(sin(x*6.2832)*sign(vN.z+vN.x+.001),0.,sin(x*6.2832)*.4));
    gloss=.22;
  }else if(kind==2.){ // straw
    float s=texture2D(uNoise,vec2(vUv.x*2.3,vUv.y*.16)).g;
    albedo*=.5+.95*s+.25*(g.r-.5);
    albedo=mix(albedo,vec3(.065,.085,.03),uMoss*smoothstep(.5,.72,g.g)*.75);
  }else if(kind==3.){
    float s=texture2D(uNoise,vec2(vUv.x*.09,vUv.y*1.4)+g.r*.05).g;
    albedo*=.68+.62*s*near+.32*(1.-near);
  }else if(kind==4.){
    albedo*=.58+.8*f.r+.25*(texture2D(uNoise,vWorld.xz*.9+vWorld.y*.7).g-.5);
    n=normalize(n+near*.65*vec3(f.r-.5,0.,f.g-.5));
    albedo=mix(albedo,vec3(.06,.085,.03)*(.7+.8*f.g),uMoss*sat(n.y*1.3+.1)*smoothstep(.4,.64,g.r+.2*(f.g-.5)));
  }else if(kind==5.){
    albedo*=.84+.3*g.r;
    albedo*=mix(1.,.72,smoothstep(.6,.2,ao)*.8);
  }else if(kind==6.){
    float flick=.86+.14*sin(uTime*(2.6+fract(vPart.y*.37)*2.)+vPart.y*2.1);
    glow=albedo*uEmberTint*uEmber*vHeat*flick*(.75+.4*f.g);
    albedo*=.5;
  }else if(kind==7.)gloss=.5;
  float snow=uSnow*smoothstep(.42,.78,n.y+.3*(g.g-.5))*smoothstep(.25,.6,ao);
  albedo=mix(albedo,vec3(.8,.84,.9),snow);
  float shade=shadowAt(vWorld+n*.05,2.);
  float d=sat(dot(n,uSunDir)*.92+.08);
  float rim=pow(1.-sat(dot(n,eye)),4.)*pow(sat(dot(-eye,uSunDir)*.5+.5),3.);
  vec3 h=normalize(uSunDir+eye);
  vec3 c=albedo*(uSunColor*shade*(d+rim*1.4)+mix(uGroundAmb,uSkyAmb,n.y*.5+.5)*ao+lampLight(vWorld,n)*mix(.5,1.,ao));
  c+=uSunColor*shade*gloss*pow(sat(dot(n,h)),30.)*.5*ao;
  c+=glow;
  gl_FragColor=vec4(air(c,vWorld),1.);
}`;

const vertex = (assemble: boolean, instanced: boolean) => /* glsl */`
${common}
attribute vec4 tone;
attribute vec2 part;
${assemble ? "attribute vec4 seat;uniform float uBuilt;uniform vec3 uYard;" : ""}
varying vec3 vN,vWorld;
varying vec4 vTone;
varying vec2 vUv,vPart;
varying float vHeat;
uniform float uLitUpTo;
void main(){
  vec3 p=position,n=normal;
  ${assemble ? `
  // Timber waits in the yard, then flies to its joint and settles with a turn.
  float span=.16,t=sat((uBuilt*(1.+span)-seat.w)/span);
  float e=t*t*(3.-2.*t);
  vec3 h=hash32(vec2(part.y,3.1));
  vec3 yard=uYard+vec3((h.x-.5)*15.,.25+h.z*.5,(h.y-.5)*7.);
  vec3 arc=mix(yard,seat.xyz,e)+vec3(0.,sin(e*PI)*(2.5+3.*h.x)+(1.-e)*e*seat.y*.5,0.);
  float a=(1.-e)*(h.y-.5)*9.;
  mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));
  vec3 q=p-seat.xyz;
  q.xz=r*q.xz;n.xz=r*n.xz;
  float b=(1.-e)*(h.z-.5)*2.6;
  mat2 s=mat2(cos(b),sin(b),-sin(b),cos(b));
  q.xy=s*q.xy;n.xy=s*n.xy;
  // A piece only appears once someone comes for it.
  p=arc+q*smoothstep(0.,.14,t+step(.995,uBuilt));` : ""}
  mat4 m=modelMatrix${instanced ? "*instanceMatrix" : ""};
  vec4 w=m*vec4(p,1.);
  vWorld=w.xyz;
  vN=normalize(mat3(m)*n);
  vTone=tone;vUv=uv;vPart=part;
  ${instanced ? "vPart.y+=floor(hash12(floor(m[3].xz*2.))*97.);" : ""}
  vHeat=step(hash12(vec2(vPart.y,7.3)),uLitUpTo);
  gl_Position=projectionMatrix*viewMatrix*w;
}`;

export type Matter = ReturnType<typeof matter>;

export function matter({ assemble = false, instanced = false } = {}) {
  const uniforms = {
    ...shared, uEmber: { value: 1.6 }, uEmberTint: { value: new T.Color(1, .72, .42) }, uSnow: { value: 0 }, uMoss: { value: .6 },
    uLitUpTo: { value: 1 }, uBuilt: { value: 1 }, uYard: { value: new T.Vector3(0, 0, 11) },
  };
  const material = new T.ShaderMaterial({ uniforms, vertexShader: vertex(assemble, instanced), fragmentShader: surface, side: T.DoubleSide });
  const depth = new T.ShaderMaterial({ uniforms, vertexShader: vertex(assemble, instanced), fragmentShader: "void main(){gl_FragColor=vec4(1.);}", side: T.DoubleSide });
  return { material, depth, uniforms };
}

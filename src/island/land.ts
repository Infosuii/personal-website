import * as T from "three";
import { listen } from "./breeze";
import { noise } from "./glsl";
import { clamp, Pass, shared } from "./globals";

export const worldSize = 1024;
const res = 1024;

export type Stamp = {
  x: number; z: number; radius: number;
  /** level: flatten to a height. add: raise or lower. rise: at least this high, for ridges built from overlapping stamps. */
  kind: "level" | "add" | "rise";
  height: number;
  /** Fraction of the radius spent blending. */
  soft?: number;
  /** How far noise pulls the edge out of a circle, in metres. */
  rough?: number;
  stretch?: number; angle?: number;
};
export type Biome = {
  x: number; z: number; radius: number;
  tip: [string, string]; root: string; soil: [string, string];
  height: number; density: number;
  /** Stems above the grass: which row of the atlas, how tall, how many. */
  flora: { kind: number; size: number; density: number };
};

const params = /* glsl */`
uniform highp sampler2D uData;
uniform ivec4 uCount; // stamps, biomes, bare patches
vec4 data(int x,int y){return texelFetch(uData,ivec2(x,y),0);}
`;

// Stripes that run downhill, stacked over octaves. Each octave bends the slope
// used by the next, which is what makes gullies branch like real drainage.
const erosion = /* glsl */`
vec3 gully(vec2 p,vec2 along){
  vec2 cell=floor(p),f=fract(p);
  vec3 sum=vec3(0.);
  float weight=0.;
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
    vec2 o=vec2(i,j);
    vec2 v=f-o-.5-(hash22(cell+o)-.5)*.85;
    float w=exp(-dot(v,v)*3.2),phase=dot(v,along)*PI*2.;
    sum+=vec3(cos(phase),-sin(phase)*along)*w;
    weight+=w;
  }
  return sum/weight;
}
float carve(vec2 p,float h,vec2 slope,float scale,float amount){
  float a=.5,f=1.;
  vec3 acc=vec3(0.);
  float steep=smoothstep(.02,.5,length(slope));
  for(int i=0;i<5;i++){
    vec2 s=slope+acc.yz*1.15;
    vec2 along=vec2(-s.y,s.x)/(length(s)+.18);
    vec3 g=gully(p*scale*f,along);
    acc.x+=a*g.x;
    acc.yz+=a*g.yz*f;
    a*=.5;f*=2.;
  }
  return h+acc.x*amount*steep;
}
`;

const height = /* glsl */`
float massif(vec2 p){
  vec2 q=p-vec2(12.,-9.);
  q+=22.*vec2(noised(q*.011).x,noised(q*.011+9.).x);
  float r=length(q);
  float cone=136.*exp(-sq(r/84.))+34.*exp(-sq(r/142.));
  cone+=26.*exp(-sq(length(q-vec2(58.,34.))/40.))+30.*exp(-sq(length(q+vec2(52.,-38.))/42.));
  return cone;
}
float landHeight(vec2 p){
  float r=length(p);
  vec2 d=p/max(r,1.);
  float inside=446.+40.*noised(d*2.3+4.).x+22.*noised(d*6.1).x+7.*noised(p*.03).x-r;
  float roll=3.4*noised(p*.0095+3.).x+1.5*noised(p*.026).x+.32*noised(p*.083).x;
  // Flat around the ring of places, hillier inside and out.
  float off=smoothstep(20.,92.,abs(r-250.));
  float hills=off*(19.*sq(sat(noised(p*.0125+31.).x*.9+.42))+5.*noised(p*.034+7.).x);
  float h=6.4+roll*(.35+.65*off)+hills;
  float m=massif(p);
  vec2 e=vec2(2.2,0.);
  vec2 slope=vec2(massif(p+e.xy)-m,massif(p+e.yx)-m)/e.x;
  float peak=carve(p,m,slope,.021,15.);
  h=mix(h,h+peak,smoothstep(2.,24.,m));
  h=mix(-11.,h,smoothstep(-34.,30.,inside+4.*noised(p*.05).x));
  for(int i=0;i<uCount.x;i++){
    vec4 a=data(i,0),b=data(i,1);
    vec2 q=p-a.xy;
    float c=cos(b.w),s=sin(b.w);
    q=mat2(c,-s,s,c)*q;
    if(b.y<2.)q.x/=abs(a.w);
    float dist=length(q)+b.z*(noised(p*.06+float(i)).x+.4*noised(p*.19).x);
    float soft=fract(b.y);
    float w=1.-smoothstep(a.z*(1.-soft),a.z,dist);
    float x=sat(1.-dist/a.z),bell=x*x*(3.-2.*x);
    if(b.y>=2.){float top=b.x*bell+a.w,d=top-h;h=d>0.?h+d*d/(d+.8):h;}
    else if(b.y>=1.)h+=b.x*bell;
    else h=mix(h,b.x+.14*noised(p*.12).x,w);
  }
  return h;
}
`;

const heightPass = `
precision highp float;
${noise}${params}${erosion}${height}
varying vec2 vUv;
void main(){
  vec2 p=(vUv-.5)*${worldSize}.;
  float h=landHeight(p),e=.9,a=landHeight(p+vec2(e,0)),b=landHeight(p+vec2(0,e));
  vec3 n=normalize(vec3(h-a,e,h-b));
  float hi=floor(h/8.);
  gl_FragColor=vec4(hi,h-hi*8.,n.x,n.z);
}`;

// 24-bit fixed point. Every WebGL 2 device can read bytes back, not all can read floats.
const heightReadPass = `
precision highp float;
uniform sampler2D uHeights;
varying vec2 vUv;
void main(){
  vec4 t=texture2D(uHeights,vUv);
  uint n=uint(clamp((t.x*8.+t.y+64.)/256.,0.,1.)*16777215.);
  gl_FragColor=vec4(float(n>>16u),float((n>>8u)&255u),float(n&255u),255.)/255.;
}`;

const biomePass = `
precision highp float;
${noise}${params}
layout(location=1) out vec4 oRoot;
layout(location=2) out vec4 oSoil;
layout(location=3) out vec4 oKind;
uniform sampler2D uHeights;
varying vec2 vUv;
void main(){
  vec2 p=(vUv-.5)*${worldSize}.;
  vec2 q=p+13.*vec2(noised(p*.021).x,noised(p*.021+5.).x)+4.*vec2(noised(p*.08).x,noised(p*.08+5.).x);
  float patchy=sat(.5+.95*noised(p*.043+2.).x+.5*noised(p*.13).x);
  float fine=sat(.5+.9*noised(p*.31).x+.4*noised(p*.9).x);
  vec3 tip=vec3(0.),root=vec3(0.),soil=vec3(0.),shape=vec3(0.);
  float sum=0.,most=0.,size=0.,kind=0.;
  vec2 flowers=vec2(0.);
  for(int i=0;i<uCount.y;i++){
    vec4 a=data(i,3);
    float d=length(q-a.xy)/a.z;
    float w=1./(1e-4+pow(d,7.));
    sum+=w;
    tip+=w*mix(data(i,4).rgb,data(i,5).rgb,patchy);
    root+=w*data(i,6).rgb;
    soil+=w*mix(data(i,7).rgb,data(i,8).rgb,fine);
    vec4 g=data(i,9);
    shape+=w*g.xyz;
    size+=w*g.z*a.w;
    flowers+=w*g.z*vec2(g.w==1.?1.:0.,g.w==0.?1.:0.);
    if(w>most){most=w;kind=g.w;}
  }
  tip/=sum;root/=sum;soil/=sum;shape/=sum;
  float bare=1.;
  for(int i=0;i<uCount.z;i++){vec4 b=data(i,2);bare=min(bare,smoothstep(b.z*.72,b.z*1.12,length(p-b.xy)+.9*noised(p*.5).x+.4*noised(p*1.7).x));}
  vec4 land=texture2D(uHeights,vUv);
  float h=land.x*8.+land.y;
  float flatness=sqrt(max(0.,1.-dot(land.zw,land.zw)));
  float shore=smoothstep(.3,1.25,h+.5*noised(p*.2).x);
  float grows=bare*shore*smoothstep(.5,.7,flatness+.06*noised(p*.2).x);
  // Alpine ground above the tree line.
  float high=smoothstep(34.,58.,h+9.*noised(p*.05).x);
  grows*=1.-high;
  float tall=shape.x*(.74+.44*patchy+.16*(fine-.5));
  gl_FragColor=vec4(sqrt(tip),sat(tall*grows*.5));
  oRoot=vec4(sqrt(root),shape.y*grows);
  oSoil=vec4(sqrt(soil),shape.z*grows*smoothstep(.12,.5,patchy));
  // Weight the mix by the number of stems, so a bare hillside adds no blooms.
  oKind=vec4(kind/255.,size/3.,flowers)/vec4(1.,vec3(max(.000001,shape.z*sum)));
}`;

// Tileable noise: broad waves, finer waves, cells and grain.
export const noisePass = `
precision highp float;
varying vec2 vUv;
#define PI 3.14159265359
vec2 h2(vec2 p,float n){p=mod(p,n);vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float grad(vec2 p,float n){
  vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
  float a=dot(h2(i,n)*2.-1.,f),b=dot(h2(i+vec2(1,0),n)*2.-1.,f-vec2(1,0));
  float c=dot(h2(i+vec2(0,1),n)*2.-1.,f-vec2(0,1)),d=dot(h2(i+vec2(1,1),n)*2.-1.,f-vec2(1,1));
  return mix(mix(a,b,u.x),mix(c,d,u.x),u.y);
}
float fb(vec2 p,float n){float s=0.,a=.55;for(int i=0;i<6;i++){s+=a*grad(p*n,n);n*=2.;a*=.5;}return s;}
float cells(vec2 p,float n){
  p*=n;vec2 i=floor(p),f=fract(p);float d=9.,e=9.;
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 o=vec2(x,y);vec2 v=o+h2(i+o,n)-f;float q=dot(v,v);if(q<d){e=d;d=q;}else e=min(e,q);}
  return sqrt(e)-sqrt(d);
}
void main(){
  vec2 w=vUv+.05*vec2(fb(vUv,4.),fb(vUv+.37,4.));
  gl_FragColor=vec4(.5+.95*fb(w,4.),.5+.95*fb(vUv+.23,14.),clamp(cells(vUv,9.)*1.1,0.,1.),h2(floor(vUv*512.),512.).x);
}`;

// Voronoi clumps. xy: offset to the clump's centre, z and w: its random traits.
const clumpPass = `
precision highp float;
varying vec2 vUv;
vec3 h3(vec2 p,float n){p=mod(p,n);vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yzz)*q.zyx);}
void main(){
  float n=16.;
  vec2 p=vUv*n,i=floor(p),f=fract(p);
  float best=9.;
  vec4 c=vec4(0.);
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
    vec2 o=vec2(x,y);
    vec3 h=h3(i+o,n);
    vec2 v=o+.12+.76*h.xy-f;
    float d=dot(v,v);
    if(d<best){best=d;c=vec4(v*.5+.5,h.z,fract(h.x*7.13+h.y*3.7));}
  }
  gl_FragColor=c;
}`;

export class Land {
  readonly heights = new Float32Array(res * res);
  private readonly land = new T.WebGLRenderTarget(res, res, { type: T.HalfFloatType, depthBuffer: false });
  private readonly cover = new T.WebGLRenderTarget(res, res, { count: 4, depthBuffer: false });
  private readonly noise = new T.WebGLRenderTarget(512, 512, {
    depthBuffer: false, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, generateMipmaps: true,
    minFilter: T.LinearMipmapLinearFilter, anisotropy: 4,
  });

  private readonly clumps = new T.WebGLRenderTarget(256, 256, {
    depthBuffer: false, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, minFilter: T.NearestFilter, magFilter: T.NearestFilter,
  });

  constructor(private readonly renderer: T.WebGLRenderer) {
    new Pass({ fragmentShader: noisePass }).render(renderer, this.noise);
    new Pass({ fragmentShader: clumpPass }).render(renderer, this.clumps);
    listen(renderer, this.noise.texture);
    shared.uNoise.value = this.noise.texture;
    shared.uClump.value = this.clumps.texture;
    shared.uWorld.value = worldSize;
  }

  /** Raises the island for a list of places. The catalogue decides which. */
  bake(stamps: Stamp[], biomes: Biome[], bare: [number, number, number][]) {
    const width = Math.max(stamps.length, biomes.length, bare.length), rows = 10;
    const data = new Float32Array(width * rows * 4);
    const put = (x: number, y: number, ...v: number[]) => data.set(v, (y * width + x) * 4);
    stamps.forEach((s, i) => {
      put(i, 0, s.x, s.z, s.radius, s.stretch ?? 1);
      put(i, 1, s.height, clamp(s.soft ?? .5, .02, .98) + (s.kind === "add" ? 1 : s.kind === "rise" ? 2 : 0), s.rough ?? 0, s.angle ?? 0);
    });
    bare.forEach(([x, z, r], i) => put(i, 2, x, z, r));
    const c = new T.Color();
    biomes.forEach((b, i) => {
      put(i, 3, b.x, b.z, b.radius, b.flora.size);
      [b.tip[0], b.tip[1], b.root, b.soil[0], b.soil[1]].forEach((hex, k) => put(i, 4 + k, ...c.set(hex).toArray()));
      put(i, 9, b.height, b.density, b.flora.density, b.flora.kind);
    });
    const table = new T.DataTexture(data, width, rows, T.RGBAFormat, T.FloatType);
    table.needsUpdate = true;
    const uniforms = {
      uData: { value: table }, uCount: { value: new T.Vector4(stamps.length, biomes.length, bare.length, 0) },
      uHeights: { value: this.land.texture },
    };
    const passes = [heightPass, heightReadPass].map(fragmentShader => new Pass({ uniforms, fragmentShader }));
    passes[0].render(this.renderer, this.land);
    const read = new T.WebGLRenderTarget(res, res, { depthBuffer: false });
    passes[1].render(this.renderer, read);
    const bytes = new Uint8Array(res * res * 4);
    this.renderer.readRenderTargetPixels(read, 0, 0, res, res, bytes);
    for (let i = 0; i < this.heights.length; i++) {
      const k = i * 4;
      this.heights[i] = (bytes[k] * 65536 + bytes[k + 1] * 256 + bytes[k + 2]) / 16777215 * 256 - 64;
    }
    read.dispose();
    const cover = new Pass({ uniforms, fragmentShader: biomePass });
    cover.render(this.renderer, this.cover);
    this.renderer.setRenderTarget(null);
    table.dispose();
    [...passes, cover].forEach(p => p.material.dispose());
    shared.uLand.value = this.land.texture;
    [shared.uTip.value, shared.uRoot.value, shared.uSoil.value, shared.uKind.value] = this.cover.textures;
  }

  /** Bilinear height, matching what the GPU samples. */
  at(x: number, z: number) {
    const u = clamp((x / worldSize + .5) * res - .5, 0, res - 1.001), v = clamp((z / worldSize + .5) * res - .5, 0, res - 1.001);
    const i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, k = j * res + i, h = this.heights;
    return (h[k] * (1 - f) + h[k + 1] * f) * (1 - g) + (h[k + res] * (1 - f) + h[k + res + 1] * f) * g;
  }

  dispose() {
    this.land.dispose();
    this.cover.dispose();
    this.noise.dispose();
    this.clumps.dispose();
  }
}

import * as T from "three";
import { clamp, Pass, smooth } from "../island/globals";
import { loads } from "./quality";
import Unwind from "./unwind?worker";
import type { News, Order, Planes } from "./unwind";

type About = Extract<News, { film: unknown }>["film"];

const blend = /* glsl */`
varying vec2 vUv;
uniform sampler2D uA,uB;
uniform float uPart;
void main(){vec2 p=vec2(vUv.x,1.-vUv.y);gl_FragColor=mix(texture2D(uA,p),texture2D(uB,p),uPart);}`;

/** The three planes of a frame as one picture: BT.709, and colour at half the size. */
const develop = /* glsl */`
precision highp usampler2D;
uniform usampler2D uY,uU,uV;
uniform float uDeep;
float half_(usampler2D s,vec2 p){
  vec2 q=p-.5,f=fract(q);ivec2 a=ivec2(floor(q)),z=textureSize(s,0)-1;
  #define AT(x,y) float(texelFetch(s,clamp(a+ivec2(x,y),ivec2(0),z),0).r)
  return mix(mix(AT(0,0),AT(1,0),f.x),mix(AT(0,1),AT(1,1),f.x),f.y);
}
void main(){
  vec2 p=floor(gl_FragCoord.xy),c=p*.5+vec2(.5,.25);
  vec3 v=vec3(float(texelFetch(uY,ivec2(p),0).r),half_(uU,c),half_(uV,c))/mix(1.,4.,uDeep);
  float y=(v.x-16.)/219.,b=(v.y-128.)/224.,r=(v.z-128.)/224.;
  gl_FragColor=vec4(clamp(vec3(y+1.5748*r,y-.1873*b-.4681*r,y+1.8556*b),0.,1.),1.);
}`;

const mixer = () => new Pass({ fragmentShader: blend, uniforms: { uA: { value: null }, uB: { value: null }, uPart: { value: 0 } } });
const developer = (width: number, height: number, deep: boolean) => new Pass({
  fragmentShader: develop,
  uniforms: { uDeep: { value: deep ? 1 : 0 }, ...Object.fromEntries(["uY", "uU", "uV"].map((n, i) => { const t = new T.DataTexture(null, i ? width / 2 : width, i ? height / 2 : height, T.RedIntegerFormat, deep ? T.UnsignedShortType : T.UnsignedByteType); t.unpackAlignment = deep ? 2 : 1; return [n, { value: t }]; })) },
});
let prepared: Pass[] | undefined;
/** Has the graphics card get ready for flights before there is one. */
export function prepare(renderer: T.WebGLRenderer) { (prepared ??= [mixer(), developer(2, 2, true)]).forEach(p => p.prepare(renderer)); }

/** Whether this browser can unpack a film by itself. */
export const winds = typeof VideoDecoder !== "undefined" && typeof Worker !== "undefined";

/** A frame waiting on the graphics card, either as the browser put it there or developed from its planes. */
type Slot = { of?: Spool; at: number; size: string; texture: T.Texture; plate?: T.WebGLRenderTarget };
/** All flights share these, because only one moves at a time and a frame takes 15 MB. It is room for the end of one flight and the start of the next. */
const shelf: Slot[] = [], room = 38;

/** A flight that can stand at any moment and run at any speed, both ways. A video only runs forwards, so a worker unpacks this one, and the frames around the moment on screen wait on the graphics card. */
export class Spool {
  /** Seconds into the film. */
  time = 0;
  failed = false;
  readonly texture: T.Texture;
  /** Done once the whole film is here, or never will be. */
  readonly whole: Promise<void>;
  private arrive!: () => void;
  private got = 0;
  private bytes = 0;
  private readonly target: T.WebGLRenderTarget;
  private readonly mixed = mixer();
  private developer?: Pass;
  private readonly arrived = new Map<number, VideoFrame | Planes>();
  /** The groups that are here, and those among them with frames left out, because they had gone by or went by too fast to be seen. */
  private readonly here = new Set<number>();
  private readonly thin = new Set<number>();
  private wanted: number[] = [];
  private asked = "";
  private back = false;
  private fast = false;
  private shown = "";
  /** Whether the moment asked for last could not be shown, not even nearly. */
  late = true;

  /** Opens a film as soon as its first frames have arrived. The rest keeps coming: about this many bytes in all. */
  static async open(parts: string[], size: number, stop: AbortSignal) {
    const worker = new Unwind();
    loads.start();
    try {
      return new Spool(worker, await new Promise<About>((yes, no) => {
        worker.onmessage = ({ data }: MessageEvent<News>) => { if ("film" in data) yes(data.film); else if ("error" in data) no(new Error(data.error)); };
        worker.onerror = e => no(new Error(e.message));
        stop.addEventListener("abort", () => no(new Error("Nobody is waiting for this film any more")));
        worker.postMessage({ film: parts.map(p => new URL(p, location.href).href) } satisfies Order);
      }), size);
    } catch (error) { worker.terminate(); loads.stop(); throw error; }
  }

  private constructor(private readonly worker: Worker, private readonly about: About, private readonly size: number) {
    this.target = new T.WebGLRenderTarget(about.width, about.height, { depthBuffer: false, generateMipmaps: false });
    this.texture = this.target.texture;
    let done = false;
    this.whole = new Promise(yes => { this.arrive = () => { if (!done) loads.stop(); done = true; yes(); }; });
    worker.onmessage = ({ data }: MessageEvent<News>) => {
      if ("picture" in data) {
        if (this.wanted.includes(Math.floor(data.at / about.group))) this.arrived.set(data.at, data.picture);
        else this.drop(data.picture);
      } else if ("group" in data) { if (this.wanted.includes(data.group)) this.here.add(data.group); }
      else if ("got" in data) { this.got = data.got; this.bytes += data.bytes; loads.add(data.bytes); if (this.complete) this.arrive(); }
      else if ("error" in data) { console.info("The film stopped unwinding.", data.error); this.failed = true; this.arrive(); }
    };
  }

  /** Whether all of the film is here. */
  get complete() { return this.got >= this.about.count; }
  /** About how many seconds it takes until somebody can set off, on a flight that lasts this long. The film may still be arriving then, as long as each moment of it gets here before it is due. */
  left(back: boolean, seconds: number) {
    const { count, group } = this.about, { got, bytes, size } = this;
    // The first frames are much heavier than most, so they say little about the rest.
    const rest = got < group * 8 ? Math.max(0, size - bytes) : bytes / got * (count - got);
    return this.complete ? 0 : Math.max(got < group * 4 ? .1 : 0, loads.takes(rest) - (back ? 0 : seconds));
  }
  /** How fast it can go on from a moment without running out of film. */
  most(time: number) { return this.complete ? Infinity : Math.max(0, this.got / this.about.rate - time - .6) * 1.5; }

  private find(at: number) { return shelf.find(s => s.of === this && s.at === at); }

  /** Has the first moments of a flight at hand, from its start or from its end, so a scroll moves the picture at once. */
  rest(renderer: T.WebGLRenderer, time: number, back: boolean) {
    const f = this.frame(time);
    if (this.failed || (this.find(Math.round(f)) && !this.arrived.size && this.back === back && this.wanted.every(g => this.here.has(g)))) return;
    this.want(f, back, false, .3);
    this.load(renderer, f, true);
    this.draw(renderer, f, 1);
  }

  /** Shows a moment and has what comes next unpacked. Returns the moment it could really show: a film can't run ahead of its own frames. */
  show(renderer: T.WebGLRenderer, time: number, speed: number) {
    const f = this.frame(time), quick = Math.abs(speed);
    this.want(f, speed < 0, quick > 1.7, quick > 1.2 ? 1 : .75);
    this.load(renderer, f);
    return this.draw(renderer, f, quick);
  }

  private frame(time: number) { return clamp(time * this.about.rate, 0, this.about.count - 1); }

  /** Asks for the group a frame is in, and for the one after it (or before it) once no more than that share of its own is left. */
  private want(f: number, back: boolean, fast: boolean, soon: number) {
    const { count, group } = this.about, i = Math.floor(f), g = Math.floor(i / group), into = i % group / group, next = back ? g - 1 : g + 1;
    this.wanted = [g];
    if (next >= 0 && next * group < count && (back ? into : 1 - into) < soon) this.wanted.push(next);
    // Turning round or slowing down, it needs the frames that were left out.
    if (back !== this.back || (this.fast && !fast)) { for (const g of this.thin) this.here.delete(g); this.thin.clear(); this.asked = ""; }
    this.back = back;
    this.fast = fast;
    const lacking = this.wanted.filter(g => !this.here.has(g));
    if (lacking.length && lacking.join() !== this.asked) { this.asked = lacking.join(); this.worker.postMessage({ groups: lacking } satisfies Order); }
  }

  private draw(renderer: T.WebGLRenderer, f: number, quick: number) {
    const { rate } = this.about, i = Math.floor(f);
    let best: Slot | undefined;
    for (const s of shelf) if (s.of === this && (!best || Math.abs(s.at - f) < Math.abs(best.at - f))) best = s;
    this.late = !best || Math.abs(best.at - f) > 3;
    if (!best) return this.time = f / rate;
    // Slow motion melts one frame into the next. At full speed that would only blur them.
    const a = this.find(i), b = this.find(i + 1), soft = .5 * (1 - smooth(.35, .9, quick)), part = a && b ? clamp(soft < .02 ? f - i > .5 ? 1 : 0 : (f - i - .5) / (2 * soft) + .5) : 0;
    const [x, y] = a && b ? [a, b] : [best, best], key = `${x.at} ${y.at} ${part.toFixed(3)}`;
    if (key !== this.shown) {
      this.shown = key;
      const u = this.mixed.uniforms;
      u.uA.value = x.texture; u.uB.value = y.texture; u.uPart.value = part;
      this.mixed.render(renderer, this.target);
      renderer.setRenderTarget(null);
    }
    return this.time = (this.late ? best.at : f) / rate;
  }

  /** Hands a few frames to the graphics card, the ones that are due first. */
  private load(renderer: T.WebGLRenderer, f: number, resting = false) {
    const due = [...this.arrived.keys()].sort((a, b) => Math.abs(a - f) - Math.abs(b - f)), begun = performance.now(), { group, width, height } = this.about, { back, fast } = this;
    let sent = 0;
    for (const at of due) {
      if (sent >= (Math.abs(at - f) < 4 ? 4 : 2) || performance.now() - begun > 6) break;
      const picture = this.arrived.get(at)!, gone = back ? at > f + 1.5 : at < f - 1.5, twice = !!this.find(at);
      this.arrived.delete(at);
      // Nobody will see what has gone by, nor every second frame of a film that runs at twice its speed.
      if (twice || gone || (fast && at % 2 && Math.abs(at - f) > 1)) { this.drop(picture); if (!twice) this.thin.add(Math.floor(at / group)); continue; }
      const s = this.slot(f, picture instanceof VideoFrame, resting);
      if (!s) { this.drop(picture); continue; }
      sent++;
      if (picture instanceof VideoFrame) {
        (s.texture as T.VideoFrameTexture).setFrame(picture);
        renderer.initTexture(s.texture);
      } else {
        const { data, deep } = picture, make = deep ? Uint16Array : Uint8Array, size = deep ? 2 : 1, y = width * height;
        const p = this.developer ??= developer(width, height, deep);
        for (const [n, from, long] of [["uY", 0, y], ["uU", y, y / 4], ["uV", y * 1.25, y / 4]] as const) { const t = p.uniforms[n].value as T.DataTexture; t.image.data = new make(data, from * size, long); t.needsUpdate = true; }
        p.render(renderer, s.plate!);
      }
      s.at = at;
      this.drop(picture);
    }
  }
  /** Done with a frame. Its memory goes back to where the next one is unpacked. */
  private drop(picture: VideoFrame | Planes) {
    if (picture instanceof VideoFrame) picture.close();
    else if (!this.failed) this.worker.postMessage({ spare: picture.data } satisfies Order, [picture.data]);
  }

  /** A place for one more frame: a new one, or the one that is needed least. A flight at rest leaves alone what another one waits for, or the two would go on taking places from each other. */
  private slot(f: number, direct: boolean, resting: boolean) {
    const { width, height } = this.about, size = `${width} ${height} ${direct}`;
    const use = ({ of, at }: Slot) => !of ? 0 : (of === this ? 2 : 1) + (of.wanted.includes(Math.floor(at / of.about.group)) ? 2 : 0) + 1 / (1 + Math.abs(at - f));
    let s = shelf.length < room ? undefined : shelf.reduce((a, b) => use(b) < use(a) ? b : a);
    if (s && resting && use(s) >= 3) return;
    s?.of?.lost(s.at);
    if (s?.size !== size) {
      if (s) free(s); else shelf.push(s = { at: -1, size, texture: null! });
      s.size = size;
      s.plate = direct ? undefined : new T.WebGLRenderTarget(width, height, { depthBuffer: false, generateMipmaps: false });
      s.texture = s.plate?.texture ?? new T.VideoFrameTexture();
      if (direct) { s.texture.flipY = s.texture.generateMipmaps = false; s.texture.colorSpace = T.NoColorSpace; s.texture.minFilter = s.texture.magFilter = T.LinearFilter; }
    }
    s.of = this;
    return s;
  }
  private lost(at: number) {
    const g = Math.floor(at / this.about.group);
    this.here.delete(g);
    this.thin.delete(g);
    this.asked = "";
  }

  dispose() {
    this.failed = true;
    this.arrive();
    this.worker.terminate();
    for (const p of this.arrived.values()) this.drop(p);
    this.arrived.clear();
    for (const s of shelf) if (s.of === this) { s.of = undefined; s.at = -1; }
    this.target.dispose();
    this.mixed.material.dispose();
    if (this.developer) { for (const n of ["uY", "uU", "uV"]) (this.developer.uniforms[n].value as T.Texture).dispose(); this.developer.material.dispose(); }
  }
}

function free(s: Slot) { s.plate?.dispose(); s.texture.dispose(); }
/** Gives back the graphics card's memory. */
export function clear() { shelf.forEach(free); shelf.length = 0; }

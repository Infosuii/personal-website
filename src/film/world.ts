import * as T from "three";
import { approach, clamp, mix, Pass, shared, smooth } from "../island/globals";
import { noisePass } from "../island/land";
import type { View } from "../island/world";
import { picture } from "./picture";
import { fetched, layer, Player, type Layer } from "./player";
import { flights, rests, type Clip, type Flight } from "./reels";
import { seen } from "./seen";

/** The same island, filmed. Each stop is a loop and each flight a clip, and this keeps them in step with the page. */
export class World {
  readonly software: boolean;
  readonly effects: ReturnType<typeof picture>;
  private readonly player = new Player();
  private readonly resting: Layer[] = [];
  private readonly flying: Layer[] = [];
  private readonly layers: Layer[] = [];
  private readonly noise = new T.WebGLRenderTarget(256, 256, { depthBuffer: false, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
  /** The flight on screen, by the stop it left. It outlasts the landing, until the scene has finished coming to life. */
  private leg = -1;
  /** The stop whose scene came to life on film rather than being cut to. */
  private alive = -1;
  private readonly camera = new T.PerspectiveCamera(38, 16 / 9, .12, 5200);
  private readonly sway = new T.Vector2();
  private readonly keep = new T.Vector2(.5, .5);
  private aspect = 16 / 9;
  private gone = false;

  static async create(canvas: HTMLCanvasElement, shores: string[], _strips: string[], progress: (n: number) => void = () => {}) {
    const world = new World(canvas, shores);
    progress(.08);
    return world;
  }

  private constructor(canvas: HTMLCanvasElement, private readonly shores: string[]) {
    const renderer = this.renderer = new T.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: "high-performance" });
    renderer.outputColorSpace = T.LinearSRGBColorSpace;
    renderer.autoClear = false;
    const gl = renderer.getContext(), info = gl.getExtension("WEBGL_debug_renderer_info");
    this.software = /swiftshader|llvmpipe|software/i.test(info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : "");
    new Pass({ fragmentShader: noisePass }).render(renderer, this.noise);
    shared.uNoise.value = this.noise.texture;
    this.effects = picture(renderer);
  }
  private readonly renderer: T.WebGLRenderer;

  private flight(i: number): Flight | undefined { return flights[this.shores[i]]; }

  /** Loads the scenes first and gives the flights a few seconds more. Late ones turn up while the first page is read. */
  async warm(progress: (n: number) => void = () => {}) {
    const blobs = new Map<string, Promise<Blob>>(), sofar = new Map<string, number>();
    const load = (clip: Clip) => {
      if (!blobs.has(clip.src)) blobs.set(clip.src, fetched(clip.src, n => {
        sofar.set(clip.src, n);
        progress(.1 + .85 * [...sofar.values()].reduce((a, b) => a + b, 0) / blobs.size);
      }));
      return blobs.get(clip.src)!.then(blob => layer(clip, blob)).then(l => { if (this.gone) l.dispose(); else this.layers.push(l); return l; });
    };
    const rest = async (s: string, i: number) => {
      const loop = await load(rests[s].clip), still = this.resting[i];
      this.resting[i] = loop;
      if (still && this.player.top === still) this.player.show(loop, .8);
    };
    const scenes = this.shores.map(async (s, i) => { const { still } = rests[s]; if (still) this.resting[i] = await load({ src: still }); else await rest(s, i); });
    const loops = this.shores.map((s, i) => rests[s].still ? rest(s, i) : undefined);
    const paths = this.shores.map(async (_, i) => { const f = this.flight(i); if (f && i < this.shores.length - 1) this.flying[i] = await load(f.clip); });
    await Promise.all(scenes);
    const late = Promise.all([...paths, ...loops]).catch(error => console.info("Some film didn't load, so stills and page turns stand in for it.", error));
    await Promise.race([late, new Promise(r => setTimeout(r, 6000))]);
    for (const l of this.layers) this.renderer.initTexture(l.texture);
    progress(1);
  }

  resize(w: number, h: number, dpr: number) {
    this.renderer.setPixelRatio(Math.min(dpr, 2, 2560 / w));
    this.renderer.setSize(w, h, false);
    const size = this.renderer.getDrawingBufferSize(new T.Vector2());
    this.aspect = w / h;
    this.effects.resize(size.x, size.y);
  }

  /** Whether there is film from here to there. Otherwise the page turns through ink. */
  flies(from: number, to: number) { return Number.isInteger(from) && to === from + 1 && !!this.flying[from]; }

  cut(page: number) {
    this.leg = this.alive = -1;
    this.player.show(this.resting[page], 0);
  }

  tone(i: number) { return rests[this.shores[i]].words; }
  labels(i: number): { text: string; note?: string; strong?: boolean; lane?: number }[] { return rests[this.shores[i]].labels; }
  /** How far the light has gone, from 0 by day to 1 when everything glows red. */
  private glow(page: number) {
    const k = Math.min(this.shores.length - 2, Math.floor(page)), f = this.flight(Math.max(0, k));
    return f ? smooth(f.dusk[0], f.dusk[1], page - k) : 0;
  }
  dusk(page: number) { return this.glow(page) > .5; }
  gust() {}
  ease() {}
  seconds(_: number) { return 11.5; }
  perform(i: number) { return rests[this.shores[i]].perform; }
  /** How alive the scene is, when film rather than a clock decides. */
  act(i: number) {
    if (this.alive === i) return 1;
    const f = this.leg === i - 1 ? this.flight(this.leg) : undefined, v = this.flying[i - 1]?.video;
    return f && v ? clamp((v.currentTime - f.land) / (f.done - f.land)) : undefined;
  }
  guided(i: number) { return this.alive === i || this.leg === i - 1; }
  cue(i: number, label: number, stage: number) { return smooth(0, .3, stage - rests[this.shores[i]].labels[label].from); }

  project(i: number, label: number) {
    const { at: [x, y], near = 0 } = rests[this.shores[i]].labels[label], { uFit: { value: fit }, uLean: { value: lean } } = this.effects.film;
    return { x: (x + lean.x * near - fit.z) / fit.x, y: 1 - (1 - y + lean.y * near - fit.w) / fit.y };
  }

  get turning() { return this.effects.look.uTurn.value.z < 1; }
  get uncovered() {
    const { x, y, z, w } = this.effects.look.uTurn.value;
    return z >= (w === 0 && x === .5 && y === .5 ? .65 : .96);
  }

  /** Where in the clip the page should be by now. */
  private due(f: Flight, t: number) {
    const i = Math.max(1, f.page.findIndex(p => p >= t)), a = f.page[i - 1], b = f.page[i];
    return Math.min(f.land, (i - 1 + (b > a ? clamp((t - a) / (b - a)) : 1)) * f.step);
  }

  private fly(view: View) {
    const { page, goal } = view, k = Math.floor(Math.min(page, goal) + 1e-6);
    if (goal > page && this.leg !== k && this.flying[k]) {
      this.leg = k;
      this.alive = -1;
      this.flying[k].rewind();
      this.player.show(this.flying[k], .35);
    }
    if (this.leg < 0) return;
    const f = this.flight(this.leg)!, v = this.flying[this.leg].video!;
    if (page < this.leg + 1) {
      // The film sets the pace. Only a stutter that lasts pulls the two apart.
      const off = v.currentTime - this.due(f, page - this.leg);
      if (Math.abs(off) > 1) v.currentTime = this.due(f, page - this.leg);
      v.playbackRate = Math.abs(off) > .2 ? 1 - Math.sign(off) * .06 : Math.abs(off) < .06 ? 1 : v.playbackRate;
    } else {
      v.playbackRate = 1;
      const next = this.resting[this.leg + 1];
      if (v.ended || v.currentTime >= (f.meets ?? v.duration - .75)) { this.alive = this.leg + 1; this.leg = -1; this.player.show(next, .7); }
    }
  }

  /** The filmed camera, so ink keeps to the ground as the picture moves. */
  private aim(page: number) {
    const own = this.leg < 0 ? rests[this.shores[Math.round(page)]].view : undefined;
    if (own) { this.effects.reach.value = own[11]; this.point(own); return; }
    const k = Math.min(this.shores.length - 2, Math.floor(page)), f = this.flight(Math.max(0, k));
    if (!f) return;
    const v = this.leg >= 0 ? this.flying[this.leg].video : undefined, at = v ? v.currentTime / f.step : page > 0 ? f.view.length - 1 : 0;
    const i = Math.min(f.view.length - 2, Math.floor(at)), t = clamp(at - i), a = f.view[i], b = f.view[i + 1];
    this.point(a.map((x, j) => mix(x, b[j], t)));
  }
  private point(n: number[]) {
    const c = this.camera, fit = this.effects.film.uFit.value;
    c.position.set(n[0], n[1], n[2]);
    c.quaternion.set(n[3], n[4], n[5], n[6]).normalize();
    c.updateMatrixWorld();
    const { near, far } = c;
    c.projectionMatrix.set(
      n[7] / fit.x, 0, (n[9] + fit.x + 2 * fit.z - 1) / fit.x, 0,
      0, n[8] / fit.y, (n[10] + fit.y + 2 * fit.w - 1) / fit.y, 0,
      0, 0, -(far + near) / (far - near), -2 * far * near / (far - near), 0, 0, -1, 0);
    c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
  }

  render(view: View) {
    const { page, goal, dt, still, read } = view, { film, look } = this.effects, ink = view.ink || read;
    shared.uTime.value += still ? 0 : dt;
    const turn = look.uTurn.value;
    if (turn.z < 1) turn.z = still ? 1 : Math.min(1, turn.z + dt / (turn.w ? .78 : 1.22));
    this.fly(view);
    this.player.update(dt, still);

    const k = Math.floor(page), t = page - k, a = rests[this.shores[k]], b = rests[this.shores[Math.min(k + 1, this.shores.length - 1)]], s = smooth(.2, .8, t);
    // Fill the window and keep a sliver spare, so the picture can lean towards the pointer.
    this.keep.set(mix(a.keep[0], b.keep[0], s), mix(a.keep[1], b.keep[1], s));
    this.sway.lerp({ x: still ? 0 : view.pointer?.x ?? 0, y: still ? 0 : view.pointer?.y ?? 0 }, approach(2.4, dt));
    const wide = this.aspect / (16 / 9), room = .972, x = room * Math.min(1, wide), y = room * Math.min(1, 1 / wide);
    film.uFit.value.set(x, y, clamp(this.keep.x - x / 2, .014, .986 - x) + this.sway.x * .011, clamp(this.keep.y - y / 2, .014, .986 - y) + this.sway.y * .009);
    // Close things slide a little further than the rest, and never quite stop: a still picture has room in it too.
    const now = shared.uTime.value, drift = still ? 0 : .1;
    film.uLean.value.set(-(this.sway.x + Math.sin(now * .23) * drift) * .0105, -(this.sway.y + Math.sin(now * .31 + 1.) * drift) * .0075);
    seen.fit = film.uFit.value;
    seen.lean = film.uLean.value;
    seen.strip = view.focus ?? -1;
    const { top, under } = this.player;
    film.uNearTop.value = top?.near ?? null;
    film.uNearUnder.value = under?.near ?? null;
    film.uDeep.value.set(top?.near ? 1 : 0, under?.near ? 1 : 0);
    film.uTop.value = top?.texture ?? null;
    film.uUnder.value = under?.texture ?? null;
    film.uMix.value = this.player.mix;

    const flying = goal !== page, quiet = flying ? 1 - smooth(0, .12, t) * (1 - smooth(.86, 1, t)) : 1;
    if (read) look.uVeil.value.set(.985, .7, .16, 0);
    else look.uVeil.value.set((ink ? Math.min(.96, view.veil * 1.75) : view.veil) * quiet, ink ? .37 : .33, ink ? .28 : .4, 0);
    const d = smooth(.45, .75, t);
    look.uVeilColor.value.set(mix(a.mist[0], b.mist[0], d), mix(a.mist[1], b.mist[1], d), mix(a.mist[2], b.mist[2], d));
    look.uInk.value = ink ? 1 : 0;
    if (ink) { this.aim(page); this.effects.dusk.value = this.glow(page); }
    this.effects.render(this.camera);
  }

  dispose() {
    this.gone = true;
    this.player.dispose();
    for (const l of this.layers) { l.twin?.dispose(); l.dispose(); }
    this.effects.dispose();
    this.noise.dispose();
    this.renderer.dispose();
  }
}

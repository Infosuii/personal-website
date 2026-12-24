import * as T from "three";
import { approach, clamp, mix, Pass, shared, smooth } from "../island/globals";
import { noisePass } from "../island/land";
import type { View } from "../island/world";
import { stops } from "../site/stops";
import { picture } from "./picture";
import { fetched, layer, Player, type Layer } from "./player";
import { wantsFull } from "./quality";
import { matters } from "./matter";
import { flights, rests, type Clip, type Flight } from "./reels";
import { seen } from "./seen";
import { Title } from "./title";

/** The same island, filmed. Each stop is a loop and each flight a clip, and this keeps them in step with the page. */
export class World {
  readonly software: boolean;
  readonly effects: ReturnType<typeof picture>;
  private readonly player = new Player();
  private readonly title: Title;
  /** The first picture of every stop. They are small and always at hand. */
  private readonly stills: Layer[] = [];
  /** The loops and flights next to the stop on screen. The others are closed until somebody comes near them. */
  private readonly loops: (Layer | undefined)[] = [];
  private readonly flying: (Layer | undefined)[] = [];
  /** What is on its way, and how to call it off. */
  private readonly coming = new Map<string, AbortController>();
  private around = -1;
  private readonly noise = new T.WebGLRenderTarget(256, 256, { depthBuffer: false, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
  /** The flight on screen, by the stop it left. It outlasts the landing, until the scene has finished coming to life. */
  private leg = -1;
  /** The stop whose scene came to life on film rather than being cut to. */
  private alive = -1;
  private readonly camera = new T.PerspectiveCamera(38, 16 / 9, .12, 5200);
  private readonly sway = new T.Vector2();
  private readonly keep = new T.Vector2(.5, .5);
  private aspect = 16 / 9;
  private room = 0;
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
    this.title = new Title(renderer);
  }
  private readonly renderer: T.WebGLRenderer;

  private flight(i: number): Flight | undefined { return flights[`${this.shores[i]}-${this.shores[i + 1]}`]; }

  private resting(i: number) { const l = this.loops[i]; return l && !l.failed ? l : this.stills[i]; }

  /** Loads the pictures first and gives the film around the first stop a few seconds more. The rest turns up while the page is read. */
  async warm(progress: (n: number) => void = () => {}, start = 0) {
    let got = 0;
    await Promise.all(this.shores.map(async (s, i) => {
      const { still, clip } = rests[s], picture = still ? { src: still, near: clip.near } : clip;
      this.stills[i] = await this.open(picture);
      progress(.1 + .4 * ++got / this.shores.length);
    }));
    await Promise.race([this.tend(start, n => progress(.5 + .5 * n)), new Promise(r => setTimeout(r, 6000))]);
    progress(1);
  }

  private async open(clip: Clip, progress?: (n: number) => void) {
    const stop = new AbortController(), get = async (src: string | string[], stop: AbortController) => layer(clip, await fetched(src, progress, stop));
    this.coming.set(clip.src, stop);
    try {
      let l: Layer | undefined;
      if (clip.full && await wantsFull()) {
        // Whatever is wrong with the large copy, the light one will do.
        const large = new AbortController(), pass = () => large.abort();
        stop.signal.addEventListener("abort", pass);
        l = await get(clip.full, large).catch(error => { if (stop.signal.aborted) throw error; return undefined; });
      }
      l ??= await get(clip.src, stop);
      if (this.gone) { l.twin?.dispose(); l.dispose(); } else this.renderer.initTexture(l.texture);
      return l;
    } finally { this.coming.delete(clip.src); }
  }

  /** Keeps the film around a stop open, what is needed first at the front, and lets go of the rest. */
  private async tend(k: number, progress: (n: number) => void = () => {}) {
    this.around = k;
    this.letter();
    const { loops, flying } = this, near = (i: number) => Math.abs(i - this.around) < 2;
    const wanted = ([[loops, k], [flying, k], [loops, k + 1], [loops, k - 1], [flying, k + 1]] as const)
      .map(([shelf, i]) => ({ shelf, i, clip: shelf === flying ? i < this.shores.length - 1 ? this.flight(i)?.clip : undefined : rests[this.shores[i]]?.still ? rests[this.shores[i]].clip : undefined }))
      .filter(w => w.clip);
    for (const shelf of [loops, flying]) shelf.forEach((l, i) => {
      if (!l || near(i) || [l, l.twin].some(x => x && (x === this.player.top || x === this.player.under))) return;
      shelf[i] = undefined;
      l.twin?.dispose();
      l.dispose();
    });
    // Nobody is waiting for the film around the place we just left, and it can be large.
    for (const s of this.shores.keys()) for (const clip of [rests[this.shores[s]].still && rests[this.shores[s]].clip, this.flight(s)?.clip]) if (clip && !wanted.some(w => w.clip === clip)) this.coming.get(clip.src)?.abort();
    let done = 0;
    for (const { shelf, i, clip } of wanted) {
      // Somebody moved on, and a newer call looks after the new place.
      if (this.gone || this.around !== k) return;
      if (!shelf[i] && !this.coming.has(clip!.src)) try {
        const l = await this.open(clip!, n => progress((done + n) / wanted.length));
        if (this.gone || shelf[i] || !near(i)) { l.twin?.dispose(); l.dispose(); }
        else {
          shelf[i] = l;
          if (shelf === loops && this.player.top === this.stills[i]) this.player.show(l, .8);
        }
      } catch (error) { if (this.around === k && !this.gone) console.info("Some film didn't load, so a still or a page turn stands in for it.", error); }
      progress(++done / wanted.length);
    }
  }

  resize(w: number, h: number, dpr: number) {
    this.renderer.setPixelRatio(Math.min(dpr, 2, 2560 / w));
    this.renderer.setSize(w, h, false);
    const size = this.renderer.getDrawingBufferSize(new T.Vector2());
    this.aspect = w / h;
    this.effects.resize(size.x, size.y);
    this.letter();
  }

  /** Has the name of the next place ready before anybody sets off for it. */
  private letter() {
    const from = this.leg < 0 ? this.around : this.leg, to = stops.find(s => s.shore === this.shores[from + 1]);
    if (!to || !this.flight(from)?.name) return;
    const [text, kind] = to.project ? [to.name, to.project.category] : to.id === "more" ? ["More projects", "In the bamboo grove"] : ["About me", "Om Dhande"];
    this.title.write({ text, kind, matter: matters[to.shore] }).catch(error => console.info("The next place goes without its name.", error));
  }
  /** The words of a place come in as the camera slows to a stop there, once its name has cleared away. */
  near() {
    const f = this.leg < 0 ? undefined : this.flight(this.leg), now = this.flying[this.leg]?.video?.currentTime ?? 0;
    return !!f && now >= Math.max(f.land - 2.1, (f.name?.[1] ?? 0) + 1.25);
  }
  /** How long ago the name of the place ahead came up, and how long ago it began to go. */
  private named(): [number, number] | undefined {
    const f = this.leg < 0 ? undefined : this.flight(this.leg), now = this.flying[this.leg]?.video?.currentTime ?? 0;
    return f?.name && now >= f.name[0] ? [now - f.name[0], now - f.name[1]] : undefined;
  }

  /** Whether there is film from here to there. Otherwise the page turns through ink. */
  flies(from: number, to: number) { return Number.isInteger(from) && to === from + 1 && this.flying[from]?.failed === false; }

  cut(page: number) {
    this.leg = this.alive = -1;
    this.player.show(this.resting(page), 0);
  }

  tone(i: number) { return rests[this.shores[i]].words; }
  labels(i: number): { text: string; note?: string; strong?: boolean; lane?: number }[] { return rests[this.shores[i]].labels; }
  /** The stops on either side of a place on the page, and how far between them it is. */
  private between(page: number) {
    const k = Math.max(0, Math.min(this.shores.length - 2, Math.floor(page)));
    return { k, t: page - k, a: rests[this.shores[k]], b: rests[this.shores[Math.min(k + 1, this.shores.length - 1)]], f: this.flight(k) };
  }
  /** How far the light has gone, from 0 by day to 1 when everything glows red. */
  private glow(page: number) {
    const { t, a, b, f } = this.between(page), [from, to] = f?.dusk ?? [.44, .58];
    return mix(a.ember ? 1 : 0, b.ember ? 1 : 0, smooth(from, to, t));
  }
  dusk(page: number) { const { t, a, b } = this.between(page); return (t < .51 ? a : b).words === "light"; }
  /** Whether the menu needs light words at this moment of the flight. It takes a moment to change, so it looks ahead. */
  sky() {
    const menu = this.leg < 0 ? undefined : this.flight(this.leg)?.menu, now = (this.flying[this.leg]?.video?.currentTime ?? 0) + .3;
    return menu?.filter(([from]) => from <= now).at(-1)?.[1];
  }
  gust() {}
  ease() {}
  seconds(k: number) { return this.flight(k)?.seconds ?? 11.5; }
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
    const off = this.flying[k];
    if (goal > page && this.leg !== k && off && !off.failed) {
      this.leg = k;
      this.alive = -1;
      off.rewind();
      this.player.show(off, .35);
    }
    if (this.leg < 0) return;
    if (this.flying[this.leg]!.failed) { this.leg = -1; this.player.show(this.resting(goal), .5); return; }
    const f = this.flight(this.leg)!, v = this.flying[this.leg]!.video!;
    if (page < this.leg + 1) {
      // The film sets the pace. Only a stutter that lasts pulls the two apart.
      const late = v.currentTime - this.due(f, page - this.leg);
      if (Math.abs(late) > 1) v.currentTime = this.due(f, page - this.leg);
      v.playbackRate = Math.abs(late) > .2 ? 1 - Math.sign(late) * .06 : Math.abs(late) < .06 ? 1 : v.playbackRate;
    } else {
      v.playbackRate = 1;
      const next = this.resting(this.leg + 1);
      if (v.ended || v.currentTime >= (f.meets ?? v.duration - .75)) { this.alive = this.leg + 1; this.leg = -1; this.player.show(next, .7); this.letter(); }
    }
  }

  /** The filmed camera, so ink keeps to the ground as the picture moves. */
  private aim(page: number) {
    const own = this.leg < 0 ? rests[this.shores[Math.round(page)]].view : undefined;
    if (own) { this.effects.reach.value = own[11] ?? 1; this.point(own); return; }
    const { f } = this.between(page);
    if (!f) return;
    const v = this.leg >= 0 ? this.flying[this.leg]?.video : undefined, at = v ? v.currentTime / f.step : page > 0 ? f.view.length - 1 : 0;
    const i = Math.min(f.view.length - 2, Math.floor(at)), t = clamp(at - i), a = f.view[i], b = f.view[i + 1], turn = (f.turn ?? -1) / f.step;
    // Where one place gives way to the next, so does the camera: there is nothing in between.
    if (i < turn && i + 1 >= turn) this.point(at < turn ? a : b);
    else this.point(a.map((x, j) => mix(x, b[j], t)));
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
    if (this.around !== goal) void this.tend(goal);

    const { t, a, b } = this.between(page), s = smooth(.2, .8, t);
    // Fill the window and keep a sliver spare, so the picture can lean towards the pointer.
    this.keep.set(mix(a.keep[0], b.keep[0], s), mix(a.keep[1], b.keep[1], s));
    this.sway.lerp({ x: still ? 0 : view.pointer?.x ?? 0, y: still ? 0 : view.pointer?.y ?? 0 }, approach(2.4, dt));
    const wide = this.aspect / (16 / 9), room = .972, x = room * Math.min(1, wide), y = room * Math.min(1, 1 / wide);
    film.uFit.value.set(x, y, clamp(this.keep.x - x / 2, .014, .986 - x) + this.sway.x * .011, clamp(this.keep.y - y / 2, .014, .986 - y) + this.sway.y * .009);
    // Close things slide a little further than the rest, and never quite stop: a still picture has room in it too.
    const now = shared.uTime.value, drift = still ? 0 : .1;
    // A flight has no room to lean in, so the picture straightens up before it sets off.
    this.room += ((this.player.top?.video && (!this.player.top.near || goal !== page) ? 0 : 1) - this.room) * approach(goal !== page ? 9 : 1.6, dt);
    film.uLean.value.set(-(this.sway.x + Math.sin(now * .23) * drift) * .0105, -(this.sway.y + Math.sin(now * .31 + 1.) * drift) * .0075).multiplyScalar(this.room);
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
    // The mist behind the menu changes over in the thick of the flight, before the words' own.
    const d = smooth(.45, .75, t), [reach, menu, bare] = [0, 1, 2].map(i => { const [x, y] = [a, b].map(({ veil: v = [.33, 0] }) => v[i] ?? v[0] + .04); return mix(x, y, i === 1 ? smooth(.4, .58, t) : d); });
    if (read) look.uVeil.value.set(.985, .7, .16, menu);
    else look.uVeil.value.set((ink ? Math.min(.96, view.veil * 1.75) : view.veil) * quiet, ink ? bare : reach, ink ? .28 : .4, menu);
    look.uVeilColor.value.set(mix(a.mist[0], b.mist[0], d), mix(a.mist[1], b.mist[1], d), mix(a.mist[2], b.mist[2], d));
    look.uInk.value = ink ? 1 : 0;
    if (ink) { this.aim(page); this.effects.dusk.value = this.glow(page); }
    this.effects.render(this.camera);
    this.title.draw(dt, this.named(), ink);
  }

  dispose() {
    this.gone = true;
    for (const stop of this.coming.values()) stop.abort();
    this.player.dispose();
    for (const l of [...this.stills, ...this.loops, ...this.flying]) { l?.twin?.dispose(); l?.dispose(); }
    this.effects.dispose();
    this.title.dispose();
    this.noise.dispose();
    this.renderer.dispose();
  }
}

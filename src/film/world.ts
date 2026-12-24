import * as T from "three";
import { approach, clamp, mix, Pass, shared, smooth } from "../island/globals";
import { noisePass } from "../island/land";
import type { View } from "../island/world";
import { stops } from "../site/stops";
import { picture } from "./picture";
import { early, fetched, hurried, layer, Layer, Player } from "./player";
import { decided, loads, wantsFull } from "./quality";
import { matters } from "./matter";
import { flights, rests, type Clip, type Flight } from "./reels";
import { seen } from "./seen";
import { clear, prepare, Spool } from "./spool";
import { Title } from "./title";

/** How many seconds somebody waits for the full copy before a light one comes first: on the loading screen, for the loops of the places next to it, and for a flight to set off. */
const patience = { here: 10, next: 12, flight: 10 };
/** A loop plays while its end is still arriving, so that may take this many seconds longer. */
const spare = 6;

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
  /** Whether film is still being fetched for this stop, and which of it couldn't be had. */
  private tending = 0;
  private readonly lost = new Set<Clip>();
  /** Light copies that have been replaced. They close once they are off the screen. */
  private leaving: Layer[] = [];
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
    prepare(renderer);
    this.title = new Title(renderer);
  }
  private readonly renderer: T.WebGLRenderer;

  private flight(i: number): Flight | undefined { return flights[`${this.shores[i]}-${this.shores[i + 1]}`]; }

  private resting(i: number) { const l = this.loops[i]; return l && !l.failed ? l : this.stills[i]; }

  /** Loads the pictures first and then the film of the first stop, in full if that doesn't take too long. The rest turns up while the page is read. */
  async warm(progress: (n: number) => void = () => {}, start = 0) {
    let got = 0;
    await Promise.all([decided, ...this.shores.map(async (s, i) => {
      const { still, clip } = rests[s], picture = still ? { src: still, near: clip.near } : clip;
      this.stills[i] = await this.open(picture);
      progress(.1 + .15 * ++got / this.shores.length);
    })]);
    const { clip } = rests[this.shores[start]], full = early && !!clip.full && wantsFull(clip.weight!, patience.here + spare);
    await Promise.race([new Promise<void>(ready => void this.tend(start, n => progress(.25 + .75 * n), ready)), new Promise(r => setTimeout(r, full ? 15000 : 6000))]);
    progress(1);
  }

  /** Paints the first picture in ink on the blank sheet, as far as somebody says, until the film can take over. Says no while the picture isn't here. */
  sketch(page: number, part: number) {
    if (this.software || this.around !== page || !this.stills[page]) return false;
    if (!this.sketched) {
      this.sketched = true;
      this.player.show(this.stills[page], 0);
      this.effects.paper(.2, .5);
    }
    this.effects.look.uTurn.value.z = part;
    this.render({ dt: 0, page, goal: page, stage: [], still: false, veil: .68, ink: true, read: false });
    return true;
  }
  /** Whether that drawing is on the sheet. */
  sketched = false;

  private async copy(clip: Clip, src: string | string[], stop: AbortSignal, progress?: (n: number) => void) {
    const inner = new AbortController();
    stop.addEventListener("abort", () => inner.abort());
    const l = clip.wound ? new Layer(clip, await Spool.open([src].flat(), clip.weight! / (src === clip.full ? 1 : 4), inner.signal)) : await layer(clip, await fetched(src, progress, inner));
    for (const one of [l, l.twin]) if (one) one.fine = src === clip.full;
    return l;
  }
  private async open(clip: Clip, progress?: (n: number) => void, wait = 0) {
    const stop = new AbortController(), attempt = (src: string | string[]) => this.copy(clip, src, stop.signal, progress);
    this.coming.set(clip.src, stop);
    try {
      let l: Layer | undefined;
      // Whatever is wrong with the large copy, the light one will do.
      if (clip.full && wantsFull(clip.weight!, wait)) l = await attempt(clip.full).catch(error => { if (stop.signal.aborted) throw error; console.info("The light copy of a film has to do.", error); return undefined; });
      l ??= await attempt(clip.wound ?? clip.src);
      if (this.gone) { l.twin?.dispose(); l.dispose(); } else if (!l.spool) this.renderer.initTexture(l.texture);
      return l;
    } finally { this.coming.delete(clip.src); }
  }

  /** Opens the loop of the stop somebody is at. The full copy plays while its end is still arriving, and an ordinary one takes over from it later. */
  private async first(i: number, clip: Clip, progress: (n: number) => void) {
    if (!early || !clip.full || !wantsFull(clip.weight!, patience.here + spare)) return this.open(clip, progress, patience.here);
    const stop = new AbortController(), key = `full ${clip.src}`;
    this.coming.set(clip.src, stop);
    try {
      const { first: l, whole } = await hurried(clip, patience.here, stop, progress);
      l.fine = true;
      this.renderer.initTexture(l.texture);
      this.coming.set(key, stop);
      l.whole = whole.then(blob => layer(clip, blob)).then(next => {
        next.fine = next.twin!.fine = true;
        if (this.gone || stop.signal.aborted || this.loops[i] !== l) { next.twin!.dispose(); next.dispose(); } else this.trade(this.loops, i, l, next);
      }).catch(error => {
        if (this.loops[i] === l) this.loops[i] = undefined;
        this.leaving.push(l);
        if (this.gone || stop.signal.aborted) return;
        console.info("The end of a film didn't get here.", error);
        if (this.player.top === l) this.player.show(this.stills[i], .8);
      }).finally(() => this.coming.delete(key));
      return l;
    } catch (error) {
      if (this.gone || this.around !== i) throw error;
      console.info("The light copy of a film has to do.", error);
    } finally { this.coming.delete(clip.src); }
    return this.open(clip, progress);
  }

  /** Keeps the film around a stop open, what is needed first at the front, and lets go of the rest. `ready` hears when the stop itself is there. */
  private async tend(k: number, progress?: (n: number) => void, ready?: () => void) {
    this.tending++;
    try { await this.fetch(k, progress, ready); } finally { this.tending--; }
  }
  private async fetch(k: number, progress: (n: number) => void = () => {}, ready: () => void = () => {}) {
    this.around = k;
    this.letter();
    const { loops, flying } = this, near = (i: number) => Math.abs(i - this.around) < 2;
    const wanted = ([[loops, k], [flying, k], [loops, k + 1], [flying, k - 1], [loops, k - 1], [flying, k + 1]] as const)
      .map(([shelf, i]) => ({ shelf, i, clip: shelf === flying ? this.flight(i)?.clip : rests[this.shores[i]]?.still ? rests[this.shores[i]].clip : undefined }))
      .filter(w => w.clip);
    for (const shelf of [loops, flying]) shelf.forEach((l, i) => {
      if (!l || near(i) || [l, l.twin].some(x => x && (x === this.player.top || x === this.player.under))) return;
      shelf[i] = undefined;
      l.twin?.dispose();
      l.dispose();
    });
    // Nobody is waiting for the film around the place we just left, and it can be large.
    for (const s of this.shores.keys()) for (const [shelf, clip] of [[loops, rests[this.shores[s]].still && rests[this.shores[s]].clip], [flying, this.flight(s)?.clip]] as const) if (clip) {
      if (!wanted.some(w => w.clip === clip)) this.coming.get(clip.src)?.abort();
      if (s !== k && !(shelf === loops && s === k + 1)) this.coming.get(`full ${clip.src}`)?.abort();
    }
    let done = 0;
    for (const { shelf, i, clip } of wanted) {
      // Somebody moved on, and a newer call looks after the new place.
      if (this.gone || this.around !== k) return;
      // It may be on its way already, and nothing else should slow it down.
      while (this.coming.has(clip!.src) && !this.gone && this.around === k) await new Promise(r => setTimeout(r, 50));
      if (this.gone || this.around !== k) return;
      if (!shelf[i]) try {
        this.lost.delete(clip!);
        const l = await (shelf === loops && i === k ? this.first(i, clip!, progress) : this.open(clip!, undefined, shelf === flying ? this.flight(i)!.land + patience.flight : patience.next));
        if (this.gone || shelf[i] || !near(i)) { l.twin?.dispose(); l.dispose(); }
        else {
          shelf[i] = l;
          if (shelf === loops && this.player.top === this.stills[i]) this.player.show(l, .8);
        }
      } catch (error) {
        if (this.around !== k || this.gone) return;
        this.lost.add(clip!);
        console.info("Some film didn't load, so a still or a page turn stands in for it.", error);
      }
      if (!done++) { progress(1); ready(); }
      // A film can be used before all of it is here, but nothing else should slow it down.
      await shelf[i]?.whole;
      // With the way on from here at hand, if there is one, what is on screen comes first.
      if (i === k && (shelf === flying || !this.flight(k))) await this.refine(loops, k, k);
    }
    ready();
    await this.refine(loops, k + 1, k);
    await this.refine(flying, k, k);
  }

  /** Has the full copy take over from a light one once it is here. A loop changes over where its end dissolves into its start, so nobody sees it happen, and a flight while nobody is on it. */
  private async refine(shelf: (Layer | undefined)[], i: number, k: number) {
    const old = shelf[i], clip = old?.clip, key = `full ${clip?.src}`, shown = (l?: Layer) => !!l && (l === this.player.top || l === this.player.under);
    if (this.gone || this.around !== k || !old || !clip?.full || old.fine || this.coming.has(key) || !wantsFull(clip.weight!, 30)) return;
    const stop = new AbortController(), over = () => this.gone || stop.signal.aborted || shelf[i] !== old;
    this.coming.set(key, stop);
    let l: Layer | undefined;
    try {
      l = await this.copy(clip, clip.full, stop.signal);
      stop.signal.addEventListener("abort", () => l!.spool && l!.dispose());
      await l.spool?.whole;
      while (l.spool && !over() && !l.failed && (this.leg === i || shown(old))) await new Promise(r => setTimeout(r, 200));
      if (over() || l.failed) { l.twin?.dispose(); l.dispose(); } else await this.trade(shelf, i, old, l);
    } catch (error) { if (!stop.signal.aborted) console.info("The light copy of a film has to do.", error); } finally { this.coming.delete(key); }
  }
  private async trade(shelf: (Layer | undefined)[], i: number, old: Layer, l: Layer) {
    shelf[i] = l;
    if (!l.spool) this.renderer.initTexture(l.texture);
    const on = [old, old.twin].find(x => x && x === this.player.top);
    this.leaving.push(old, ...old.twin ? [old.twin] : []);
    if (!on) return;
    on.twin = l;
    // While nothing moves there is no seam to wait for.
    const v = l.video!;
    if (old.fine || !on.video!.paused) return;
    await new Promise(done => { v.addEventListener("seeked", done, { once: true }); v.currentTime = on.time; });
    if (this.player.top === on && on.video!.paused) this.player.show(l, .4); else if (this.player.top !== l) l.rewind();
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
    const f = this.leg < 0 ? undefined : this.flight(this.leg), now = this.flying[this.leg]?.time ?? 0;
    return !!f && now >= Math.max(f.land - 2.1, (f.name?.[1] ?? 0) + 1.25);
  }
  /** How long ago the name of the place ahead came up, and how long ago it began to go. */
  private named(): [number, number] | undefined {
    const f = this.leg < 0 ? undefined : this.flight(this.leg), now = this.flying[this.leg]?.time ?? 0;
    return f?.name && now >= f.name[0] ? [now - f.name[0], now - f.name[1]] : undefined;
  }

  /** Whether there is film from here to there, or enough of it to set off. Otherwise the page turns through ink. */
  flies(from: number, to: number) { const k = Math.min(from, to); return Number.isInteger(from) && Math.abs(to - from) === 1 && !this.flying[k]?.failed && this.flying[k]?.spool?.left(to < from, this.flight(k)!.land) === 0; }
  /** About how many seconds it takes until there is, if that film is arriving or comes next. */
  soon(from: number, to: number) {
    const k = Math.min(from, to), f = this.flight(k), l = this.flying[k];
    if (!f || l?.failed || this.lost.has(f.clip) || Math.abs(to - from) !== 1) return;
    if (l?.spool) return l.spool.left(to < from, f.land);
    if (to < from || !this.tending) return;
    const all = loads.takes(f.clip.weight ?? 0) - f.land;
    return loads.left + .5 + (all < patience.flight ? Math.max(0, all) : 0);
  }
  /** How fast a flight may run at each step, whichever way it goes: never so fast that the camera turns more than 50 degrees a second. */
  private swift(f: Flight) {
    const { view, step } = f, cut = Math.floor((f.turn ?? -1) / step), reach = Math.ceil(.7 / step);
    const turns = view.slice(1).map((b, i) => {
      const a = view[i], dot = Math.abs(a[3] * b[3] + a[4] * b[4] + a[5] * b[5] + a[6] * b[6]) / (Math.hypot(a[3], a[4], a[5], a[6]) * Math.hypot(b[3], b[4], b[5], b[6]));
      return i === cut ? 0 : 2 * Math.acos(Math.min(1, dot)) * 180 / Math.PI / step;
    });
    const most = turns.map((_, i) => Math.min(1.8, 50 / Math.max(1, ...turns.slice(Math.max(0, i - reach), i + reach + 1))));
    return most.map((_, i) => { const near = most.slice(Math.max(0, i - reach), i + reach + 1); return near.reduce((a, b) => a + b) / near.length; });
  }
  private readonly limits = new Map<Flight, number[]>();
  private limit(f: Flight) {
    let limit = this.limits.get(f);
    if (!limit) this.limits.set(f, limit = this.swift(f));
    return limit;
  }

  /** A flight that can follow the scrolling: when it lands, where it stands, which place on the page each moment of it is, how fast it may run there, and a way to show that moment. It answers with the moment it could show. */
  reel(k: number) {
    const l = this.flying[k], f = this.flight(k), spool = l?.spool;
    if (!l || !f || !spool || spool.failed) return;
    const limit = this.limit(f), read = (list: number[], time: number) => { const i = clamp(time / f.step, 0, list.length - 1), a = Math.floor(i); return mix(list[a], list[a + 1] ?? list[a], i - a); };
    return {
      land: f.land, now: this.leg === k ? spool.time : undefined, at: (time: number) => read(f.page, time), most: (time: number, back?: boolean) => Math.min(read(limit, time), back ? Infinity : spool.most(time)),
      show: (time: number, speed: number) => {
        const now = spool.show(this.renderer, time, speed);
        this.alive = -1;
        // The place stays on screen until the flight has a picture to show.
        if (this.leg !== k && !spool.late) { this.leg = k; this.player.show(l, .4); this.letter(); }
        return now;
      },
    };
  }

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
    const menu = this.leg < 0 ? undefined : this.flight(this.leg)?.menu, now = (this.flying[this.leg]?.time ?? 0) + .3;
    return menu?.filter(([from]) => from <= now).at(-1)?.[1];
  }
  gust() {}
  ease() {}
  seconds(k: number) { return this.flight(k)?.seconds ?? 11.5; }
  perform(i: number) { return rests[this.shores[i]].perform; }
  /** How alive the scene is, when film rather than a clock decides. */
  act(i: number) {
    if (this.alive === i) return 1;
    const f = this.leg === i - 1 ? this.flight(this.leg) : undefined, l = this.flying[i - 1];
    return f && l ? clamp((l.time - f.land) / (f.done - f.land)) : undefined;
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

  /** A flight moves with the scrolling. Once it has landed it goes on by itself until the loop of the place takes over, and under it while that comes in. */
  private roll({ page, riding, dt }: View) {
    const l = this.flying[this.leg], f = this.flight(this.leg);
    if (this.leg >= 0 && !riding) {
      const on = page === this.leg + 1;
      if (on && f && l?.spool && !l.failed && l.time < (f.meets ?? f.land) - .001) { l.spool.show(this.renderer, l.time + dt, 1); return; }
      this.alive = on ? page : -1;
      this.leg = -1;
      this.player.show(this.resting(page), .7);
      this.letter();
    }
    const { top, under } = this.player;
    if (this.alive >= 0 && under !== top) under?.spool?.show(this.renderer, under.time + dt, 1);
  }

  /** The filmed camera, so ink keeps to the ground as the picture moves. */
  private aim(page: number) {
    const own = this.leg < 0 ? rests[this.shores[Math.round(page)]].view : undefined;
    if (own) { this.effects.reach.value = own[11] ?? 1; this.point(own); return; }
    const f = this.leg >= 0 ? this.flight(this.leg) : this.between(page).f;
    if (!f) return;
    const v = this.leg >= 0 ? this.flying[this.leg] : undefined, at = v ? v.time / f.step : page > 0 ? f.view.length - 1 : 0;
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
    this.roll(view);
    // The first moments of the flights on either side lie ready, so a scroll moves the picture at once.
    if (page === goal) for (const [i, back] of [[page, false], [page - 1, true]] as const) {
      const l = this.flying[i], { top, under } = this.player;
      if (l?.spool && l !== top && l !== under) l.spool.rest(this.renderer, back ? this.flight(i)!.land : 0, back);
    }
    this.player.update(dt, still);
    if (this.leaving.length) this.leaving = this.leaving.filter(l => { const on = l === this.player.top || l === this.player.under; if (!on) l.dispose(); return on; });
    // The films around the next place start to come during the way there, as soon as all of this flight is here.
    if (this.around !== goal && (!view.riding || this.flying[this.leg]?.spool?.complete)) void this.tend(goal);

    const { t, a, b } = this.between(page), s = smooth(.2, .8, t);
    // Fill the window and keep a sliver spare, so the picture can lean towards the pointer.
    this.keep.set(mix(a.keep[0], b.keep[0], s), mix(a.keep[1], b.keep[1], s));
    this.sway.lerp({ x: still ? 0 : view.pointer?.x ?? 0, y: still ? 0 : view.pointer?.y ?? 0 }, approach(2.4, dt));
    const wide = this.aspect / (16 / 9), room = .972, x = room * Math.min(1, wide), y = room * Math.min(1, 1 / wide);
    film.uFit.value.set(x, y, clamp(this.keep.x - x / 2, .014, .986 - x) + this.sway.x * .011, clamp(this.keep.y - y / 2, .014, .986 - y) + this.sway.y * .009);
    // Close things slide a little further than the rest, and never quite stop: a still picture has room in it too.
    const now = shared.uTime.value, drift = still ? 0 : .1;
    // A flight has no room to lean in, so the picture straightens up before it sets off.
    this.room += ((this.player.top?.spool || (this.player.top?.video && (!this.player.top.near || goal !== page)) ? 0 : 1) - this.room) * approach(goal !== page ? 9 : 1.6, dt);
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
    for (const l of this.leaving) l.dispose();
    for (const l of [...this.stills, ...this.loops, ...this.flying]) { l?.twin?.dispose(); l?.dispose(); }
    clear();
    this.effects.dispose();
    this.title.dispose();
    this.noise.dispose();
    this.renderer.dispose();
  }
}

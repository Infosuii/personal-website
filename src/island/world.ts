import * as T from "three";
import { breeze } from "./breeze";
import { airborne, drift, geese, streams } from "./drift";
import { crane, ember, fish, letter } from "./actors";
import { bird } from "./eagle";
import { anywhere, flights } from "./flights";
import { bitKinds, leafKinds, Sheets, stemKinds, type Stem } from "./foliage";
import { approach, clamp, mix, shared, smooth } from "./globals";
import { meadow } from "./grass";
import { loadModel, matter } from "./kit";
import { Land } from "./land";
import { layout } from "./layout";
import { Guide, type Circle } from "./guide";
import { aim, framing, place } from "./lens";
import { apply, blank, blend, inkHour, nightfall, parse } from "./palette";
import { hours as named } from "./places/hours";
import { Site, type Lamp, type Place } from "./places";
import { places } from "./places/index";
import { grade, post } from "./post";
import { shade } from "./shade";
import { sky } from "./sky";
import { ranges, terrain } from "./terrain";
import { woodland, type Form, type Species } from "./trees";
import { water } from "./water";

export type View = {
  dt: number;
  /** 0 is the opening, 1 the first project. Fractions are part of the way through a flight. */
  page: number;
  /** Where the flight is headed. Equal to `page` at rest. */
  goal: number;
  stage: number[];
  pointer?: { x: number; y: number };
  still: boolean;
  veil: number;
  ink: boolean;
  /** The technical write-up is open: the scene becomes the drawing beside it. */
  read: boolean;
  /** Which strip of paper in the grove is chosen. */
  focus?: number;
  /** Somebody is moving the flight with the scroll wheel. */
  riding?: boolean;
};

/** Whatever leads the way: its meshes, and how they follow the motion. */
export type Actor = { meshes: T.Object3D[]; shade: T.Object3D[]; lamp?: Lamp; update(guide: Guide, dt: number, time: number, dark: number): void; cut(): void };

type Assets = { stems: Sheets<Stem>; leaves: Sheets<Species>; bits: Sheets<typeof bitKinds[number]> };

export class World {
  readonly renderer: T.WebGLRenderer;
  readonly camera = new T.PerspectiveCamera(40, 1, .12, 5200);
  readonly software: boolean;
  /** Graphics built into an ordinary laptop, going by its name. */
  readonly modest: boolean;
  readonly effects: ReturnType<typeof post>;
  private readonly scene = new T.Scene();
  private readonly land: Land;
  private readonly ground = terrain();
  private readonly far: ReturnType<typeof ranges>;
  private readonly field: ReturnType<typeof meadow>;
  private readonly sea: ReturnType<typeof water>;
  private readonly sun: ReturnType<typeof shade>;
  private readonly air: ReturnType<typeof drift>;
  private readonly wind = streams(26);
  private readonly sway: ReturnType<typeof breeze>;
  private readonly birds = geese();
  private readonly plan: ReturnType<typeof layout>;
  private readonly sheets: Assets;
  private readonly forms = new Map<string, Form>();
  private readonly sites = new Map<number, Site>();
  private readonly pending = new Map<number, Promise<void>>();
  private readonly guides: Guide[] = [];
  private actors: Record<string, Actor> = {};
  private readonly hours: ReturnType<typeof parse>[] = [];
  private readonly washes: ReturnType<typeof parse>[] = [];
  /** The hour some flights pass through on their way to the next. */
  private readonly between: (ReturnType<typeof parse> | undefined)[] = [];
  private readonly light = blank();
  private readonly lens = framing();
  private readonly frustum = new T.Frustum();
  private readonly vp = new T.Matrix4();
  private readonly hit = new T.Vector3();
  private readonly lean = new T.Vector2();
  private time = 20;
  private gusting = 0;
  private gustTarget = 0;
  private windStart = true;
  private quality = 1;
  private now = { k: 0, next: 0, turn: 0, rush: 0, quiet: 1 };
  private disposed = false;
  private slips: string[] = [];
  private queue: Promise<void> = Promise.resolve();
  width = 1;
  height = 1;

  /** Raises the island and dresses every stop, so nothing is left to fetch or compile once the visitor sets off. */
  static async create(canvas: HTMLCanvasElement, shores: string[], slips: string[], progress: (n: number) => void) {
    const context = canvas.getContext("webgl2", { alpha: false, antialias: false, powerPreference: "high-performance", stencil: false });
    if (!context) throw new Error("WebGL 2 is unavailable");
    const names = shores.map(s => places[s] ? s : "maple"), world = new World(canvas, context, names.map(s => places[s]), names);
    world.slips = slips;
    const share = shores.map(() => 0), report = () => progress(.08 + .74 * share.reduce((a, b) => a + b, 0) / share.length);
    report();
    const cast = world.cast();
    const t0 = performance.now();
    await Promise.all([cast, ...shores.map((_, i) => world.ready(i, n => { share[i] = n; report(); }))]);
    if (import.meta.env.DEV) console.info("dress", Math.round(performance.now() - t0));
    return world;
  }

  private async cast() {
    const [hawk, dart, carp, paper] = await Promise.all(["eagle", "swallow", "koi", "origami"].map(loadModel));
    await Promise.all((["cedar", "maple"] as const).map(kind => this.sheets.leaves.need(kind)));
    this.scene.add(woodland(this.land, this.sheets.leaves.texture, this.guides.flatMap(g => [...g.trace(4), ...g.trace(4, 1)]), this.plan.seats.map(s => s.world(0, -10))));
    this.actors = {
      eagle: bird(hawk), swallow: bird(dart, { size: .8, beats: 1.9, gold: .5, trail: .35, broad: 1 }), ember: ember(), letter: letter(), slip: letter(.6), crane: crane(paper), koi: fish(carp, this.sea.uniforms.uRings),
    };
    for (const a of Object.values(this.actors)) { this.scene.add(...a.meshes); if (a.shade.length) this.sun.casters.add(...a.shade); }
  }

  /** Draws every stop and the middle of every flight once behind the loading screen, then times the frames to pick a level of detail. */
  async warm(progress: (n: number) => void, _start?: number) {
    const t0 = performance.now(), times: Record<string, number> = {};
    const gl = this.renderer.getContext(), pixel = new Uint8Array(4), frame = () => new Promise(requestAnimationFrame);
    const last = this.stops.length - 1, spots: number[] = [];
    // Software rendering shows stills, so there is nothing to rehearse beyond the first picture.
    for (let k = 0; k <= (this.software ? 0 : last); k++) { spots.push(k); if (k < last && !this.software) spots.push(k + .3, k + .5, k + .65, k + .82); }
    const draw = (page: number, ink = false) => {
      this.render({ dt: 1 / 60, page, goal: page % 1 ? Math.ceil(page) : page, stage: this.stops.map(() => .9), still: false, veil: .5, ink, read: false });
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    };
    let done = 0;
    for (const page of spots) { draw(page); await frame(); progress(.82 + .09 * ++done / spots.length); }
    if (!this.software) draw(0, true);
    times.warm = Math.round(performance.now() - t0);
    let cost = 0;
    const levels = this.modest ? [.5, .25, 0] : [1, .75, .5, .25, 0];
    const samples = spots.filter((_, i) => spots.length < 9 || i % 2 === 0);
    if (!this.software) for (const [tier, q] of levels.entries()) {
      this.setQuality(q);
      this.resize(this.width, this.height, devicePixelRatio);
      cost = 0;
      for (const [i, page] of samples.entries()) {
        draw(page);
        const t = performance.now();
        draw(page); draw(page);
        cost = Math.max(cost, (performance.now() - t) / 2);
        progress(.91 + .08 * (tier + (i + 1) / samples.length) / levels.length);
        await frame();
        if (cost >= 15 && q > 0) break;
      }
      if (cost < 15) break;
    }
    times.bench = Math.round(performance.now() - t0 - times.warm);
    if (import.meta.env.DEV) console.info("warm", JSON.stringify({ ...times, cost, quality: this.quality }));
    progress(1);
    this.time = 20;
    this.windStart = true;
    this.wind.uniforms.uSurge.value = 0;
    this.wind.uniforms.uShow.value = 0;
    this.guides.forEach(g => g.reset(0, this.time));
    Object.values(this.actors).forEach(a => a.cut());
    return cost;
  }

  private constructor(canvas: HTMLCanvasElement, context: WebGL2RenderingContext, private readonly stops: Place[], private readonly names: string[]) {
    this.renderer = new T.WebGLRenderer({ canvas, context, antialias: false });
    this.renderer.outputColorSpace = T.LinearSRGBColorSpace;
    this.renderer.info.autoReset = false;
    if (!context.getExtension("EXT_color_buffer_float") && !context.getExtension("EXT_color_buffer_half_float")) throw new Error("This graphics card can't draw in high range");
    const info = context.getExtension("WEBGL_debug_renderer_info");
    this.software = !!info && /swiftshader|llvmpipe|software/i.test(String(context.getParameter(info.UNMASKED_RENDERER_WEBGL)));
    this.modest = this.software || /intel(?!.*arc)|uhd|iris|mali|adreno|powervr/i.test(String(info && context.getParameter(info.UNMASKED_RENDERER_WEBGL)));
    const small = this.software;
    this.sheets = {
      stems: new Sheets(this.renderer, "stems", stemKinds, small ? 1024 : 2048, small ? 512 : 1024),
      leaves: new Sheets(this.renderer, "leaves", leafKinds, small ? 768 : 1536, small ? 192 : 384),
      bits: new Sheets(this.renderer, "bits", bitKinds, 256, 64),
    };
    this.land = new Land(this.renderer);
    this.sway = breeze(this.renderer);
    this.plan = layout(stops, this.names);
    this.land.bake(this.plan.stamps, this.plan.biomes, this.plan.bare);
    this.far = ranges(this.renderer);
    this.field = meadow(this.land, this.sheets.stems.texture);
    this.sea = water(this.renderer);
    this.sun = shade(this.renderer, this.software ? 1024 : 2048);
    this.air = drift(this.sheets.bits.texture, 900);
    this.effects = post(this.renderer, this.software);
    stops.forEach((p, i) => {
      this.hours.push(parse(p.hour, this.plan.seats[i].heading));
      this.washes.push(parse(inkHour(p.hour), this.plan.seats[i].heading));
      const mid = i < stops.length - 1 ? this.flight(i).through : undefined;
      this.between.push(mid && parse(named[mid.hour as keyof typeof named], this.plan.seats[i + 1].heading + mid.turn * Math.PI / 180));
    });
    this.scene.add(this.ground.group, this.far.mesh, this.field.group, this.sea.mesh, sky(), this.air.mesh, this.wind.mesh, this.birds.mesh);
    for (let k = 0; k < stops.length - 1; k++) {
      const route = this.flight(k), rest = (i: number): Circle | undefined => {
        const at = stops[i].soar;
        if (!at) return;
        const [x, z] = this.plan.seats[i].world(at[0], at[2]);
        return { center: new T.Vector3(x, Math.max(0, this.land.at(x, z)) + at[1], z), radius: at[3] };
      };
      // Only things with wings circle while they wait.
      const wings = route.guide === "eagle" || route.guide === "swallow";
      this.guides.push(new Guide(route, [this.plan.seats[k], this.plan.seats[k + 1]], this.land, wings ? [rest(k), rest(k + 1)] : [], this.rest(k), this.rest(k + 1)));
      this.guides[k].reset(0, this.time);
    }
  }

  /** One step less detail, for a machine that turned out busier than it was behind the loading screen. */
  ease() {
    if (this.software || this.quality <= 0) return;
    this.setQuality(Math.max(0, this.quality - .25));
    this.resize(this.width, this.height, devicePixelRatio);
  }

  /** True while one look is still spreading over another. */
  get turning() { return grade.uTurn.value.z < 1; }
  /** Text may appear once even the ragged edge of the wash has passed it. */
  get uncovered() {
    const { x, y, z, w } = grade.uTurn.value;
    return z >= (w === 0 && x === .5 && y === .5 ? .65 : .96);
  }
  has(i: number) { return this.sites.has(i); }

  /** Fetches, builds and compiles one stop. Safe to call as often as you like. */
  ready(i: number, progress: (n: number) => void = () => {}) {
    let work = this.pending.get(i);
    if (!work) this.pending.set(i, work = this.dress(i, progress).catch(error => { this.pending.delete(i); throw error; }));
    return work;
  }

  private async dress(i: number, progress: (n: number) => void) {
    const place = this.stops[i], seat = this.plan.seats[i], kit: Record<string, T.BufferGeometry> = {};
    const jobs: Promise<unknown>[] = place.models.map(async name => { kit[name] = await loadModel(name); });
    if (place.stems) jobs.push(this.sheets.stems.need(place.stems));
    jobs.push(...place.species.map(s => this.sheets.leaves.need(s)));
    jobs.push(...(place.litter ?? []).map(kind => this.sheets.bits.need(kind)));
    const { kind } = place.drift;
    if (kind in airborne && airborne[kind] < bitKinds.length) jobs.push(this.sheets.bits.need(kind as typeof bitKinds[number]));
    let done = 0;
    await Promise.all(jobs.map(j => j.then(() => progress(.75 * ++done / jobs.length))));
    if (this.disposed) return;
    // One at a time, with a breath between, so the loading screen keeps moving.
    const before = this.queue;
    let done_ = () => {};
    this.queue = new Promise<void>(ok => { done_ = ok; });
    await before;
    await new Promise(requestAnimationFrame);
    const site = new Site(seat, kit, this.land, this.sheets, this.forms, matter, i * 7919 + 17);
    site.slips = this.slips;
    place.build(site);
    done_();
    site.group.visible = site.shade.visible = false;
    // Link the shaders off the main thread where the browser can, so arriving never stalls.
    await Promise.all([this.renderer.compileAsync(site.group, this.camera, this.scene), this.renderer.compileAsync(site.shade, this.camera, this.sun.casters)]);
    if (this.disposed) return site.dispose();
    this.scene.add(site.group);
    this.sun.casters.add(site.shade);
    this.sites.set(i, site);
    site.groves.forEach(g => g.thin(mix(.5, 1, this.quality)));
    progress(1);
  }

  resize(w: number, h: number, ratio: number) {
    this.width = w;
    this.height = h;
    const cap = this.software ? 4.2e5 : 3.7e6;
    const dpr = Math.min(ratio, 2, Math.sqrt(cap / (w * h))) * mix(.62, 1, this.quality);
    const x = Math.max(2, Math.round(w * dpr)), y = Math.max(2, Math.round(h * dpr));
    this.renderer.setSize(x, y, false);
    this.effects.resize(x, y);
    this.sea.resize(x >> 1, y >> 1);
  }

  setQuality(q: number) {
    this.quality = clamp(q);
    this.field.setQuality(this.software ? 0 : this.quality);
    this.effects.samples(this.quality < .5 ? 2 : 4);
    this.sun.every = this.quality < .5 ? 2 : 1;
    this.sites.forEach(s => s.groves.forEach(g => g.thin(mix(.5, 1, this.quality))));
    this.air.density(mix(.45, 1, this.quality));
  }

  gust(power = 1) { this.gustTarget = power; }

  private flight(k: number) {
    return flights[`${this.names[k]}>${this.names[k + 1]}`] ?? anywhere;
  }

  /** Seconds a flight takes. */
  seconds(k: number) { return this.flight(k)?.seconds ?? 7; }
  labels(k: number) { return this.stops[k].labels ?? []; }
  /** How far a label has come in, from 0 to 1. */
  cue(k: number, label: number, stage: number) {
    const own = this.sites.get(k)?.cues[label];
    return own ?? clamp((stage - (this.stops[k].labels![label].from ?? 0)) / .06);
  }
  /** The guide itself sets the pace here, instead of a clock. */
  guided(k: number) { return !!this.stops[k].guided; }
  perform(k: number) { return this.stops[k].perform ?? 4; }
  tone(k: number) { return this.stops[k].hour.ink; }
  /** While a guide is bringing a scene to life, how much of its act it has done. */
  act(k: number) {
    const g = this.guides[k - 1];
    return g && g.lead > .02 && g.outward ? g.coda >= 0 ? g.closing : g.coda === -1 ? 0 : undefined : undefined;
  }
  /** Jump straight to a stop: guides go back to circling. */
  cut(k: number) {
    this.sway.settle();
    this.guides.forEach((g, i) => g.reset(i < k ? 1 : 0, this.time));
    Object.values(this.actors).forEach(a => a.cut());
  }

  private rest(k: number) { return place(this.stops[k].shot, this.plan.seats[k], this.land); }

  render(view: View) { this.update(view); this.draw(view); }

  update(view: View) {
    const { camera } = this, dt = view.still ? 0 : view.dt, aspect = this.width / this.height, ink = view.ink || view.read;
    this.time += dt;
    const time = this.time, top = this.stops.length - 1, k = clamp(Math.floor(view.page + 1e-6), 0, top), next = Math.min(top, k + 1), t = view.page - k;

    // Light
    const [d0, d1] = this.flight(k)?.dusk ?? [.35, .65], turn = smooth(d0, d1, t);
    const hours = ink ? this.washes : this.hours;
    grade.uInk.value = ink ? 1 : 0;
    const wash = grade.uTurn.value;
    if (wash.z < 1) wash.z = view.still ? 1 : Math.min(1, wash.z + view.dt / (wash.w ? .78 : 1.22));
    const mid = this.between[k], span = this.flight(k)?.through?.span;
    if (!mid || !span || ink) blend(this.light, hours[k], hours[next], turn);
    else if (t < span[2]) blend(this.light, hours[k], mid, smooth(span[0], span[1], t));
    else nightfall(this.light, mid, hours[next], clamp((t - span[2]) / (span[3] - span[2])));
    const breeze = apply(this.light, time * .0035), gloom = (i: number) => this.stops[i].hour.ink === "light" ? 1 : 0;
    // Away from its resting shot a dark place is seen without its sun, so open the lens a little.
    const dark = ink ? 0 : mix(gloom(k), gloom(next), turn);
    grade.uExposure.value *= 1 + .55 * dark * Math.sin(Math.PI * clamp(t));
    this.air.set(this.stops[k].drift, this.stops[next].drift, smooth(d0 - .08, d1 - .04, t));

    // The guide first, then the camera behind it
    const f = this.lens, going = Math.sign(view.goal - view.page), moving = t > 1e-5 || going !== 0;
    const onstage = new Set<string>();
    this.guides.forEach((g, i) => {
      if (!g || view.still) return;
      const mine = i === k && (t > 1e-5 || going > 0) || i === k - 1 && t < 1e-5 && going < 0;
      if (mine || Math.abs(view.page - i - .5) < 1.6) g.update(dt, time, clamp(view.page - i), mine ? going : 0);
      if (Math.abs(view.page - i - .5) <= .5001) { onstage.add(g.route.guide); this.actors[g.route.guide].update(g, dt, time, dark); }
    });
    for (const [name, a] of Object.entries(this.actors)) for (const m of [...a.meshes, ...a.shade]) m.visible = onstage.has(name);
    const easing = t < 1e-5 ? [k - 1, k].find(i => this.guides[i]?.settling) : k;
    if (easing === undefined) f.set(this.rest(k));
    else this.guides[easing].frame(clamp(view.page - easing), f);
    const calm = 1 - Math.min(1, Math.sin(Math.PI * clamp(t)) * 3);
    this.lean.lerp(view.pointer && !view.still ? new T.Vector2(view.pointer.x, view.pointer.y) : new T.Vector2(), approach(2.2, view.dt));
    if (view.read) f[8] += .17;
    const drift = Math.sin(time * .31) * .05 + this.lean.x * .2 * calm, facing = Math.atan2(f[3] - f[0], f[5] - f[2]);
    f[0] -= Math.cos(facing) * drift;
    f[2] += Math.sin(facing) * drift;
    f[1] += Math.sin(time * .43 + 1) * .025 + this.lean.y * .1 * calm;
    f[1] = Math.max(f[1], this.land.at(f[0], f[2]) + .5);
    aim(camera, f, aspect);
    this.vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    this.frustum.setFromProjectionMatrix(this.vp);

    // Wind blows across the frame, and harder while the camera is in flight
    const look = Math.atan2(f[3] - f[0], -(f[5] - f[2])), rush = Math.sin(Math.PI * clamp(t));
    // Keep the weather down in the groves without losing the ridges above them.
    shared.uFog.value.x *= 1 - rush * .32 * smooth(.006, .019, shared.uFog.value.x);
    this.gusting = mix(this.gusting, this.gustTarget, approach(8, dt));
    this.gustTarget *= Math.exp(-1.1 * dt);
    const across = look - Math.PI / 2 + .35, w = shared.uWind.value, strength = breeze * (1 + .3 * rush) + this.gusting * .5;
    const offset = shared.uWindOffset.value, trail = shared.uWindTrail.value;
    if (this.windStart) {
      w.set(Math.sin(across), -Math.cos(across), strength, 0);
      offset.set(0, 0);
      trail.forEach((p, i) => p.set(-w.x, -w.y).multiplyScalar(i * (3.2 + 6.2 * strength)));
      this.windStart = false;
    }
    const angle = Math.atan2(w.x, -w.y), delta = across - angle;
    const direction = angle + Math.atan2(Math.sin(delta), Math.cos(delta)) * approach(.7, dt);
    // Integrate the gust front. Rotating all the distance travelled so far with
    // the current direction makes a field jump, especially after a long idle.
    const power = mix(w.z, strength, approach(1.6, dt)), step = dt * (3.2 + 6.2 * power);
    w.set(Math.sin(direction), -Math.cos(direction), power, w.w + step);
    offset.x += w.x * step;
    offset.y += w.y * step;
    // A one-second history covers the longest-lived leaf in the canopy.
    if (Math.floor(time) !== Math.floor(time - dt)) {
      for (let i = trail.length - 1; i > 0; i--) trail[i].copy(trail[i - 1]);
      const excess = (time % 1) * (3.2 + 6.2 * power);
      trail[0].set(offset.x - w.x * excess, offset.y - w.y * excess);
    }
    shared.uGust.value.w = 0;
    shared.uTime.value = time;
    shared.uDapple.value.set(ink ? .35 : .72, .31 + time * .0011, .08 + time * .0005, 0);
    this.air.uniforms.uSurge.value = Math.max(rush * .8, this.gusting);
    this.wind.uniforms.uShow.value = mix(this.wind.uniforms.uShow.value, rush * .8 + this.gusting * .7, approach(2, dt));
    this.wind.uniforms.uSurge.value += dt * rush * .16;
    this.wind.uniforms.uAnchor.value.lerpVectors(this.plan.seats[k].origin, this.plan.seats[next].origin, smooth(0, 1, t));

    // The pointer combs the grass
    const touch = shared.uTouch.value;
    if (view.pointer && !view.still) {
      const ray = this.hit.set(view.pointer.x, view.pointer.y, .5).unproject(camera).sub(camera.position).normalize();
      let s = 1.5;
      for (let i = 0; i < 40 && s < 60; i++) { const y = camera.position.y + ray.y * s - this.land.at(camera.position.x + ray.x * s, camera.position.z + ray.z * s); if (y < .5) break; s += Math.max(.25, y * .45); }
      const x = camera.position.x + ray.x * s, z = camera.position.z + ray.z * s, on = s < 55 ? calm : 0;
      for (let i = 0; i < 4; i++) {
        const q = touch[i], e = q.w < .005 ? 1 : approach(9 - i * 2, dt), r = clamp(s * .1, .9, 3.4);
        if (on) q.set(mix(q.x, x, e), mix(q.y, z, e), mix(q.z, r * (1 - i * .12), e), q.w);
        q.w = mix(q.w, on * (.8 - i * .17), approach(5, dt));
      }
    } else for (let i = 0; i < 4; i++) touch[i].w *= Math.exp(-3 * dt);
    touch[5].set(camera.position.x, camera.position.z, 1.7, .55 + .35 * rush);
    // Wings press the grass flat where they pass low.
    const near = this.guides[t > 1e-5 || going > 0 ? k : k - 1];
    const press = near ? clamp(1.25 - (near.at.y - this.land.at(near.at.x, near.at.z) - 1.4) / 2.6) * clamp(near.lead * 2) * .9 : 0, far = !near || Math.hypot(touch[4].x - near.at.x, touch[4].y - near.at.z) > 4;
    // Another guide taking over lets the old patch stand up before a new one goes down.
    touch[4].w = mix(touch[4].w, far && touch[4].w > .02 ? 0 : press, approach(far ? 9 : 6, dt));
    if (near && (!far || touch[4].w <= .02)) { touch[4].x = near.at.x; touch[4].y = near.at.z; touch[4].z = 2.6; }

    // Places
    const lamps: Lamp[] = [];
    shared.uInked.value = ink ? 1 : 0;
    this.sites.forEach((site, i) => {
      const away = Math.abs(view.page - i), on = away < 1.02;
      site.group.visible = site.shade.visible = on;
      if (!on) return;
      const beat = { time, dt, near: 1 - Math.min(1, away), stage: view.stage[i] ?? 0, guide: this.act(i) === undefined ? undefined : this.guides[i - 1]!.at, still: view.still, focus: view.focus ?? -1 };
      site.ticks.forEach(fn => fn(beat));
      lamps.push(...site.lamps);
    });
    this.sway.update(f[0], f[2], dt);
    for (const a of Object.values(this.actors)) if (a.lamp && a.meshes[0].visible && a.lamp.power > .01) lamps.push(a.lamp);
    const score = (x: Lamp) => x.power * x.reach / (8 + x.at.distanceTo(camera.position));
    lamps.sort((a, b) => score(b) - score(a));
    const lit = shared.uLampCount.value = Math.min(8, lamps.filter(x => x.power > .001).length);
    for (let i = 0; i < lit; i++) {
      const x = lamps[i], u = shared.uLamps.value[i];
      const flick = 1 - x.flicker * (.5 + .5 * Math.sin(time * 11 + i * 7) * Math.sin(time * 5.3 + i * 3));
      u.set(x.at.x, x.at.y, x.at.z, x.reach);
      shared.uLampColor.value[i].copy(x.color).multiplyScalar(x.power * flick);
    }

    this.now = { k, next, turn, rush, quiet: moving ? 1 - smooth(0, .12, t) * (1 - smooth(.86, 1, t)) : 1 };
    this.birds.uniforms.uFrom.value.set(f[0] + Math.sin(look + .35) * 190 + Math.sin(time * .02) * 60, 46, f[2] - Math.cos(look + .35) * 190 + Math.cos(time * .02) * 60, -time * .02);
    this.ground.follow(f[0], f[2]);
    this.sea.follow(f[0], f[2]);
    this.field.update(camera, this.frustum);
    this.sea.uniforms.uCalm.value = mix(this.stops[k].calm ?? .3, this.stops[next].calm ?? .3, turn);

    camera.getWorldDirection(this.hit);
    this.hit.setY(0).normalize().multiplyScalar(mix(48, 30, rush) * .72).add(camera.position);
    this.hit.y = Math.max(0, this.land.at(this.hit.x, this.hit.z));
  }

  draw(view: View) {
    const { camera, renderer } = this, { k, next, turn, rush, quiet } = this.now, ink = view.ink || view.read;
    const reach = mix(48, 30, rush);
    renderer.info.reset();
    this.sun.render(this.hit, reach);
    // Keep the river reflecting right up to its spring, independent of dusk.
    const along = view.page - k;
    const water = this.flight(k).level !== undefined ? smooth(.08, .32, along) : smooth(.22, .76, along);
    const mirrored = mix(this.stops[k].mirror ? 1 : 0, this.stops[next].mirror ? 1 : 0, water);
    this.sea.uniforms.uMirrored.value = mirrored;
    if (mirrored) {
      this.field.group.visible = this.sea.mesh.visible = false;
      this.sea.reflect(this.scene, camera);
      this.field.group.visible = this.sea.mesh.visible = true;
    }
    renderer.setRenderTarget(this.effects.scene);
    renderer.clear();
    renderer.render(this.scene, camera);
    const veil = grade.uVeil.value;
    // Paper needs a firmer wash behind the words than a sky does, and the write-up needs most of the sheet.
    if (view.read) veil.set(.985, .7, .16, 0);
    else veil.set((ink ? Math.min(.96, view.veil * 1.75) : view.veil) * quiet, (ink ? .37 : .33) + (this.stops[turn < .5 ? k : next].veil ?? 0), ink ? .28 : .4, 0);
    // Light words need a deeper mist behind them than dark ones do.
    const gloom = (i: number) => this.stops[i].hour.ink === "light" ? 1 : 0;
    grade.uVeilColor.value.copy(shared.uFogTint.value).lerp(shared.uHorizon.value, .4).multiplyScalar(ink ? 1 : 1 - .24 * mix(gloom(k), gloom(next), turn));
    this.effects.render(camera);
  }

  /** Where a point of a place falls on the screen, from 0 to 1. Behind the camera is off the page. */
  project(k: number, label: number) {
    const [x, y, z] = this.stops[k].labels![label].at, [a, b] = this.plan.seats[k].world(x, z), pin = this.sites.get(k)?.pins[label];
    const p = (pin ? pin.clone() : new T.Vector3(a, Math.max(0, this.land.at(a, b)) + y, b)).applyMatrix4(this.vp);
    return p.z > 1 ? undefined : { x: p.x * .5 + .5, y: .5 - p.y * .5 };
  }

  dispose() {
    this.disposed = true;
    this.sites.forEach(s => s.dispose());
    Object.values(this.sheets).forEach(s => s.dispose());
    this.scene.traverse(o => { const m = o as T.Mesh; if (m.isMesh) { m.geometry.dispose(); ([] as T.Material[]).concat(m.material).forEach(x => x.dispose()); } });
    this.sway.dispose(); this.land.dispose(); this.far.dispose(); this.sea.dispose(); this.sun.dispose(); this.effects.dispose();
    this.renderer.dispose();
  }
}

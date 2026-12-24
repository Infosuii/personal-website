import { launch, Spring } from "../island/guide";
import type { World as Island } from "../island/world";
import type { Driver } from "./slides";

export type State = { stop: number; moving: boolean; ink: boolean; read: boolean; ready: boolean; revealing?: boolean; dusk?: boolean; sky?: boolean;
  /** The camera is coming to rest at `stop`, so its words can already come in. */
  near?: boolean;
  /** What to say below a flight that follows the scrolling. Empty while there is nothing to say. */
  hint?: string };
export type Cue = { label: number; x: number; y: number; show: number; lane?: number };

/** A flight that can follow the scrolling: the second it lands, the second it stands at now, which place on the page a second is, how fast it may run there either way, and a way to show one. */
type Reel = { land: number; now?: number; at(time: number): number; most(time: number, back?: boolean): number; show(time: number, speed: number): number };

/** What a journey needs from the world, whether it is drawn live or played from film. */
type World = Pick<Island, "cut" | "resize" | "tone" | "gust" | "seconds" | "ease" | "act" | "guided" | "perform" | "render" | "uncovered" | "turning" | "project" | "cue" | "dispose"> & {
  effects: Pick<Island["effects"], "hold" | "paper">;
  labels(i: number): { lane?: number }[];
  /** Says no when there is no way to fly from here to there. */
  flies?(from: number, to: number): boolean;
  /** About how many seconds it takes until there is one, while its film is still loading. */
  soon?(from: number, to: number): number | undefined;
  /** Whether it is dark enough on the way there that words over the picture have to be light. */
  dusk?(page: number): boolean;
  /** The same for the menu, which has the sky behind it. */
  sky?(): boolean | undefined;
  /** Whether the flight is so close to its end that the words there can come in. */
  near?(): boolean;
  /** The flight after a stop, if it can follow the scrolling. */
  reel?(k: number): Reel | undefined;
  /** Whether the first place is on the sheet already, in ink. */
  sketched?: boolean;
};

const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));

/** Turns scrolling, keys and links into flights. It always comes to rest on a stop. */
export class Journey implements Driver {
  page: number;
  private goal: number;
  private readonly pace = new Spring();
  private flown = 0;
  private readonly beat = { time: 0, frames: 0 };
  private readonly stage: number[];
  private frame = 0;
  private last = 0;
  private readonly wheel = { at: 0, size: 0, sum: 0, lock: 0, hold: false };
  /** The flight somebody is scrolling through: the second it shows, how fast it runs, the second the wheel asks for, how long the wheel has been still, and which way it went last. `auto` is its direction when it goes by itself, after a key or a link. */
  private ride?: { k: number; time: number; speed: number; aim: number; idle: number; way: number; auto: number };
  /** Where somebody wants to go as soon as the film of the way there is here, since when, and how much of the wait is over. */
  private wish?: { to: number; since: number; part: number };
  private pointer?: { x: number; y: number };
  private state: State;
  private strip = -1;
  private told = -1;
  busy = false;
  still = false;

  constructor(
    private readonly world: World, start: number, private readonly count: number,
    ink: boolean, private readonly onState: (s: State) => void, private readonly onCues: (cues: Cue[]) => void,
  ) {
    this.page = this.goal = start;
    this.stage = Array.from({ length: count }, () => 0);
    this.state = { stop: start, moving: false, ink, read: false, ready: false };
  }

  private set(next: Partial<State>) {
    const s = { ...this.state, ...next };
    if ((Object.keys(s) as (keyof State)[]).every(k => s[k] === this.state[k])) return;
    this.state = s;
    this.onState(s);
  }

  /** The first picture soaks through the paper, or the drawing on it, from the seal. */
  begin(x: number, y: number, read: boolean) {
    this.world.cut(this.page);
    this.world.effects[this.world.sketched ? "hold" : "paper"](x, y);
    this.set({ ready: true, revealing: !this.still, read });
    this.wake();
  }

  resize() {
    this.world.resize(Math.max(1, innerWidth), Math.max(1, innerHeight), devicePixelRatio);
    this.wake();
  }
  wake() {
    // The warm-up owns the renderer until the seal comes down.
    if (this.state.ready && !this.frame) { this.last = 0; this.frame = requestAnimationFrame(t => this.tick(t)); }
  }
  setStill(still: boolean) {
    this.still = still;
    if (still && (this.ride || this.page !== this.goal)) this.go(this.goal, true);
    this.wake();
  }
  setBusy(busy: boolean) { this.busy = busy; if (busy) this.stay(); this.wake(); }

  setInk(ink: boolean, x = .9, y = .94) {
    if (ink === this.state.ink) return;
    this.world.effects.hold(x, y);
    this.set({ ink, revealing: !this.still && !this.state.read && this.world.tone(this.state.stop) === "light" });
    this.wake();
  }

  /** The write-up opens in front of the scene, which stays as it is. */
  open = false;
  /** Where the write-up was asked for before the camera had quite come to rest. */
  private asked?: [x: number, y: number];
  /** Opens the write-up: the scene soaks away into a drawing on paper, spreading from the button. */
  read(open: boolean, x = .3, y = .4) {
    if (this.state.near) this.asked = open ? [x, y] : undefined;
    if (this.asked && this.ride) this.board(this.state.stop, this.state.stop > this.ride.k ? 1 : -1);
    if (open === this.state.read || this.goal !== this.page) return;
    this.stay();
    if (this.open) { this.set({ read: open }); this.wake(); return; }
    this.world.effects.hold(x, y);
    this.set({ read: open, revealing: !this.still });
    this.wake();
  }

  /** One stop along flies there. Anything further turns the page through ink. */
  go(to: number, cut = false) {
    to = clamp(Math.round(to), 0, this.count - 1);
    if (this.wish?.to === to && !cut) return;
    this.stay();
    if (!cut && (this.ride || Math.abs(to - this.page) === 1) && this.board(to, to > (this.ride?.k ?? this.page - .5) ? 1 : -1)) return;
    if (to === this.goal && !this.ride && (!cut || this.goal === this.page)) return;
    if (to !== this.goal) this.asked = undefined;
    const read = this.state.read;
    if (!cut && !read && !this.still && Math.abs(to - this.page) === 1 && this.world.soon?.(this.page, to) !== undefined) {
      this.wish = { to, since: performance.now(), part: 0 };
      this.wake();
      return;
    }
    if (cut || read || this.still || Math.abs(to - this.page) > 1.001 || this.world.flies?.(this.page, to) === false) {
      this.world.effects.hold(to > this.page ? 1 : 0, .5, 1);
      this.page = this.goal = to;
      this.ride = undefined;
      this.stage.fill(0);
      this.world.cut(to);
      this.set({ read: false, revealing: !this.still });
      this.arrive();
    } else {
      if (this.goal === this.page) this.flown = 0;
      this.goal = to;
      this.set({ moving: true });
    }
    this.wake();
  }
  /** Stays put until the film of the way there is here, and then sets off by itself. If that would take too long, the page turns instead. */
  private wait(w: NonNullable<Journey["wish"]>) {
    const { to, since } = w, left = this.world.soon?.(this.page, to), gone = (performance.now() - since) / 1000;
    if (left && gone + left < 14) {
      w.part = Math.max(w.part, gone / (gone + left));
      this.set({ hint: `Loading the way there, ${Math.floor(w.part * 100)}%` });
      return;
    }
    this.stay();
    if (left || !this.board(to, to > this.page ? 1 : -1)) this.go(to, true);
  }
  /** Nobody wants to leave any more. */
  private stay() { if (this.wish) { this.wish = undefined; this.set({ hint: undefined }); } }
  next() { this.push(1); }
  previous() { this.push(-1); }

  /** At rest, set off. Under way, the same direction again skips to the end and the other one turns round. */
  private push(dir: number) {
    if (this.ride) {
      const { k, auto } = this.ride, to = dir > 0 ? k + 1 : k;
      if (auto === dir && this.flown > 1.2 && !this.state.near) this.go(to, true);
      else this.board(to, dir);
      return;
    }
    const going = Math.sign(this.goal - this.page);
    if (!going) this.go(this.goal + dir);
    else if (dir !== going) this.go(this.goal - going);
    // There is nothing left to skip once the camera is coming to rest.
    else if (this.flown > 1.2 && !this.state.near) this.go(this.goal, true);
  }

  /** Sets off on a flight that follows the scrolling, or changes who moves it: the wheel, or the flight itself. */
  private board(to: number, auto: number) {
    if (this.still || this.state.read || !(this.ride || Number.isInteger(this.page))) return false;
    const k = this.ride?.k ?? Math.min(this.page, to), reel = this.world.reel?.(k);
    if (!reel || (to !== k && to !== k + 1)) return false;
    if (!this.ride) {
      if (this.world.flies?.(this.page, to) === false) return false;
      const time = reel.now ?? (to > k ? 0 : reel.land);
      this.ride = { k, time, aim: time, speed: 0, idle: 0, way: to > k ? 1 : -1, auto };
      this.flown = 0;
    }
    if (this.asked && to !== this.goal) this.asked = undefined;
    this.ride.auto = auto;
    this.ride.idle = 0;
    this.goal = to;
    this.set({ moving: true, hint: "" });
    this.wake();
    return true;
  }

  /** Runs the film towards the moment the wheel asks for. */
  private steer(dt: number) {
    const r = this.ride!, reel = this.world.reel?.(r.k);
    if (!reel) { this.go(this.goal, true); return; }
    const { land } = reel, before = r.speed, pull = 4, most = reel.most(r.time, (r.auto || r.aim - r.time) < 0);
    r.idle += dt;
    this.flown += dt;
    if (r.auto) { r.aim = r.auto > 0 ? land : 0; r.speed += (r.auto * Math.min(r.auto > 0 ? 1 : 1.3, most) - r.speed) * (1 - Math.exp(-3 * dt)); }
    else {
      // Between two places the film never quite stops, or rain and leaves would hang in the air. Close to one it settles there.
      if (r.idle > .35) r.aim = r.aim > land - (r.way > 0 ? 1.4 : .5) ? land : r.aim < (r.way < 0 ? 1.4 : .2) ? 0 : r.aim + .1 * dt;
      r.speed = clamp(before + (pull * pull * (r.aim - r.time) - 2 * pull * before) * dt, -most, most);
      // It lands at the speed it was filmed at, because the picture lives on at that speed.
      if (r.aim >= land && r.time <= land) r.speed = Math.max(r.speed, Math.min(1, before + 2.2 * dt));
      if (r.aim <= 0) r.speed = Math.min(r.speed, Math.max(-.7, before - 2.2 * dt));
      this.goal = r.aim / land > (this.goal > r.k ? .35 : .65) ? r.k + 1 : r.k;
    }
    r.time = reel.show(clamp(r.time + r.speed * dt, 0, Math.max(land, r.time)), r.speed || (r.aim < r.time ? -.01 : .01));
    const there = r.aim >= land && r.time >= land - .002, back = r.aim <= 0 && r.time <= .002;
    if (there || back) {
      this.page = this.goal = there ? r.k + 1 : r.k;
      this.ride = undefined;
      this.arrive();
      return;
    }
    this.page = r.k + Math.min(.9999, Math.max(.0001, reel.at(r.time)));
    // The words of a place lift as soon as the camera leaves, and come in as it slows down.
    const end = r.speed < -.05 ? r.time > land - .5 : !!this.world.near?.(), start = r.time < (r.speed < -.05 ? 1.1 : .35);
    this.set({
      near: end || start || undefined, ...(end ? { stop: r.k + 1 } : start ? { stop: r.k } : {}),
      hint: r.auto || end || start || r.idle < .4 ? "" : "Keep scrolling", dusk: this.world.dusk?.(this.page), sky: this.world.sky?.(),
    });
  }

  private arrive() {
    this.pace.set(0);
    this.beat.time = this.beat.frames = 0;
    this.wheel.lock = performance.now() + 900;
    this.wheel.hold = true;
    this.wheel.sum = 0;
    this.set({ stop: this.goal, moving: false, near: undefined, hint: undefined, dusk: undefined, sky: undefined });
    const asked = this.asked;
    this.asked = undefined;
    if (asked) this.read(true, ...asked);
  }

  onWheel(e: WheelEvent) {
    if (this.busy || this.state.read || Math.abs(e.deltaY) < Math.abs(e.deltaX)) return;
    // A notch of a mouse wheel is a different number of pixels in every browser, but always 120 of these. A trackpad has three to a pixel.
    const notch = Math.abs((e as WheelEvent & { wheelDeltaY?: number }).wheelDeltaY ?? 0), r = this.ride;
    const now = performance.now(), size = Math.abs(e.deltaY) * (e.deltaMode ? 24 : 1), dir = Math.sign(e.deltaY), w = this.wheel, way = dir * (notch && notch % 120 === 0 && Math.abs(notch - size * 3) > 1 ? notch / 1.2 : size);
    // A trackpad keeps sending the tail of an old flick. Only a pause or a fresh push counts as new.
    const fresh = now - w.at > 160 || size > w.size * 1.7 + 6, coasting = size < 4 || size < w.size * .97;
    w.at = now;
    w.size += (size - w.size) * .4;
    if (r) {
      const land = this.world.reel?.(r.k)?.land ?? r.time;
      if (r.auto) { r.auto = 0; r.aim = r.time + r.speed * .3; }
      // The film can be some way behind the wheel. Whoever turns round wants it to turn round now.
      if (dir * (r.aim - r.time) < 0) r.aim = r.time;
      r.aim = clamp(r.aim + way * land / (1350 + 60 * land), 0, land);
      r.idle = 0;
      r.way = dir;
      this.wake();
      return;
    }
    if (this.goal !== this.page) { if (fresh) this.push(dir); return; }
    // A long scroll stops at a place for a moment. A new one leaves it again, and so does going on with it, but not the tail of an old flick, which only gets weaker.
    if (fresh) { w.hold = false; w.sum = 0; }
    if (now < w.lock || (w.hold && coasting)) return;
    w.sum += size * dir;
    if (w.hold && Math.abs(w.sum) < 200) return;
    w.hold = false;
    if (Math.abs(w.sum) < 24) return;
    w.sum = 0;
    if (this.board(this.goal + dir, 0)) { this.onWheel(e); return; }
    w.lock = now + 420;
    if (dir > 0) this.next(); else this.previous();
  }

  /** Whether flights follow the scrolling here. */
  get follows() { return !!this.world.reel; }
  /** A finger on the screen moves a flight as a wheel does, and lets go of it at some speed. */
  drag(way: number, off = false) { if (this.ride || !off) this.onWheel({ deltaX: 0, deltaY: way, deltaMode: 0 } as WheelEvent); }

  /** Hears where the journey is, after every step. */
  onPage?: (page: number) => void;

  onPointer(x: number, y: number) { this.pointer = { x: x / innerWidth * 2 - 1, y: 1 - y / innerHeight * 2 }; }
  onLeave() { this.pointer = undefined; }
  /** Turns a strip of paper in the grove towards the visitor. */
  focus(strip: number) { this.strip = strip; this.wake(); }
  gust() { this.world.gust(); }

  private tick(now: number) {
    this.frame = 0;
    if (document.hidden) return;
    const dt = Math.min(.05, this.last ? (now - this.last) / 1000 : 1 / 60);
    this.last = now;
    if (this.wish) this.wait(this.wish);
    if (this.ride) this.steer(dt);
    else if (this.goal !== this.page) {
      const k = Math.floor(Math.min(this.page, this.goal) + 1e-6), dir = Math.sign(this.goal - this.page), before = this.page;
      this.flown += dt;
      this.beat.time += dt; this.beat.frames++;
      this.pace.step(dir, launch, dt);
      this.page = clamp(this.page + this.pace.x * dt / this.world.seconds(k), k, k + 1);
      if (this.pace.x * dir > 0 && (this.goal - before) * (this.goal - this.page) <= 0) {
        this.page = this.goal;
        // Only judged over a whole flight, and only changed once it has landed.
        if (this.beat.frames > 90 && this.beat.time / this.beat.frames > .0215) this.world.ease();
        this.arrive();
      }
    }
    for (let i = 0; i < this.count; i++) {
      const away = Math.abs(this.page - i), act = this.world.act(i);
      if (this.still) this.stage[i] = away < .5 ? 1 : 0;
      else if (away > .75) this.stage[i] = 0;
      else if (this.state.revealing && this.stage[i] === 0) continue;
      // Nothing starts until the guide gets there.
      else if (act !== undefined && (act === 0 || this.world.guided(i))) this.stage[i] = act;
      else if (away < .3) this.stage[i] = Math.min(1, this.stage[i] + dt / this.world.perform(i));
    }
    if (this.told !== this.page) this.onPage?.(this.told = this.page);
    const rest = Math.round(this.page), { ink, read, moving } = this.state;
    this.world.render({ dt, page: this.page, goal: this.goal, stage: this.stage, pointer: this.pointer, still: this.still, veil: .68, ink, read: read && !this.open, focus: this.strip, riding: !!this.ride });
    if (moving && !this.ride) this.set({ dusk: this.world.dusk?.(this.page), sky: this.world.sky?.(), ...this.goal !== this.page && this.world.near?.() && { near: true, stop: this.goal } });
    if (this.state.revealing && this.world.uncovered) this.set({ revealing: false });
    this.onCues(this.world.labels(rest).map(({ lane }, label) => {
      const at = this.world.project(rest, label);
      return { label, lane, x: at?.x ?? -1, y: at?.y ?? -1, show: at && !read && !moving && !this.state.revealing ? this.world.cue(rest, label, this.stage[rest]) : 0 };
    }));
    if (this.goal !== this.page || this.world.turning || (!this.still && !this.busy)) this.frame = requestAnimationFrame(t => this.tick(t));
  }

  dispose() { cancelAnimationFrame(this.frame); this.world.dispose(); }
}

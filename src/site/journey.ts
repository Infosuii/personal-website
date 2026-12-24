import { launch, Spring } from "../island/guide";
import type { World as Island } from "../island/world";
import type { Driver } from "./slides";

export type State = { stop: number; moving: boolean; ink: boolean; read: boolean; ready: boolean; revealing?: boolean; dusk?: boolean; sky?: boolean;
  /** The camera is coming to rest at `stop`, so its words can already come in. */
  near?: boolean };
export type Cue = { label: number; x: number; y: number; show: number; lane?: number };

/** What a journey needs from the world, whether it is drawn live or played from film. */
type World = Pick<Island, "cut" | "resize" | "tone" | "gust" | "seconds" | "ease" | "act" | "guided" | "perform" | "render" | "uncovered" | "turning" | "project" | "cue" | "dispose"> & {
  effects: Pick<Island["effects"], "hold" | "paper">;
  labels(i: number): { lane?: number }[];
  /** Says no when there is no way to fly from here to there. */
  flies?(from: number, to: number): boolean;
  /** Whether it is dark enough on the way there that words over the picture have to be light. */
  dusk?(page: number): boolean;
  /** The same for the menu, which has the sky behind it. */
  sky?(): boolean | undefined;
  /** Whether the flight is so close to its end that the words there can come in. */
  near?(): boolean;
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
  private readonly wheel = { at: 0, size: 0, sum: 0, lock: 0 };
  private pointer?: { x: number; y: number };
  private state: State;
  private strip = -1;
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

  /** The first picture soaks through the paper from the seal. */
  begin(x: number, y: number, read: boolean) {
    this.world.cut(this.page);
    this.world.effects.paper(x, y);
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
    if (still && this.page !== this.goal) this.go(this.goal, true);
    this.wake();
  }
  setBusy(busy: boolean) { this.busy = busy; this.wake(); }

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
    if (open === this.state.read || this.goal !== this.page) return;
    if (this.open) { this.set({ read: open }); this.wake(); return; }
    this.world.effects.hold(x, y);
    this.set({ read: open, revealing: !this.still });
    this.wake();
  }

  /** One stop along flies there. Anything further turns the page through ink. */
  go(to: number, cut = false) {
    to = clamp(Math.round(to), 0, this.count - 1);
    if (to === this.goal && (!cut || this.goal === this.page)) return;
    if (to !== this.goal) this.asked = undefined;
    const read = this.state.read;
    if (cut || read || this.still || Math.abs(to - this.page) > 1.001 || this.world.flies?.(this.page, to) === false) {
      this.world.effects.hold(to > this.page ? 1 : 0, .5, 1);
      this.page = this.goal = to;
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
  next() { this.push(1); }
  previous() { this.push(-1); }

  /** At rest, set off. Under way, the same direction again skips to the end and the other one turns round. */
  private push(dir: number) {
    const going = Math.sign(this.goal - this.page);
    if (!going) this.go(this.goal + dir);
    else if (dir !== going) this.go(this.goal - going);
    // There is nothing left to skip once the camera is coming to rest.
    else if (this.flown > 1.2 && !this.state.near) this.go(this.goal, true);
  }

  private arrive() {
    this.pace.set(0);
    this.beat.time = this.beat.frames = 0;
    this.wheel.lock = performance.now() + 420;
    this.set({ stop: this.goal, moving: false, near: undefined, dusk: undefined, sky: undefined });
    const asked = this.asked;
    this.asked = undefined;
    if (asked) this.read(true, ...asked);
  }

  onWheel(e: WheelEvent) {
    if (this.busy || this.state.read || Math.abs(e.deltaY) < Math.abs(e.deltaX)) return;
    const now = performance.now(), size = Math.abs(e.deltaY) * (e.deltaMode ? 24 : 1), dir = Math.sign(e.deltaY), w = this.wheel;
    // A trackpad keeps sending the tail of an old flick. Only a pause or a fresh push counts as new.
    const fresh = now - w.at > 160 || size > w.size * 1.7 + 6;
    w.at = now;
    w.size += (size - w.size) * .4;
    if (this.goal !== this.page) { if (fresh) this.push(dir); return; }
    if (now < w.lock) return;
    if (fresh) w.sum = 0;
    w.sum += size * dir;
    if (Math.abs(w.sum) < 24) return;
    w.sum = 0;
    w.lock = now + 420;
    if (dir > 0) this.next(); else this.previous();
  }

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
    if (this.goal !== this.page) {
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
    const rest = Math.round(this.page), { ink, read, moving } = this.state;
    this.world.render({ dt, page: this.page, goal: this.goal, stage: this.stage, pointer: this.pointer, still: this.still, veil: .68, ink, read: read && !this.open, focus: this.strip });
    if (moving) this.set({ dusk: this.world.dusk?.(this.page), sky: this.world.sky?.(), ...this.goal !== this.page && this.world.near?.() && { near: true, stop: this.goal } });
    if (this.state.revealing && this.world.uncovered) this.set({ revealing: false });
    this.onCues(this.world.labels(rest).map(({ lane }, label) => {
      const at = this.world.project(rest, label);
      return { label, lane, x: at?.x ?? -1, y: at?.y ?? -1, show: at && !read && !moving && !this.state.revealing ? this.world.cue(rest, label, this.stage[rest]) : 0 };
    }));
    if (this.goal !== this.page || this.world.turning || (!this.still && !this.busy)) this.frame = requestAnimationFrame(t => this.tick(t));
  }

  dispose() { cancelAnimationFrame(this.frame); this.world.dispose(); }
}

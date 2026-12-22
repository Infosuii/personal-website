import * as T from "three";
import { clamp, mix } from "./globals";
import type { Land } from "./land";
import type { Seat } from "./layout";
import type { Framing } from "./lens";

/** Seat 0 is where the flight leaves, seat 1 where it lands. Heights are above the ground. */
export type Waypoint = [seat: 0 | 1, x: number, height: number, z: number];
/** A waypoint with a time: a share of the flight, or seconds after landing. */
export type Timed = [at: number, seat: 0 | 1, x: number, height: number, z: number];

/** One direction of a flight. */
export type Leg = {
  /** Where the camera flies, with its own height above the ground. Left out, it rises, crosses and comes round by itself. */
  via?: Waypoint[];
  /** Things worth a look on the way past: turn towards them by a share of the angle. */
  gaze?: { at: Waypoint; from: number; to: number; pull: number }[];
  /** The guide's way in, and what it does after landing. */
  enter: Timed[]; coda: Timed[];
  /** On the way upstream the carp catches the wind and joins the banners. */
  rise?: number;
  /** In between it flies the camera's own line, metres right of it, above it and ahead. It takes the lead at `out` and settles to `at`. */
  lead: { from: number; to: number; at: [right: number, up: number, ahead: number]; out: [right: number, up: number, ahead: number] };
};

export type Route = {
  guide: "eagle" | "ember" | "letter" | "koi" | "swallow" | "slip" | "crane";
  seconds: number;
  /** When the light and the air change over, as a share of the flight. */
  dusk: [from: number, to: number];
  /** Another hour on the way: it comes in over the first two shares and gives way over the last two. `turn` is where its sun looks from, in degrees off the next place. */
  through?: { hour: string; turn: number; span: [number, number, number, number] };
  /** Lowest the camera may skim over whatever is growing. */
  floor?: number;
  /** How far the view turns with the line: 1 looks straight down it, less keeps an eye on where it's going. */
  pan?: number;
  /** Lowest the guide may fly. */
  clearance?: number;
  /** Keeps the guide at one height, for things that swim. */
  level?: number;
  there: Leg; back: Leg;
};

const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
export const smoother = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a)); return t * t * t * (t * (t * 6 - 15) + 10); };

/** How briskly a flight gets going, shared with the bench that measures it. */
export const launch = 2.6;
/** Seconds the camera takes to bank across when somebody turns round midway. */
const swap = 5;

/** Lets go of an old position and speed over `span` seconds, without a jolt at either end. */
const fade = (time: number, span: number) => {
  const u = clamp(time / span), v = u * u * u;
  return [1 - v * (10 - 15 * u + 6 * u * u), span * (u - v * (6 - 8 * u + 3 * u * u))] as const;
};

/** Critically damped, solved exactly, so it behaves the same at 40 and 240 frames a second. */
export class Spring {
  v = 0;
  constructor(public x = 0) {}
  step(target: number, omega: number, dt: number) {
    const a = this.x - target, b = this.v + a * omega, e = Math.exp(-omega * dt);
    this.x = target + (a + b * dt) * e;
    this.v = (this.v - b * omega * dt) * e;
    return this.x;
  }
  turn(target: number, omega: number, dt: number) { return this.step(this.x + wrap(target - this.x), omega, dt); }
  set(x: number) { this.x = x; this.v = 0; }
}

/** Rows of numbers sampled evenly in time, read back through a cubic. */
class Track {
  constructor(readonly rows: Float64Array, readonly width: number, readonly n: number) {}
  at(u: number, c: number) {
    const x = clamp(u) * (this.n - 1), i = Math.min(this.n - 2, Math.floor(x)), f = x - i, w = this.width, r = this.rows;
    const b = r[i * w + c], d = r[(i + 1) * w + c], a = i ? r[(i - 1) * w + c] : b, e = i + 2 < this.n ? r[(i + 2) * w + c] : d;
    return b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - e + f * (3 * (b - d) + e - a)));
  }
  /** Averages over `reach` neighbours either side. Past an end the row continues as its own reflection, which holds the end still and still rounds the corner next to it. */
  iron(reach: number, passes: number, columns: number[]) {
    const { n, width: w, rows: r } = this, sums = new Float64Array(n + 1), k = Math.min(reach, n - 1);
    for (let p = 0; p < passes; p++) for (const c of columns) {
      for (let i = 0; i < n; i++) sums[i + 1] = sums[i] + r[i * w + c];
      const first = r[c], last = r[(n - 1) * w + c];
      for (let i = 1; i < n - 1; i++) {
        const under = Math.max(0, k - i), over = Math.max(0, i + k - n + 1);
        const sum = sums[Math.min(n, i + k + 1)] - sums[Math.max(0, i - k)] + 2 * first * under - (sums[under + 1] - sums[1]) + 2 * last * over - (sums[n - 1] - sums[n - 1 - over]);
        r[i * w + c] = sum / (2 * k + 1);
      }
    }
    return this;
  }
  /** Lifts a column clear of the ground, rising early and sinking late, so nothing ever hops. */
  clear(column: number, need: (i: number) => number, reach: number, hold = true) {
    const { n, width: w, rows: r } = this, lack = new Float64Array(n);
    for (let i = 0; i < n; i++) lack[i] = Math.max(0, need(i) - r[i * w + column]);
    const wide = new Track(new Float64Array(n), 1, n);
    for (let i = 0; i < n; i++) for (let k = Math.max(0, i - reach); k <= Math.min(n - 1, i + reach); k++) wide.rows[i] = Math.max(wide.rows[i], lack[k]);
    wide.iron(Math.round(reach * .8), 3, [0]);
    const edge = (i: number) => hold ? smoother(0, .09, i / (n - 1)) * (1 - smoother(.91, 1, i / (n - 1))) : 1;
    for (let i = 0; i < n; i++) r[i * w + column] += wide.rows[i] * edge(i);
  }
}

/** Speed that builds and dies away. Summed, it says how far along to be at each moment. */
function pacing(n: number, rise: number, fall: number) {
  const s = new Float64Array(n);
  for (let i = 1; i < n; i++) { const t = (i - .5) / (n - 1); s[i] = s[i - 1] + smoother(-.02, rise, t) * (1 - smoother(fall, 1.02, t)); }
  return s.map(x => x / s[n - 1]);
}

/** One flight between two resting shots, worked out in advance: it skims, climbs, banks and dives, and every curve is ironed smooth. */
export class Crane {
  private readonly track: Track;
  private readonly line: Track;
  /** Where on the line the camera is at each moment, counted in rows. */
  private readonly far: Float64Array;
  private readonly gap: number;
  private readonly out: number;
  constructor(a: Framing, b: Framing, via: T.Vector3[], gaze: { at: T.Vector3; from: number; to: number; pull: number }[], seconds: number, { floor = 1.8, pan = .82 }: Pick<Route, "floor" | "pan">, land: Land) {
    const n = 601, w = 10, dt = seconds / (n - 1), low = (x: number, z: number) => Math.max(0, land.at(x, z));
    const dir = (f: Framing) => { const x = f[3] - f[0], y = f[4] - f[1], z = f[5] - f[2], l = Math.hypot(x, y, z); return { yaw: Math.atan2(x, z), pitch: Math.asin(y / l), l }; };
    const A = dir(a), B = dir(b), p = new T.Vector3(a[0], a[1], a[2]), q = new T.Vector3(b[0], b[1], b[2]);
    this.out = B.yaw;
    if (!via.length) {
      // Out into the view, up between the two, and round behind the next place.
      const ahead = (o: T.Vector3, yaw: number, d: number, h: number) => { const x = o.x + Math.sin(yaw) * d, z = o.z + Math.cos(yaw) * d; return new T.Vector3(x, low(x, z) + h, z); };
      const mid = p.clone().lerp(q, .5);
      via = [ahead(p, A.yaw, 22, 3), mid.setY(low(mid.x, mid.z) + 14), ahead(q, B.yaw, -20, 4)];
    }
    // The line over the ground first, with its corners ironed out, then the heights along it.
    const all = [p, ...via, q], flat = new T.CatmullRomCurve3(all.map(v => new T.Vector3(v.x, 0, v.z)), false, "centripetal"), parts = 1200;
    flat.arcLengthDivisions = parts;
    const L = flat.getLength(), lengths = flat.getLengths(parts), m = Math.ceil(L / .25) + 1, gap = this.gap = L / (m - 1);
    const mark = all.map((_, i) => lengths[Math.round(i / (all.length - 1) * parts)]);
    const rows = new Float64Array(m * 3), line = this.line = new Track(rows, 3, m);
    for (let j = 0, k = 0; j < m; j++) {
      const at = flat.getPointAt(j / (m - 1)), s = j * gap;
      while (k < all.length - 2 && s > mark[k + 1]) k++;
      const f = clamp((s - mark[k]) / (mark[k + 1] - mark[k] || 1));
      rows.set([at.x, mix(all[k].y, all[k + 1].y, f * f * (3 - 2 * f)), at.z], j * 3);
    }
    line.iron(Math.round(6 / gap), 3, [0, 2]).iron(Math.round(5 / gap), 3, [1]);
    line.clear(1, j => low(rows[j * 3], rows[j * 3 + 2]) + floor, Math.round(15 / gap));
    // Quicker down than up, and easing off through the bends, as anything with wings would.
    const mean = rows.reduce((t, y, i) => i % 3 === 1 ? t + y : t, 0) / m, cruise = L / (seconds * .6), quick = new Track(new Float64Array(m), 1, m), reach = Math.round(3 / gap);
    for (let j = 0; j < m; j++) {
      const c = Math.min(m - 1 - reach, Math.max(reach, j)), h = (i: number) => Math.atan2(rows[(i + 1) * 3] - rows[(i - 1) * 3], rows[(i + 1) * 3 + 2] - rows[(i - 1) * 3 + 2]);
      const bend = Math.abs(wrap(h(Math.min(m - 2, c + reach)) - h(Math.max(1, c - reach)))) / (2 * reach * gap);
      const free = cruise * Math.sqrt(clamp(1 + (mean - rows[j * 3 + 1]) * .045, .66, 1.6));
      quick.rows[j] = free / Math.sqrt(1 + (free * bend / .72) ** 2);
    }
    quick.iron(Math.round(5 / gap), 3, [0]);
    const clock = new Float64Array(m);
    for (let j = 1; j < m; j++) clock[j] = clock[j - 1] + Math.hypot(rows[j * 3] - rows[j * 3 - 3], rows[j * 3 + 1] - rows[j * 3 - 2], rows[j * 3 + 2] - rows[j * 3 - 1]) / quick.rows[j];
    const pace = pacing(n, .22, .6), far = this.far = new Float64Array(n), speed = new Float64Array(n), way = new Float64Array(n);
    for (let i = 0, j = 0; i < n; i++) {
      const t = pace[i] * clock[m - 1];
      while (j < m - 2 && clock[j + 1] < t) j++;
      far[i] = j + clamp((t - clock[j]) / (clock[j + 1] - clock[j] || 1));
    }
    new Track(far, 1, n).iron(6, 2, [0]);
    const r = new Float64Array(n * w), track = this.track = new Track(r, w, n);
    for (let i = 1; i < n - 1; i++) speed[i] = (far[i + 1] - far[i - 1]) * gap / (2 * dt);
    const reachAt = (i: number) => clamp(6 + speed[i] * .6, 7, 18) / gap;
    for (let i = 0; i < n; i++) {
      const at = this.along(far[i]), to = this.along(far[i] + reachAt(i)), yaw = Math.atan2(to.x - at.x, to.z - at.z);
      way[i] = i ? way[i - 1] + wrap(yaw - way[i - 1]) : A.yaw + wrap(yaw - A.yaw);
    }
    // Arrive facing the resting view by the shorter way round from wherever the line has turned to.
    const last = way[n - 1] + wrap(B.yaw - way[n - 1]);
    for (let i = 0; i < n; i++) {
      const t = i / (n - 1), at = this.along(far[i]), ahead = this.along(far[i] + reachAt(i)), leave = smoother(0, .3, t), arrive = smoother(.54, 1, t);
      let face = mix(mix(A.yaw, last, smoother(.1, .9, t)), way[i], pan), dip = clamp(Math.atan2(ahead.y - at.y, reachAt(i) * gap) * .85 - .1, -.5, .08);
      for (const g of gaze) {
        const pull = g.pull * smoother(g.from, mix(g.from, g.to, .45), t) * (1 - smoother(mix(g.from, g.to, .55), g.to, t));
        if (pull <= 0) continue;
        const x = g.at.x - at.x, z = g.at.z - at.z;
        face += wrap(Math.atan2(x, z) - face) * pull;
        dip = mix(dip, clamp(Math.atan2(g.at.y - at.y, Math.hypot(x, z)), -.6, .2), pull);
      }
      face = mix(mix(A.yaw, face, leave), last, arrive);
      const lens = 43 + 17 * smoother(3, 20, speed[i]);
      r.set([at.x, at.y, at.z, face, mix(mix(A.pitch, dip, leave), B.pitch, arrive), mix(A.l, B.l, t), mix(mix(a[6], lens, leave), b[6], arrive), 0, a[8] * (1 - leave) + b[8] * arrive, a[9] * (1 - leave) + b[9] * arrive], i * w);
    }
    track.iron(26, 3, [3, 4, 6]);
    // Lean into the turn, like a bird would, but never enough to lose the horizon.
    for (let i = 1; i < n - 1; i++) r[i * w + 7] = clamp(Math.atan((r[(i + 1) * w + 3] - r[(i - 1) * w + 3]) / (2 * dt) * speed[i] / 9.8) * .26, -.19, .19);
    track.iron(28, 3, [7]);
  }
  private along(j: number) {
    // Past its end the line carries on into the resting view.
    const l = this.line, u = j / (l.n - 1), over = Math.max(0, j - l.n + 1) * this.gap;
    return new T.Vector3(l.at(u, 0) + Math.sin(this.out) * over, l.at(u, 1), l.at(u, 2) + Math.cos(this.out) * over);
  }
  /** Eye, heading, pitch, focus distance, lens, roll and shift, for a share of the way. */
  pose(t: number, out: Float64Array) {
    for (let c = 0; c < 10; c++) out[c] = this.track.at(t, c);
    return out;
  }
  /** A spot further down the line: metres right of it, above it and ahead. It stays well inside the picture, even through a bend. */
  ahead(t: number, [u, v, d]: [number, number, number]) {
    const x = clamp(t) * (this.far.length - 1), i = Math.min(this.far.length - 2, Math.floor(x)), j = mix(this.far[i], this.far[i + 1], x - i) + d / this.gap;
    const p = this.along(j), next = this.along(j + 8), yaw = Math.atan2(next.x - p.x, next.z - p.z), k = this.track, e = [k.at(t, 0), k.at(t, 1), k.at(t, 2)];
    const dx = p.x - Math.cos(yaw) * u - e[0], dz = p.z + Math.sin(yaw) * u - e[2], r = Math.max(d * .62, Math.hypot(dx, dz)), soft = (a: number, most: number) => most * Math.tanh(a / most);
    const side = k.at(t, 3) + soft(wrap(Math.atan2(dx, dz) - k.at(t, 3)), .4), rise = k.at(t, 4) + soft(Math.atan2(p.y + v - e[1], r) - k.at(t, 4), .2);
    return new T.Vector3(e[0] + Math.sin(side) * r, e[1] + Math.tan(rise) * r, e[2] + Math.cos(side) * r);
  }
}

/** The guide's own path: its way in, its place ahead of the camera, and what it does after landing. */
class Lane {
  readonly total: number;
  private readonly path: Track;
  constructor(leg: Leg, crane: Crane, { seconds, level, clearance = 1.5 }: Route, point: (...p: Waypoint) => T.Vector3, low: (x: number, z: number) => number) {
    const flat = (p: T.Vector3, t = 0) => {
      if (level !== undefined) {
        const rise = leg.rise === undefined ? 0 : smoother(leg.rise, leg.rise + .15, t);
        p.y = mix(level, Math.max(p.y, low(p.x, p.z) + clearance), rise);
      }
      return p;
    };
    const { from: a, to: b, at, out } = leg.lead;
    const keys: [number, T.Vector3][] = leg.enter.map(([t, ...p]) => [t * seconds, flat(point(...p))]), m = Math.max(2, Math.round((b - a) * seconds / .8));
    for (let i = 0; i <= m; i++) {
      const t = a + (b - a) * i / m, k = smoother(a, a + .27, t);
      const p = crane.ahead(t, [mix(out[0], at[0], k), mix(out[1], at[1], k), mix(out[2], at[2], k)]);
      keys.push([t * seconds, flat(p, t)]);
    }
    keys.push(...leg.coda.map(([t, ...p]): [number, T.Vector3] => [seconds + t, flat(point(...p), 1 + t / seconds)]));
    this.total = keys.at(-1)![0];
    const n = Math.round(this.total * 40) + 1, rows = new Float64Array(n * 3), last = keys.length - 1;
    const slope = keys.map(([t, p], i) => {
      if (!i || i === last) { const [a, b] = i ? [keys[i - 1], keys[i]] : [keys[0], keys[1]]; return b[1].clone().sub(a[1]).divideScalar(b[0] - a[0]); }
      const [ta, a] = keys[i - 1], [tb, b] = keys[i + 1], u = (t - ta) / (tb - ta);
      return p.clone().sub(a).divideScalar(t - ta).multiplyScalar(1 - u).add(b.clone().sub(p).divideScalar(tb - t).multiplyScalar(u));
    });
    for (let j = 0, i = 0; j < n; j++) {
      const t = j / (n - 1) * this.total;
      while (i < last - 1 && t > keys[i + 1][0]) i++;
      const h = keys[i + 1][0] - keys[i][0], u = clamp((t - keys[i][0]) / h), v = 1 - u;
      const p = keys[i][1].clone().multiplyScalar((1 + 2 * u) * v * v).addScaledVector(slope[i], u * v * v * h).addScaledVector(keys[i + 1][1], u * u * (3 - 2 * u)).addScaledVector(slope[i + 1], -u * u * v * h);
      rows.set([p.x, p.y, p.z], j * 3);
    }
    this.path = new Track(rows, 3, n).iron(13, 3, [0, 1, 2]);
    if (level === undefined) this.path.clear(1, i => low(rows[i * 3], rows[i * 3 + 2]) + clearance, 26, false);
  }
  at(time: number, out: T.Vector3) { const u = time / this.total; return out.set(this.path.at(u, 0), this.path.at(u, 1), this.path.at(u, 2)); }
}

export type Circle = { center: T.Vector3; radius: number };

/** Moves the guide and the camera between two stops, each way along its own line. Turn round midway and both bank across to the other one. */
export class Guide {
  readonly at = new T.Vector3();
  readonly velocity = new T.Vector3();
  readonly yaw = new Spring();
  readonly pitch = new Spring();
  readonly bank = new Spring();
  /** 0 waiting, 1 leading. */
  lead = 0;
  /** Seconds since the camera arrived, while the guide is still at work. -1 before, -2 when done. */
  coda = -1;
  speed = 0;
  private readonly legs: { crane: Crane; lane: Lane }[];
  private leg = 0;
  private fresh = true;
  /** The camera now, and what is left of the pose it was in when it changed lines. */
  private readonly pose = new Float64Array(10);
  private readonly prior = new Float64Array(10);
  private readonly bend = new Float64Array(10);
  private readonly shift = new Float64Array(10);
  private readonly drift = new Float64Array(10);
  private shifting = 9;
  private was = 0;
  private beat = 1 / 60;
  private readonly slip = new T.Vector3();
  private readonly glide = new T.Vector3();
  private slipping = 9;
  private readonly goal = new T.Vector3();
  private readonly spot = new T.Vector3();
  private readonly swift = new T.Vector3();

  constructor(readonly route: Route, seats: [Seat, Seat], private readonly land: Land, private readonly rest: [Circle?, Circle?], from: Framing, to: Framing) {
    const low = (x: number, z: number) => Math.max(0, land.at(x, z));
    const point = (seat: 0 | 1, x: number, h: number, z: number) => { const [a, b] = seats[seat].world(x, z); return new T.Vector3(a, low(a, b) + h, b); };
    this.legs = [route.there, route.back].map((leg, i) => {
      const crane = new Crane(i ? to : from, i ? from : to, (leg.via ?? []).map(p => point(...p)), (leg.gaze ?? []).map(g => ({ ...g, at: point(...g.at) })), route.seconds, route, land);
      return { crane, lane: new Lane(leg, crane, route, point, low) };
    });
  }

  /** Where the guide goes on the way there, for a stream to follow. */
  trace(step: number, way = 0) {
    const { lane } = this.legs[way], p = new T.Vector3();
    return Array.from({ length: Math.ceil(lane.total / step) + 1 }, (_, i): [number, number] => { lane.at(Math.min(lane.total, i * step), p); return [p.x, p.z]; });
  }
  get outward() { return !this.leg; }
  /** Still easing out of a change of mind, even if the flight itself is over. */
  get settling() { return this.shifting < swap; }
  /** How far through its closing act the guide is. */
  get closing() { return this.coda < 0 ? 1 : clamp(this.coda / (this.legs[this.leg].lane.total - this.route.seconds)); }

  private wait(end: number, time: number, out: T.Vector3) {
    const home = this.rest[end];
    // Without a circle to keep, the guide waits where its path begins or ends.
    if (!home) { const { lane } = this.legs[this.leg]; return lane.at(end === this.leg ? 0 : lane.total, out); }
    const { center, radius } = home, a = time * 6 / radius;
    return out.set(center.x + Math.cos(a) * radius, center.y + Math.sin(time * .29) * 1.3, center.z + Math.sin(a) * radius);
  }

  reset(end: number, time: number) {
    this.lead = 0;
    this.leg = this.was = end;
    this.velocity.set(0, 0, 0);
    this.speed = 0;
    this.coda = -1;
    this.slipping = this.shifting = 9;
    this.wait(end, time, this.at);
    this.fresh = true;
  }

  private place(t: number, time: number, out: T.Vector3) {
    const { lane } = this.legs[this.leg], { seconds } = this.route, w = smoother(0, 1, this.lead);
    lane.at(this.coda >= 0 ? seconds + this.coda : this.coda === -2 ? lane.total : seconds * (this.leg ? 1 - t : t), out);
    return w < 1 ? out.lerp(this.wait(t > .5 ? 1 : 0, time, this.spot), 1 - w) : out;
  }

  /** `t` is the share of the way from seat 0 to seat 1, `direction` 1, -1 or 0 at rest. */
  update(dt: number, time: number, t: number, direction: number) {
    if (dt <= 0) return;
    const moving = direction !== 0, { seconds } = this.route;
    const leg = direction > 0 ? 0 : direction < 0 ? 1 : this.leg, switched = leg !== this.leg || moving && this.coda !== -1;
    if (leg !== this.leg) {
      const midway = this.settling || (this.was > 0 && this.was < 1 && t > 0 && t < 1);
      this.leg = leg;
      if (midway) {
        // Carry on from where the camera would have been, at the speed it was going.
        const { crane } = this.legs[leg], to = (x: number) => crane.pose(leg ? 1 - x : x, new Float64Array(10)), now = to(t), before = to(this.was);
        for (let i = 0; i < 10; i++) {
          const v = (this.pose[i] - this.prior[i]) / this.beat, off = this.pose[i] + v * dt - now[i];
          this.shift[i] = i === 3 ? wrap(off) : off;
          this.drift[i] = v - (now[i] - before[i]) / dt;
        }
        this.shifting = -dt;
      }
    }
    const { lane } = this.legs[this.leg], along = this.leg ? 1 - t : t;
    if (moving) this.coda = -1;
    // Arriving starts the closing act. It hands over to the circle when the path runs out.
    if (!moving && along === 1 && this.lead === 1 && this.coda === -1) this.coda = 0;
    if (this.coda >= 0) { this.coda += dt; if (this.coda > lane.total - seconds) this.coda = -2; }
    this.lead = clamp(this.lead + (moving || this.coda >= 0 ? dt / 1.7 : -dt / 4.5));
    this.place(t, time, this.goal);
    // Changing from one path to the other, it glides across.
    if (switched && !this.fresh) {
      this.glide.copy(this.velocity).sub(this.place(this.was, time - dt, this.swift).sub(this.goal).divideScalar(-dt));
      this.slip.copy(this.at).addScaledVector(this.velocity, dt).sub(this.goal);
      this.slipping = -dt;
    }
    this.slipping += dt;
    this.shifting += dt;
    this.was = t;
    this.beat = dt;
    if (this.slipping < 2.6) { const [k, v] = fade(this.slipping, 2.6); this.goal.addScaledVector(this.slip, k).addScaledVector(this.glide, v); }
    if (this.settling) {
      // In the middle of a reversal neither lane is in front of us. Lead the
      // actual bank, then rejoin the return lane as the camera straightens.
      const [x, y, z, yaw, pitch, , , roll] = this.view(t, this.bend);
      const reach = this.route.guide === "eagle" ? 10 : 8;
      const side = 4 * roll, f = this.shifting;
      const weight = smoother(0, .85, f) * (1 - smoother(swap - 1.5, swap, f)) * smoother(0, .6, this.lead);
      this.spot.set(x + Math.sin(yaw) * reach - Math.cos(yaw) * side, y + Math.tan(pitch) * reach, z + Math.cos(yaw) * reach + Math.sin(yaw) * side);
      this.spot.y = Math.max(this.spot.y, Math.max(0, this.land.at(this.spot.x, this.spot.z)) + (this.route.clearance ?? 1.5));
      this.goal.lerp(this.spot, weight);
    }
    if (this.fresh) { this.at.copy(this.goal); this.swift.set(0, 0, 0); } else this.swift.subVectors(this.goal, this.at).divideScalar(dt);
    this.at.copy(this.goal);
    this.velocity.lerp(this.swift, this.fresh ? 1 : 1 - Math.exp(-14 * dt));
    const v = this.velocity, flat = Math.hypot(v.x, v.z), speed = this.speed = v.length(), yaw = Math.atan2(v.x, v.z);
    if (this.fresh) { this.yaw.set(yaw); this.pitch.set(0); this.bank.set(0); this.fresh = false; }
    if (speed > .4) { this.yaw.turn(yaw, 5, dt); this.pitch.step(Math.atan2(v.y, flat + .5) * .8, 4, dt); }
    this.bank.step(clamp(-Math.atan(this.yaw.v * speed / 9.8) * .66, -.78, .78), 3, dt);
  }

  private view(t: number, pose: Framing) {
    const p = this.legs[this.leg].crane.pose(this.leg ? 1 - t : t, pose), [k, v] = fade(this.shifting, swap);
    if (this.settling) {
      for (let i = 0; i < 10; i++) p[i] += this.shift[i] * k + this.drift[i] * v;
      // Up and over, leaning into it.
      const swing = Math.sin(Math.PI * k);
      p[1] += 3.5 * swing;
      p[7] += clamp(-this.shift[3], -1, 1) * .14 * swing;
      // Caught in a dive, pull up gently before the ground does it for you.
      const floor = Math.max(0, this.land.at(p[0], p[2])) + 1.7, over = p[1] - floor, soft = 1.4 * Math.log1p(Math.exp(over / 1.4));
      p[1] += (soft - over) * smoother(0, .7, this.shifting) * (1 - smoother(swap - 1.5, swap, this.shifting));
    }
    return p;
  }

  /** The camera, for a share of the way from seat 0 to seat 1. */
  frame(t: number, out: Framing) {
    this.prior.set(this.pose);
    const p = this.view(t, this.pose), [x, y, z, yaw, pitch, l] = p;
    out.set(p);
    out[3] = x + Math.sin(yaw) * Math.cos(pitch) * l;
    out[4] = y + Math.sin(pitch) * l;
    out[5] = z + Math.cos(yaw) * Math.cos(pitch) * l;
    return out;
  }
}

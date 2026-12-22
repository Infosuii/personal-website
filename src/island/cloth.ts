import * as T from "three";
import { gustAt, hiss } from "./breeze";
import { shared } from "./globals";

const beat = 1 / 120, across = 7, down = 21;

/**
 * Nobori cut from real cloth: a net of weights, sewn to the pole down one edge and to the arm along the top.
 * The wind presses on whatever faces it, so the free corner bellies, snaps and falls back by itself.
 */
export function weave(at: T.Matrix4[], w: number, h: number) {
  const n = at.length, each = across * down, total = n * each;
  const now = new Float32Array(total * 3), was = new Float32Array(total * 3), push = new Float32Array(total * 3), free = new Float32Array(total);
  const data = new Float32Array(total * 4), shown = new T.DataTexture(data, across, down * n, T.RGBAFormat, T.FloatType);
  const frames = at.map(m => m.clone()), pinned: number[] = [], home: number[] = [];
  const pairs: number[] = [], rest: number[] = [], give: number[] = [];
  const point = new T.Vector3(), scale = at.map(m => m.getMaxScaleOnAxis());
  const hang = (i: number, x: number, y: number, out: T.Vector3) => out.set(x / (across - 1) * w, h * 1.08 - y / (down - 1) * h, 0).applyMatrix4(frames[i]);
  for (let i = 0; i < n; i++) for (let y = 0; y < down; y++) for (let x = 0; x < across; x++) {
    const k = i * each + y * across + x, tied = !x || !y;
    free[k] = tied ? 0 : 1;
    if (tied) { pinned.push(k); home.push(i, x, y); }
    const join = (a: number, b: number, loose: number) => {
      if (a >= across || a < 0 || b >= down) return;
      pairs.push(k, i * each + b * across + a);
      rest.push(Math.hypot((a - x) / (across - 1) * w, (b - y) / (down - 1) * h) * scale[i]);
      give.push(loose);
    };
    // Threads barely stretch, the bias gives a little, and a fold costs almost nothing.
    join(x + 1, y, .95); join(x, y + 1, .95);
    join(x + 1, y + 1, .35); join(x - 1, y + 1, .35);
    join(x + 2, y, .05); join(x, y + 2, .05);
  }
  // The middle columns are cut a touch long, which is what lets a sewn edge belly at all.
  const slack = 1.018;
  let owed = 0, alive = false;

  function lay() {
    for (let i = 0; i < n; i++) for (let y = 0; y < down; y++) for (let x = 0; x < across; x++) {
      const k = (i * each + y * across + x) * 3;
      hang(i, x, y, point);
      // A whisper of a crease, so the wind has something to catch.
      const lean = x / (across - 1) * .05 * Math.sin(y * .6 + i);
      now.set([was[k] = point.x + lean, was[k + 1] = point.y, was[k + 2] = point.z + lean], k);
    }
  }

  function step(time: number) {
    const { x: dx, y: dz } = shared.uWind.value, offset = shared.uWindOffset.value;
    for (let p = 0; p < pinned.length; p++) {
      const k = pinned[p] * 3;
      hang(home[p * 3], home[p * 3 + 1], home[p * 3 + 2], point);
      now[k] = was[k] = point.x; now[k + 1] = was[k + 1] = point.y; now[k + 2] = was[k + 2] = point.z;
    }
    push.fill(0);
    for (let i = 0; i < n; i++) {
      const o = i * each, e = frames[i].elements, strength = gustAt(e[12], e[14]), away = offset.x * dx + offset.y * dz;
      const speed = 1.6 + 6.4 * strength, seed = e[12] * .13 + e[14] * .29;
      for (let y = 0; y < down - 1; y++) for (let x = 0; x < across - 1; x++) {
        const a = (o + y * across + x) * 3, b = a + 3, c = a + across * 3, d = c + 3;
        const ux = now[d] - now[a], uy = now[d + 1] - now[a + 1], uz = now[d + 2] - now[a + 2], vx = now[c] - now[b], vy = now[c + 1] - now[b + 1], vz = now[c + 2] - now[b + 2];
        let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
        const l = Math.hypot(nx, ny, nz) || 1;
        nx /= l; ny /= l; nz /= l;
        const mx = (now[a] + now[d]) * .5, my = (now[a + 1] + now[d + 1]) * .5, mz = (now[a + 2] + now[d + 2]) * .5, along = mx * dx + mz * dz;
        // Eddies roll down the wind and up the cloth. They turn a steady push into a flutter.
        const eddy = hiss((along - away * .82) * .062 + seed, my * .045 - time * .05, 1) - .5, curl = hiss((along - away * .9) * .11 - seed, my * .07 + time * .07, 1) - .5;
        const wx = dx * speed * (1 + eddy * .9) - dz * speed * curl * 1.9, wz = dz * speed * (1 + eddy * .9) + dx * speed * curl * 1.9, wy = eddy * speed * .5;
        const rx = wx - (now[a] - was[a] + now[d] - was[d]) * .5 / beat, ry = wy - (now[a + 1] - was[a + 1] + now[d + 1] - was[d + 1]) * .5 / beat, rz = wz - (now[a + 2] - was[a + 2] + now[d + 2] - was[d + 2]) * .5 / beat;
        const f = (rx * nx + ry * ny + rz * nz) * 1.15, fx = nx * f + rx * .05, fy = ny * f + ry * .05, fz = nz * f + rz * .05;
        for (const k of [a, b, c, d]) { push[k] += fx; push[k + 1] += fy; push[k + 2] += fz; }
      }
    }
    const t2 = beat * beat;
    for (let k = 0; k < total; k++) {
      if (!free[k]) continue;
      const a = k * 3;
      for (let c = 0; c < 3; c++) {
        const x = now[a + c], v = Math.max(-.12, Math.min(.12, (x - was[a + c]) * .994));
        was[a + c] = x;
        now[a + c] = x + v + (push[a + c] - (c === 1 ? 9.8 : 0)) * t2;
      }
    }
    for (let r = 0; r < 5; r++) for (let j = 0; j < rest.length; j++) {
      const p = pairs[j * 2], q = pairs[j * 2 + 1], sum = free[p] + free[q];
      if (!sum) continue;
      const a = p * 3, b = q * 3, x = now[b] - now[a], y = now[b + 1] - now[a + 1], z = now[b + 2] - now[a + 2], l = Math.sqrt(x * x + y * y + z * z) || 1e-6;
      const loose = give[j], long = rest[j] * slack;
      // Thread pulls but never pushes hard, so cloth can gather into folds.
      const m = (l - long) / l * (l > long ? loose : loose * .3) / sum;
      const i = m * free[p], o = m * free[q];
      now[a] += x * i; now[a + 1] += y * i; now[a + 2] += z * i;
      now[b] -= x * o; now[b + 1] -= y * o; now[b + 2] -= z * o;
    }
  }

  function show(late: number) {
    for (let k = 0; k < total; k++) {
      const a = k * 3;
      data[k * 4] = was[a] + (now[a] - was[a]) * late; data[k * 4 + 1] = was[a + 1] + (now[a + 1] - was[a + 1]) * late; data[k * 4 + 2] = was[a + 2] + (now[a + 2] - was[a + 2]) * late;
    }
    shown.needsUpdate = true;
  }

  return {
    texture: shown, across, down,
    move(i: number, m: T.Matrix4) { frames[i].copy(m); },
    /** Runs the cloth up to now. A fresh one is left to settle first. */
    update(dt: number, time: number) {
      if (!alive) { lay(); for (let i = 0; i < 150; i++) step(time - (150 - i) * beat); alive = true; show(1); }
      if (!dt) return;
      owed = Math.min(owed + dt, beat * 7);
      while (owed >= beat) { step(time - owed); owed -= beat; }
      show(owed / beat);
    },
    dispose() { shown.dispose(); },
  };
}

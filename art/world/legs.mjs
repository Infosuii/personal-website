// node legs.mjs: for every flight between two places, when the page moves and where the camera is, every eighth of a second. Written next to the clips.
// A place's film: arrive 1 to 374, rest 374 to 823, leave 824 to 1199, sixty a second. World frame = 1 + (film frame - 1) * .4.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import * as T from "three";
// How two places are joined (long, a, b, turn: see ways_calm.py) comes from out/joins.json, written by glide.py.
const here = fileURLToPath(new URL(".", import.meta.url)), web = process.env.NEW ?? here + "out/web/", read = f => JSON.parse(readFileSync(here + f)), joins = JSON.parse(readFileSync(fileURLToPath(new URL("./out/joins.json", import.meta.url)))), STEP = .125, launch = 2.6;
const order = ["intro", "claudhino", "gambit", "jane", "cysense", "futures", "more", "about"], five = x => +x.toFixed(5);
/** Where a place's camera is at a film frame. */
const track = r => { const rows = read(`crew/${r}/out/${r}/track.json`); return F => { const w = Math.min(Math.max((F - 1) * .4, 0), rows.length - 1.001), i = Math.floor(w), t = w - i; return rows[i].map((v, k) => v + (rows[i + 1][k] - v) * t); }; };
const recorded = () => { const { cam, proj, fps } = read("crew/intro/out/leave.json"), m = new T.Matrix4(), p = new T.Vector3(), q = new T.Quaternion(), s = new T.Vector3(); return F => { const i = Math.min(Math.max(Math.round((F - 989) * fps / 60), 0), cam.length - 1); m.fromArray(cam[i]).decompose(p, q, s); return [...p.toArray(), ...q.toArray(), proj[0], proj[5], proj[8], proj[9]]; }; };
/** The page gathers speed like this and then keeps it. `seconds` is what makes it land on time. */
const glide = (seconds, dt = 1 / 240) => { let x = 0, v = 0, page = 0, t = 0; const out = []; while (page < 1) { if (out.length * STEP <= t + 1e-9) out.push(page); const a = x - 1, b = v + a * launch, e = Math.exp(-launch * dt); x = 1 + (a + b * dt) * e; v = (v - b * launch * dt) * e; page += x * dt / seconds; t += dt; } return { out, t }; };
for (let i = 0; i + 1 < order.length; i++) {
  const [a, b] = [order[i], order[i + 1]], calm = (r, f) => { const p = `crew/${r}/out/${r}/${f}.json`; return existsSync(here + p) ? read(p) : undefined; }, out = calm(a, "away"), into = calm(b, "into");
  const J = joins[`${a}-${b}`], away = a === "intro" ? 378 : out ? out.length : 376, first = a === "intro" ? 989 : 824, last = into ? into.length : 374;
  if (!existsSync(here + `crew/${b}/out/${b}/track.json`) || !existsSync(here + (a === "intro" ? "crew/intro/out/leave.json" : `crew/${a}/out/${a}/track.json`))) { console.log("no camera yet for", a, b); continue; }
  // the calm ways (glide.py) have a row for every frame of the film; the older ones follow the place's own clock
  const rows = r => F => r[Math.min(Math.max(Math.round(F), 0), r.length - 1)], from = a === "intro" ? recorded() : out ? F => rows(out)(F - first) : track(a), to = into ? F => rows(into)(F - 1) : track(b), cut = (away - J.a + J.b) / 60, turn = (away - J.a + J.turn) / 60, land = cut + (last - 1) / 60, long = cut + (last + 60) / 60;
  let lo = land - 2, hi = land; for (let n = 0; n < 24; n++) { const mid = (lo + hi) / 2; if (glide(mid).t > land) hi = mid; else lo = mid; }
  const { out: page } = glide(lo), view = [];
  for (let t = 0; t <= long; t += STEP) { const v = t < turn ? from(first + Math.min(t * 60, away - 1)) : to(1 + Math.max(0, t - cut) * 60), n = Math.hypot(v[3], v[4], v[5], v[6]); view.push([...v.slice(0, 3), ...v.slice(3, 7).map(x => x / n), v[7], v[8], v[9] ?? 0, v[10] ?? 0].map(five)); }
  writeFileSync(`${web}${a}-${b}.json`, JSON.stringify({ step: STEP, turn: five(turn), land: five(land), seconds: five(lo), page: [...page.map(five), 1], view }));
  console.log(a, "to", b, "lands at", land.toFixed(2), "page takes", lo.toFixed(2), view.length, "camera steps");
}

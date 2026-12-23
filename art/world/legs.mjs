// node legs.mjs: for every flight between two places, when the page moves and where the camera is, every eighth of a second. Written next to the clips.
// A place's film: arrive 1 to 374, rest 374 to 823, leave 824 to 1199, sixty a second. World frame = 1 + (film frame - 1) * .4.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import * as T from "three";
const here = fileURLToPath(new URL(".", import.meta.url)), web = process.env.NEW ?? here + "out/web/", read = f => JSON.parse(readFileSync(here + f)), FADE = .5, STEP = .125, launch = 2.6;
const order = ["intro", "claudhino", "gambit", "jane", "cysense", "futures", "more", "about"], five = x => +x.toFixed(5);
/** Where a place's camera is at a film frame. */
const track = r => { const rows = read(`crew/${r}/out/${r}/track.json`); return F => { const w = Math.min(Math.max((F - 1) * .4, 0), rows.length - 1.001), i = Math.floor(w), t = w - i; return rows[i].map((v, k) => v + (rows[i + 1][k] - v) * t); }; };
const recorded = () => { const { cam, proj, fps } = read("crew/intro/out/leave.json"), m = new T.Matrix4(), p = new T.Vector3(), q = new T.Quaternion(), s = new T.Vector3(); return F => { const i = Math.min(Math.max(Math.round((F - 989) * fps / 60), 0), cam.length - 1); m.fromArray(cam[i]).decompose(p, q, s); return [...p.toArray(), ...q.toArray(), proj[0], proj[5]]; }; };
/** The page gathers speed like this and then keeps it. `seconds` is what makes it land on time. */
const glide = (seconds, dt = 1 / 240) => { let x = 0, v = 0, page = 0, t = 0; const out = []; while (page < 1) { if (out.length * STEP <= t + 1e-9) out.push(page); const a = x - 1, b = v + a * launch, e = Math.exp(-launch * dt); x = 1 + (a + b * dt) * e; v = (v - b * launch * dt) * e; page += x * dt / seconds; t += dt; } return { out, t }; };
for (let i = 0; i + 1 < order.length; i++) {
  const [a, b] = [order[i], order[i + 1]], away = a === "intro" ? 378 : 376, first = a === "intro" ? 989 : 824;
  if (!existsSync(here + `crew/${b}/out/${b}/track.json`) || !existsSync(here + (a === "intro" ? "crew/intro/out/leave.json" : `crew/${a}/out/${a}/track.json`))) { console.log("no camera yet for", a, b); continue; }
  const from = a === "intro" ? recorded() : track(a), to = track(b), cut = away / 60 - FADE, land = cut + 373 / 60, long = cut + 434 / 60;
  let lo = land - 2, hi = land; for (let n = 0; n < 24; n++) { const mid = (lo + hi) / 2; if (glide(mid).t > land) hi = mid; else lo = mid; }
  const { out } = glide(lo), view = [];
  for (let t = 0; t <= long; t += STEP) { const v = t < cut + FADE / 2 ? from(first + t * 60) : to(1 + (t - cut) * 60), n = Math.hypot(v[3], v[4], v[5], v[6]); view.push([...v.slice(0, 3), ...v.slice(3, 7).map(x => x / n), v[7], v[8], 0, 0].map(five)); }
  writeFileSync(`${web}${a}-${b}.json`, JSON.stringify({ step: STEP, land: five(land), seconds: five(lo), page: [...out.map(five), 1], view }));
  console.log(a, "to", b, "lands at", land.toFixed(2), "page takes", lo.toFixed(2), view.length, "camera steps");
}

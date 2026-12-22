import * as T from "three";
import { approach } from "../globals";
import type { Place } from "../places";
import { plainKit, road, way } from "../road";
import { slips, type Strip } from "../slips";
import { hours } from "./hours";

const lane = way([[-1.4, 13], [1.6, 4], [4.6, -6], [6.4, -18], [6.2, -31]]);

/** The projects without a scene of their own hang here, one strip of paper each. */
export const college: Place = {
  models: ["hall", "lantern", "rock0", "rock1", "rock2", "rock3", "rock4"], species: ["bamboo", "maple"],
  view: "sea", hour: hours.greenShade, reach: 60, biomeAt: [4, -16],
  biome: { tip: ["#9dbb5c", "#7aa04c"], root: "#263a1c", soil: ["#3a3322", "#5c5236"], height: .3, density: .72, flora: { kind: 3, size: .42, density: .16 } },
  stamps: [
    { kind: "level", x: 2, z: 0, radius: 40, height: 6.2, soft: .7 }, { kind: "level", x: 6, z: -30, radius: 26, height: 6.6, soft: .6 },
    { kind: "add", x: -34, z: -34, radius: 30, height: 6, rough: 6 }, { kind: "add", x: 46, z: -36, radius: 30, height: 7, rough: 6 },
  ],
  bare: [...Array.from({ length: 24 }, (_, i): [number, number, number] => [...lane.at(i / 23), 1.7]), [6.2, -34, 5]],
  shot: { eye: [-3.6, 1.7, 9.6], look: [5.4, 3.7, -20], fov: 41, shift: [.15, -.02] },
  veil: .1,
  drift: { kind: "seed", amount: .5 },
  build(site) {
    const plain = site.makeMatter(), stone = site.makeMatter({ instanced: true }), r = site.rand;
    plain.uniforms.uEmber.value = 1.1;
    site.put("hall", 6.2, -36, { yaw: 3, matter: plain, scale: 1.08 });
    for (const [x, z] of [[1.4, -13], [10.6, -17], [2.6, -27]] as const) site.put("lantern", x, z, { yaw: x * 30, matter: plain });
    site.own(road(site, lane, 1.35));
    const near = (x: number, z: number) => { let d = 99; for (let i = 0; i <= 30; i++) { const [a, b] = lane.at(i / 30); d = Math.min(d, Math.hypot(a - x, b - z)); } return d; };
    const culms: { x: number; z: number; scale: number }[] = [];
    for (let i = 0; i < 900 && culms.length < 210; i++) {
      const x = 4 + (r() - .5) * 74, z = 2 - r() * 62, gap = z > -14 ? 6.4 : 3;
      // Leave a break in the canopy for the crane, including its bank back over the path.
      if (x < -4 && x > -30 && z > -19 && z > x * .8 - 4) continue;
      if (near(x, z) > gap && Math.hypot(x + 3.6, z - 9.6) > (x < 0 ? 17 : 12) && Math.hypot(x - 6.2, z + 36) > 7.5 && culms.every(c => Math.hypot(c.x - x, c.z - z) > .8)) culms.push({ x, z, scale: .95 + r() * .5 });
    }
    site.trees("bamboo", culms, { forms: 5, seed: 91, detail: 1.1, light: "#9fb866", dark: "#335a38" });
    site.trees("maple", [{ x: -15, z: -26, scale: .95 }], { seed: 31, detail: .8 });
    site.trees("maple", [
      { x: 47, z: 2, scale: .88 }, { x: 39, z: 1, scale: 1.25 }, { x: 29, z: 38, scale: .78 },
      { x: 18, z: 34, scale: 1.1 }, { x: -10, z: 15, scale: .74 }, { x: -14, z: 21, scale: 1.2 },
    ], { forms: 1, seed: 31, detail: .8, light: "#b6a645", dark: "#344423" });
    site.rocks([[48, 4, 2.1], [45, 5, 1.2], [37, 2, 1.6], [30, 37, 1.1], [33, 36, 2.3], [-8, 14, 1.5], [-6.5, 14.8, .8]], stone);
    site.rocks([[-2.4, -4, .6], [-4.2, -6.4, 1], [11.6, -9, .8], [13.4, -11, 1.3], [-1, -15, .8], [12, -26, 1.1]], stone);

    // A line strung between two poles, bowed towards the visitor.
    const n = site.slips.length, from = 1.3, to = 9, line = (t: number) => new T.Vector3(from + (to - from) * t, 5 - .5 * Math.sin(Math.PI * t), -8.7 + 2.5 * t + .9 * Math.sin(Math.PI * t));
    const base = site.y(5, -7), spot = (p: T.Vector3) => site.point(p.x, base + p.y, p.z);
    const rope = plainKit(new T.TubeGeometry(new T.CatmullRomCurve3(Array.from({ length: 13 }, (_, i) => spot(line(i / 12)))), 60, .018, 5), "#6b5434");
    site.keep(rope);
    site.scatter("rope", [new T.Matrix4()], stone, rope);
    const pole = plainKit(new T.CylinderGeometry(.055, .07, 6.4, 9).translate(0, 3, 0), "#8a9a48");
    site.keep(pole);
    site.scatter("pole", [0, 1].map(t => { const p = line(t); return site.matrix(p.x, p.z, { sink: .3 }); }), stone, pole);
    const strips: Strip[] = site.slips.map((_, i) => {
      const p = line((i + .5) / n);
      return { at: site.matrix(p.x, p.z, { y: base + p.y, yaw: -30 - 14 * (i / Math.max(1, n - 1) - .5) }), name: i };
    });
    const width = Math.min(.6, (to - from) / Math.max(1, n) * .56), titled = slips(strips, site.slips, [width, width * 5.2]);
    site.keep(titled.map);
    site.own(titled.mesh, titled.low);
    // Older wishes, further in.
    const small = Array.from({ length: 170 }, (_, i): Strip => {
      const c = culms[Math.floor(r() * culms.length)], a = r() * 6.28, d = .4 + r() * .9, x = c.x + Math.cos(a) * d, z = c.z + Math.sin(a) * d;
      return { at: site.matrix(x, z, { y: site.y(x, z) + 2.2 + r() * 3.4, yaw: r() * 360, scale: .7 + r() * .5 }), tint: i };
    });
    const rest = slips(small, [], [.13, .62]);
    site.keep(rest.map);
    site.own(rest.mesh, rest.low);
    const glow = site.lamp(6.2, site.y(6, -31) + 2.6, -31, "#ffcf80", 13, 1.3, .06);
    void glow;
    site.tick(({ focus, dt, still }) => {
      for (let i = 0; i < 16; i++) titled.chosen[i] += ((i === focus ? 1 : 0) - titled.chosen[i]) * (still ? 1 : approach(4.5, dt));
    });
  },
};

import { smooth } from "../globals";
import * as T from "three";
import { flotsam, pads } from "../afloat";
import { halos, river } from "../lanterns";
import { tufts } from "../tufts";
import type { Place } from "../places";
import { hours } from "./hours";

const bridge: [number, number] = [8.2, -9];

export const terraces: Place = {
  models: ["bridge", "gate", "hall", "lantern", "farmhouse", "boat", "rock0", "rock1", "rock2", "rock3", "rock4"], stems: "iris", species: ["pine", "maple"],
  view: "sea", hour: hours.starry, reach: 60, biomeAt: [0, 0], mirror: true, calm: .82, shallow: "#24464a", deep: "#04101a",
  biome: { tip: ["#5f8a72", "#44695e"], root: "#0f1d1a", soil: ["#1f1f22", "#38363a"], height: .5, density: .85, flora: { kind: 2, size: .8, density: .7 } },
  stamps: [
    { kind: "level", x: -2, z: 14, radius: 30, height: 5.4, soft: .55, rough: 3 },
    { kind: "level", x: 6, z: -76, radius: 92, height: -3.4, soft: .26, rough: 9 },
    { kind: "level", x: 11, z: -12, radius: 15, height: -2.4, soft: .5, rough: 2 },
    { kind: "level", x: 37, z: -62, radius: 13, height: 2.4, soft: .7, rough: 3 }, { kind: "add", x: 42, z: -70, radius: 14, height: 5, rough: 3 },
  ],
  shot: { eye: [-4.8, 6.2, 9.5], look: [6.4, -1.2, -44], fov: 43, shift: [.12, .02] },
  soar: [14, 7, -46, 9],
  perform: 13,
  labels: [
    { at: [8.2, 4.3, -9], text: "25% to 28%", note: "corporation tax", from: .02 },
    { at: [9, 1.6, -33], text: "+£7.0bn", note: "2027–28", from: .42 },
    { at: [8, 5, -104], text: "+£13.3bn", note: "2031–32", from: .84, strong: true },
  ],
  litter: ["ginkgo", "maple"],
  drift: { kind: "firefly", amount: .3, tint: "#ffd27a" },
  build(site) {
    const plain = site.makeMatter(), stone = site.makeMatter({ instanced: true });
    plain.uniforms.uEmber.value = 1.8;
    site.put("bridge", ...bridge, { yaw: 10, scale: 1.5, y: .4, matter: plain });
    site.put("gate", -21, -74, { yaw: 26, scale: .92, y: -1.2, matter: plain });
    site.put("hall", 36, -61, { yaw: -40, matter: plain, scale: 1.05 });
    for (const [x, z] of [[-7.6, 3.6], [-1.2, 4.2], [3.6, 3.4]] as const) site.put("lantern", x, z, { yaw: x * 30, matter: plain });
    site.trees("pine", [{ x: 44, z: -68, scale: 1.5 }, { x: 30, z: -66, scale: 1.1 }], { seed: 61, detail: .9, light: "#4d6a58", dark: "#0e1c1c" });
    site.trees("maple", [{ x: -17, z: 1, scale: 1.05 }], { seed: 31, detail: .8, light: "#d8452a", dark: "#4a0c14" });
    site.rocks([[-5.5, -3.4, 1.1], [-8, -4.6, 1.7], [20, -5, 1.3], [18.6, -7.2, .9], [-2.6, -2.6, .6], [28, -54, 1.5], [44, -56, 2], [33, -52, .9], [-12, -6, 2.2], [17, -8, 2]], stone);
    // The way down from the council: a hamlet lighting its windows, reeds, and a boat left for the night.
    site.trees("maple", [{ x: 41, z: 25, scale: .95 }, { x: 33, z: 24.5, scale: .74 }], { seed: 41, detail: .7, light: "#e2562c", dark: "#54101a" });
    site.trees("pine", [{ x: 36, z: 21.4, scale: 1.05, yaw: 200 }, { x: 65, z: -12, scale: 1.35, yaw: 40 }, { x: 69, z: -22, scale: 1.6 }, { x: 72, z: -40, scale: 1.4 }, { x: 74, z: -64, scale: 1.5 }], { seed: 61, detail: .8, light: "#5d7a56", dark: "#12241f" });
    site.trees("maple", [{ x: 67, z: -17, scale: .9 }, { x: 70, z: -30, scale: 1 }, { x: 68, z: -47, scale: .85 }], { seed: 31, detail: .6, light: "#e0632c", dark: "#5a1814" });
    for (const [x, z, yaw, scale] of [[43.5, 28.5, 150, .62], [72.5, -30, 262, .7], [76, -44, 280, .62], [72, -56, 285, .6]] as const) site.put("farmhouse", x, z, { yaw, scale, sink: .25, matter: plain, block: 5 * scale });
    site.put("boat", 47.5, 17.2, { yaw: 74, y: -.06, matter: plain, scale: 1.05 });
    const shore: [number, number, number][] = [], brake = (x0: number, x1: number, z0: number, z1: number, tries: number, lo = -.75, hi = .5) => {
      for (let i = 0; i < tries; i++) { const x = x0 + site.rand() * (x1 - x0), z = z0 + site.rand() * (z1 - z0), y = site.y(x, z); if (y > lo && y < hi) shore.push([x, z, .7 + .55 * site.rand()]); }
    };
    brake(27, 68, 5, 24, 1500); brake(52, 68, -34, -3, 1100); brake(-14, 31, -9, 24, 420); brake(56, 76, -84, -34, 500); brake(26, 48, -78, -52, 260);
    // Left open where the bridge comes ashore and in front of the resting view.
    tufts(site, "reed", shore.filter(([x, z]) => Math.hypot(x - bridge[0], z - bridge[1]) > 7 && !(z > -5 && x > -8 && x < 8)), "#8f9a4e", "#1d2a18");
    pads(site, [[36, 14, 5, 60], [52, 14.4, 5.4, 60], [58, -8, 4.6, 46], [57, -20, 5, 40], [30.5, -1, 4, 44], [-8, -11, 5.6, 64], [1.6, -8.6, 2.6, 20], [23, -14, 5, 40]]);
    flotsam(site, "ginkgo", 46, 2, 74, 34, 520, "#ffc21f");
    flotsam(site, "maple", 20, -8, 80, 40, 260, "#e23a1c");
    const glow = [[-1.2, 4.2], [3.6, 3.4], [-7.6, 3.6], [32, 15], [28.5, 9], [44, 22]] as const;
    for (const [x, z] of glow.slice(3)) site.put("lantern", x, z, { yaw: x * 30, matter: plain });
    const hearths = [[43.5, 28.5], [72.5, -30], [76, -44], [72, -56]] as const;
    const mist = halos([...glow.map(([x, z]) => site.point(x, site.y(x, z) + 1.35, z)), ...hearths.map(([x, z]) => site.point(x, site.y(x, z) + 1.6, z)), site.point(8, 1, -11), site.point(36, site.y(36, -61) + 2.6, -58)], 3.4, .5), warm = new T.Color("#ff9a48");
    [...glow.map(() => .6), ...hearths.map(() => 1.1), 2.2, 1.6].forEach((p, i) => mist.set(i, warm, p));
    site.own(mist.mesh);
    const bank = [[43, 24], [32, 15]].map(([x, z]) => site.lamp(x, site.y(x, z) + 1.6, z, "#ffa050", 12, 1.5, .08));
    void bank;
    const flow = river(2000, site.matrix(bridge[0], bridge[1] + 1.5, { y: 0, yaw: -1 }), site.rand);
    site.own(flow.mesh);
    // A few real lights so the bridge, the bank and the near water catch the glow.
    const near = [[8, -12], [8.4, -22], [10, -34]].map(([x, z]) => site.lamp(x, 1.1, z, "#ff9f4c", 13, 0, .1));
    const posts = [[-1.2, 4.2], [3.6, 3.4], [-7.6, 3.6]].map(([x, z]) => site.lamp(x, site.y(x, z) + 1.5, z, "#ffb468", 5.5, .9, .1));
    const windows = site.lamp(36, site.y(36, -61) + 2.4, -57, "#ffb060", 15, 1.7, .05);
    void windows; void posts;
    let early = 0;
    site.tick(({ stage, still, dt, near: closeness }) => {
      // They set off together and only later drift apart.
      const s = still ? 1 : stage * stage * (3 - 2 * stage);
      // The first few are already on the water as you come round the point.
      early = stage ? early : .3 * smooth(.42, 1, closeness);
      flow.uniforms.uSpread.value = Math.max(.012 + .988 * s, Math.min(1, .012 + early + .9 * s));
      const phase = flow.uniforms.uFlow;
      phase.value = still || !stage ? 0 : (phase.value + smooth(.9, 1, stage) * dt * .0032) % 1;
      near.forEach((l, i) => { l.power = 2.3 * (still ? 1 : smooth(i * .16, i * .16 + .2, stage + (i ? 0 : .2))); });
    });
  },
};

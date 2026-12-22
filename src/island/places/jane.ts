import { smooth } from "../globals";
import { river } from "../lanterns";
import type { Place } from "../places";
import { hours } from "./hours";

const bridge: [number, number] = [8.2, -9];

export const terraces: Place = {
  models: ["bridge", "gate", "hall", "lantern", "rock0", "rock1", "rock2", "rock3", "rock4"], stems: "iris", species: ["pine", "maple"],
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
    const flow = river(2000, site.matrix(bridge[0], bridge[1] + 1.5, { y: 0, yaw: -1 }), site.rand);
    site.own(flow.mesh);
    // A few real lights so the bridge, the bank and the near water catch the glow.
    const near = [[8, -12], [8.4, -22], [10, -34]].map(([x, z]) => site.lamp(x, 1.1, z, "#ff9f4c", 13, 0, .1));
    const posts = [[-1.2, 4.2], [3.6, 3.4], [-7.6, 3.6]].map(([x, z]) => site.lamp(x, site.y(x, z) + 1.5, z, "#ffb468", 5.5, .9, .1));
    const windows = site.lamp(36, site.y(36, -61) + 2.4, -57, "#ffb060", 15, 1.7, .05);
    void windows; void posts;
    site.tick(({ stage, still, time }) => {
      // They set off together and only later drift apart.
      const s = still ? 1 : stage * stage * (3 - 2 * stage);
      flow.uniforms.uSpread.value = .012 + .988 * s;
      flow.uniforms.uFlow.value = s >= 1 ? 0 : 0;
      flow.uniforms.uFlow.value = still ? 0 : smooth(.9, 1, stage) * ((time * .0032) % 1);
      near.forEach((l, i) => { l.power = 2.3 * (still ? 1 : smooth(i * .16, i * .16 + .2, stage + (i ? 0 : .2))); });
    });
  },
};

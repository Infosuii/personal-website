import type { Place } from "../places";
import { hours } from "./hours";

const susuki = { tip: ["#e6dabb", "#c9bb91"], root: "#3b4129", soil: ["#4b4232", "#6a5c44"], height: .92, density: .95, flora: { kind: 0, size: 1.5, density: .95 } } satisfies Place["biome"];

export const home: Place = {
  models: ["rock0", "rock1", "rock2", "rock3", "rock4"], stems: "susuki", species: ["maple"],
  view: "sea", hour: hours.field, biome: susuki, reach: 66,
  stamps: [{ kind: "add", x: 9, z: -25, radius: 22, height: 2.4, rough: 3 }, { kind: "level", x: 0, z: 2, radius: 24, height: 6.6, soft: .9 }],
  shot: { eye: [-1.5, 1.62, 11.5], look: [4.4, 5.6, -25], fov: 38, shift: [.15, -.02] },
  soar: [.6, 17.5, -40, 5.4],
  drift: { kind: "maple", amount: .55 },
  build(site) {
    site.trees("maple", [{ x: 9, z: -25, scale: 1.62, yaw: 24, sink: .2 }], { seed: 4, detail: 1.9 });
    site.trees("maple", [{ x: -34, z: -58, scale: 1.1 }, { x: 44, z: -66, scale: 1.2 }, { x: 58, z: -48, scale: 1 }], { seed: 31, detail: .6 });
    site.shed("maple", 9, -25, { y: 9, radius: 7, height: 4 }, 260, "#e8301a");
    const stone = site.makeMatter({ instanced: true });
    site.rocks([[6, -22.4, .7], [11.6, -21.6, .95], [13.8, -23.8, .55], [7.6, -27.5, 1.1], [2.8, -24.2, .42], [15.5, -28, .8]], stone);
  },
};

export const about: Place = {
  models: ["rock0", "rock1", "rock2", "rock3", "rock4", "lantern", "torii"], stems: "daisy", species: ["sakura"],
  view: "sea", hour: hours.pinkDawn, reach: 58, mirror: true, calm: .72, shallow: "#7f9aa0", deep: "#3c5a70",
  biome: { tip: ["#a9b780", "#8aa568"], root: "#2c3a20", soil: ["#4a4034", "#6b5c48"], height: .42, density: .9, flora: { kind: 3, size: .62, density: .55 } },
  biomeAt: [0, 0],
  stamps: [
    { kind: "level", x: 4, z: -46, radius: 58, height: -3, soft: .5, rough: 7 },
    { kind: "level", x: 11, z: -15, radius: 17, height: 2.7, soft: .62, rough: 4 },
    { kind: "level", x: -4, z: 6, radius: 22, height: 3, soft: .8 },
  ],
  shot: { eye: [-2, 2.3, 12.5], look: [5.2, 4.3, -20], fov: 40, shift: [.13, -.01] },
  drift: { kind: "petal", amount: .7 },
  build(site) {
    site.trees("sakura", [{ x: 12.5, z: -14.5, scale: 1.55, yaw: 200, sink: .2 }], { seed: 6, detail: 1.8 });
    site.trees("sakura", [{ x: -40, z: -8, scale: 1.2 }, { x: 48, z: -20, scale: 1.3 }], { seed: 41, detail: .7 });
    const stone = site.makeMatter({ instanced: true }), plain = site.makeMatter();
    site.rocks([[17, -24, 1.7], [9, -26.5, 1.1], [20.5, -20, 1.2], [5.5, -22, .7], [23, -29, .9], [13.5, -28, .6], [-3, -17.5, .9]], stone);
    site.put("lantern", 7.4, -12.6, { yaw: 30, matter: plain, block: .6 });
    const l = site.lamp(7.4, site.y(7.4, -12.6) + 1.5, -12.6, "#ffb066", 5, .7);
    plain.uniforms.uEmber.value = 1.4;
    site.put("torii", 22, -44, { yaw: -18, scale: 1.7, y: -2.4, matter: plain });
    void l;
  },
};

import { banners } from "../banners";
import { fires } from "../fire";
import { approach, clamp } from "../globals";
import type { Place } from "../places";
import { hours } from "./hours";

/** International ladder snapshots up to the peak, from docs/assets/ladder.svg in the DOOMSDAY repository. */
export const ladder = [87, 54, 68, 63, 41] as const;
const towers: [x: number, z: number][] = [[-1, -46], [11, -62], [22, -64], [31, -67], [42, -74]];
/** The ridge is the season's graph: better ranks stand higher. */
const height = (rank: number) => 1.5 + (87 - rank) / 46 * 17.5;
const ridge = towers.slice(1).flatMap(([x, z], i) => [0, .25, .5, .75, ...(i === 3 ? [1] : [])].map(t => {
  const [a, b] = towers[i], e = t * t * (3 - 2 * t);
  return { x: a + (x - a) * t, z: b + (z - b) * t, height: height(ladder[i]) * (1 - e) + height(ladder[i + 1]) * e };
}));

const camps: [x: number, z: number][] = [[6, -17], [16.5, -20], [-9, -23]], ours: [number, number] = [-1.6, -6];
export const beacons: Place = {
  models: ["watchtower", "brazier", "arrow", "rock0", "rock1", "rock2", "rock3", "rock4"], stems: "lily", species: ["pine"],
  view: "sea", hour: hours.redDusk, reach: 62, biomeAt: [4, -20],
  biome: { tip: ["#6f7a45", "#4f6338"], root: "#171f12", soil: ["#231d19", "#3b3028"], height: .56, density: .9, flora: { kind: 1, size: .84, density: 1 } },
  stamps: [
    { kind: "level", x: 0, z: 0, radius: 34, height: 6, soft: .8 },
    ...ridge.map(r => ({ kind: "rise" as const, ...r, radius: 14 + r.height * 1.15, rough: 5, stretch: 6 })),
  ],
  shot: { eye: [-3.5, .82, 10.5], look: [9, 8.4, -50], fov: 38, shift: [.13, -.06] },
  soar: [-15, 27, -82, 12],
  perform: 6.5, guided: true,
  labels: [
    ...towers.map(([x, z], i) => ({ at: [x, 13.2 + i * .5, z] as [number, number, number], text: ["87th", "54th", "68th", "63rd", "41st"][i], note: ["v48–v50", "v61", "v92", "v106", "v112"][i], strong: i === 4 })),
  ],
  drift: { kind: "ember", amount: .7 },
  build(site) {
    const plain = site.makeMatter(), stone = site.makeMatter({ instanced: true });
    plain.uniforms.uEmber.value = 0;
    const blazes = towers.map(([x, z], i) => {
      site.put("watchtower", x, z, { yaw: 20 + i * 31, matter: plain, sink: .25, block: 2 });
      const y = site.y(x, z) + 8.55;
      return { at: site.point(x, y, z), size: 1.75 + i * .5, smoke: 21 + i * 6 };
    });
    const hearths = [...camps, ours], small = site.makeMatter({ instanced: true });
    small.uniforms.uEmber.value = 0;
    site.scatter("brazier", hearths.map(([x, z], i) => site.matrix(x, z, { yaw: i * 40, scale: 1.15, sink: .05 })), small);
    const hearth = { at: site.point(ours[0], site.y(...ours) + 1.3, ours[1]), size: .92, smoke: 0 };
    const fire = fires([...blazes, hearth]);
    site.own(fire.group);
    const pool = site.lamp(ours[0], site.y(...ours) + 1.9, ours[1], "#ff8a3c", 12, 0, .2);
    const glow = blazes.map((b, i) => {
      const lamp = site.lamp(towers[i][0], b.at.y + .6, towers[i][1], "#ff7a30", 17 + i * 3, 0, .22);
      return lamp;
    });
    const r = site.rand;
    const ring = ([x, z]: [number, number], n: number, d: number, from: number) => Array.from({ length: n }, (_, i): [number, number] => {
      const a = from + i / n * Math.PI * 2;
      return [x + Math.cos(a) * d, z + Math.sin(a) * d];
    });
    const spots: [number, number, number][] = [
      ...ring(ours, 4, 2.7, 2.5).map(([x, z]): [number, number, number] => [x, z, 0]),
      ...camps.flatMap((c, i) => ring(c, 3, 2.9, i * 1.7 + .4).map(([x, z]): [number, number, number] => [x, z, 1 + i])),
      [28, -31, 1], [-16, -42, 2], [31, -42, 3], [-4, -34, 1], [23, -8, 2],
    ];
    const flags = banners(spots.map(([x, z, side]) => ({ at: site.matrix(x, z, { yaw: -58 + r() * 26, tilt: (r() - .5) * .18, scale: .8 + r() * .3, sink: .1 }), dye: ["#8d1410", "#17151a", "#c9bda6", "#17151a"][side], mark: side ? 1 : 0 })), [.78, 3.5], { torn: 1, swings: true });
    site.own(flags.group, flags.shade);
    site.keep(flags);
    site.scatter("arrow", Array.from({ length: 150 }, () => {
      const x = -10 + r() * 46, z = -4 - r() * 44;
      return site.matrix(x, z, { yaw: 60 + r() * 60, tilt: .35 + r() * .5, scale: 1.15 });
    }), site.makeMatter({ instanced: true }));
    site.rocks(Array.from({ length: 26 }, () => {
      const [x, z] = towers[Math.floor(r() * 5)], a = r() * 6.28, d = 2.5 + r() * 10;
      return [x + Math.cos(a) * d, z + Math.sin(a) * d, .35 + r() * r() * 1.9];
    }), stone);
    site.trees("pine", [{ x: -26, z: -48, scale: 1.4 }, { x: 58, z: -72, scale: 1.5 }], { seed: 61, detail: .8, light: "#3d4a34", dark: "#141d18" });
    const ease = (t: number) => { const x = clamp(t); return x * x * (3 - 2 * x); };
    const struck = towers.map(() => -1);
    const spots3 = towers.map(([x, z]) => site.point(x, 0, z));
    site.tick(({ stage, guide, time, dt, still }) => {
      towers.forEach((_, i) => {
        // The eagle lights them as it passes. Arrive any other way and they catch one by one.
        if (stage === 0 && !guide) struck[i] = -1;
        if (guide && struck[i] < 0 && Math.hypot(guide.x - spots3[i].x, guide.z - spots3[i].z) < 3.4) struck[i] = time;
        const on = struck[i] >= 0 ? ease((time - struck[i] - .08) / 1.1) : guide ? 0 : ease((stage - i * .19) / .2);
        fire.lit[i] = still ? 1 : on;
        glow[i].power = fire.lit[i] * (4.2 + i * .8);
        site.cues[i] = still ? 1 : struck[i] >= 0 ? ease((time - struck[i] - .5) / .7) : ease((on - .55) / .4);
      });
      const want = guide || stage > .1 ? .75 : 0, at = towers.length;
      fire.lit[at] += (want - fire.lit[at]) * (still ? 1 : approach(2.2, dt));
      pool.power = fire.lit[at] * 3.4;
      flags.update(still ? 0 : dt, time);
    });
  },
};

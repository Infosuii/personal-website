import * as T from "three";
import { approach, clamp, smooth } from "../globals";
import { halos, lanterns } from "../lanterns";
import type { Place } from "../places";
import { plainKit, road, way } from "../road";
import { tufts } from "../tufts";
import { hours } from "./hours";

const main = way([[-3.4, 14], [-.6, 4], [2.4, -7], [5, -19], [7.6, -34], [8.6, -50], [7, -70], [3, -92]]);
const detour = way([[2.4, -7], [7, -12.5], [14, -18], [18.4, -27], [17.4, -38], [12.4, -47], [8.6, -52]]);
const blocked: [number, number] = [4, -14.6];
const amber = new T.Color("#ffae58"), red = new T.Color("#ff2f1c"), go = new T.Color("#ffd9a0");
const spots = (w: typeof main, n: number, from: number, to: number, side: number) => Array.from({ length: n }, (_, i) => {
  const t = from + (to - from) * i / (n - 1), [x, z] = w.at(t), [a, b] = w.at(t + .01), l = Math.hypot(a - x, b - z), s = (i % 2 ? 1 : -1) * side;
  return { t, x: x - (b - z) / l * s, z: z + (a - x) / l * s };
});
const along = spots(main, 11, .165, .7, 2.7), round = spots(detour, 7, .16, .92, 2.4);

export const riders: Place = {
  models: ["cyclist", "fallen", "lantern", "jizo", "torii", "rock0", "rock1", "rock2", "rock3", "rock4"], species: ["cedar", "fern"],
  view: "sea", hour: hours.rain, reach: 62, biomeAt: [4, -20],
  biome: { tip: ["#5d8f4c", "#33603f"], root: "#0f1e14", soil: ["#141a10", "#28301a"], height: .3, density: .95, flora: { kind: 0, size: 0, density: 0 } },
  stamps: [
    { kind: "level", x: 0, z: 2, radius: 30, height: 6, soft: .8 }, { kind: "level", x: 9, z: -32, radius: 40, height: 6.6, soft: .7, rough: 2 },
    { kind: "add", x: -26, z: -40, radius: 28, height: 7, rough: 6 }, { kind: "add", x: 42, z: -44, radius: 28, height: 8, rough: 6 },
  ],
  bare: [...Array.from({ length: 40 }, (_, i): [number, number, number] => [...main.at(i / 39), 2.2]), ...Array.from({ length: 20 }, (_, i): [number, number, number] => [...detour.at(i / 19), 1.9])],
  shot: { eye: [-3.2, 3.3, 5.5], look: [8.4, .5, -25], fov: 43, shift: [.12, .03] },
  veil: .06,
  soar: [5, 18, -66, 10],
  perform: 15,
  labels: [{ at: [blocked[0], 3.9, blocked[1]], text: "Blocked", note: "seen by the first rider", from: .34 }, { at: [16.6, 3.8, -23], text: "Detour", note: "1 min 40 s longer", from: .56, strong: true }],
  drift: { kind: "rain", amount: 1 },
  build(site) {
    const plain = site.makeMatter(), wood = site.makeMatter({ instanced: true });
    for (const [line, w] of [[main, 1.9], [detour, 1.6]] as const) site.own(road(site, line, w));
    const clear = (x: number, z: number, gap: number) => [main, detour].every(w => { for (let i = 0; i <= 50; i++) { const [a, b] = w.at(i / 50); if (Math.hypot(a - x, b - z) < gap) return false; } return true; });
    const trees: { x: number; z: number; scale: number }[] = [];
    // An avenue first, then the forest behind it.
    for (let i = 0; i < 24; i++) { const t = .06 + i / 24 * .92, [x, z] = main.at(t), s = i % 2 ? 1 : -1; if (clear(x + s * 4.6, z, 3.3) && !(s > 0 && z > -40) && z < -12) trees.push({ x: x + s * (4.5 + site.rand()), z: z + site.rand() * 2, scale: 1.05 + site.rand() * .4 }); }
    for (let i = 0; i < 260 && trees.length < 84; i++) {
      const x = 6 + (site.rand() - .5) * 92, z = 6 - site.rand() * 96;
      if (clear(x, z, 5.6) && Math.hypot(x + 3.6, z - 8.5) > 12 && z < -14 && !(z > -34 && x > -2 && x < 22) && trees.every(o => Math.hypot(o.x - x, o.z - z) > 4.2)) trees.push({ x, z, scale: .9 + site.rand() * .55 });
    }
    // The old ones, close enough to lose their tops.
    trees.push({ x: -12.4, z: -15.8, scale: 1.75 }, { x: -18.5, z: -13.5, scale: 1.6 }, { x: -5.4, z: -15.5, scale: 1.5 }, { x: 15.2, z: -8.4, scale: 1.7 }, { x: 22, z: -14, scale: 1.45 }, { x: -22, z: -19, scale: 1.6 });
    site.trees("cedar", trees, { seed: 71, detail: .8, light: "#5c7f5e", dark: "#0f201c" });
    site.trees("cedar", [
      { x: 60, z: -33, scale: .72 }, { x: 65, z: -36, scale: .52 }, { x: 52, z: -23, scale: .64 }, { x: 42, z: -12, scale: .52 },
      { x: -10, z: 17, scale: .87 }, { x: -15, z: 18, scale: .57 },
    ], { seed: 71, detail: .8 });
    site.rocks([[56, -24, 1.8], [57, -26, .7], [43, -10, 1.3], [40, -8, .7], [34, 29, 2.6], [36, 30, 1.1], [5, 12, 1.5], [7, 11, .8], [-9, 14, 1.8]], wood);
    // The tree that came down in the storm.
    site.scatter("fallen", [site.matrix(blocked[0] - .6, blocked[1], { yaw: 9, scale: 1.06, sink: .12 })], wood);
    const warn = site.lamp(blocked[0] + .6, site.y(...blocked) + 2.6, blocked[1] + 3.4, "#ff4a30", 9, 0, .12);
    const crown = (dx: number, dz: number, roll: number, scale: number) => new T.Matrix4().makeRotationFromEuler(new T.Euler(roll, -site.seat.heading - .22, -Math.PI / 2 + .1, "YXZ")).scale(new T.Vector3(scale, scale * .7, scale)).setPosition(site.point(blocked[0] + dx, site.y(...blocked) + .55, blocked[1] + dz));
    site.trees("cedar", [{ x: 0, z: 0 }], { seed: 77, detail: .55, light: "#43603f", dark: "#0f1d17", at: [crown(.8, -.4, 0, .58), crown(3, -.9, 1.9, .5)] });
    site.rocks([[-6.5, 7, .9], [-8, 5.4, 1.5], [-3, -12, 1.1], [12.4, -30, 1.4], [0, -22, 1.8]], wood);
    site.put("torii", ...main.at(.62), { yaw: 6, scale: 1.25, matter: plain });
    // Ferns crowd the edge of the paving, thickest at the foot of the trees.
    const ferns: [number, number, number][] = [];
    for (let i = 0; i < 4200 && ferns.length < 430; i++) {
      const wild = i % 3 === 0, w = i % 4 ? main : detour, t = site.rand(), [a, b] = w.at(t), s = (site.rand() < .5 ? -1 : 1) * (2.25 + 5 * site.rand() ** 2);
      const x = wild ? -18 + 42 * site.rand() : a + s, z = wild ? 5 - 52 * site.rand() : b + (site.rand() - .5) * 2, size = .55 + .75 * site.rand() ** 1.5;
      if (!clear(x, z, 2) || Math.hypot(x + 3.2, z - 5.5) < 2.6 || Math.hypot(x - blocked[0], z - blocked[1]) < 1.6 || ferns.some(f => Math.hypot(f[0] - x, f[1] - z) < .42 * (f[2] + size))) continue;
      ferns.push([x, z, size]);
    }
    tufts(site, "fern", ferns, "#5d8a48", "#14260f");
    // Six small guardians of travellers, in a row where the road bends.
    const guards = [[-1.35, -3.1], [-1.05, -3.75], [-.76, -4.4], [-.5, -5.05], [-.24, -5.7]] as const;
    guards.forEach(([x, z], i) => site.put("jizo", x - .55, z, { yaw: 72 + i * 3, scale: .4 - .05 * (i % 2), matter: plain }));
    const vigil = site.lamp(0, 0, 0, "#ffb060", 3.6, 1, .25);
    vigil.at.copy(site.point(-.35, site.y(-.35, -4.3) + .5, -4.3));
    const posts = [...along, ...round], pole = plainKit(new T.CylinderGeometry(.05, .065, 2.5, 7).translate(0, 1.25, 0), "#3a2a20");
    const arm = plainKit(new T.BoxGeometry(.62, .06, .06).translate(.24, 2.42, 0), "#3a2a20");
    site.keep(pole); site.keep(arm);
    const stand = posts.map(p => site.matrix(p.x, p.z, { yaw: site.rand() * 40 - 20 }));
    site.scatter("pole", stand, wood, pole);
    site.scatter("arm", stand, wood, arm);
    const crew = lanterns(posts.length + 2, true, .95);
    site.own(crew.mesh);
    const glow = new T.Color();
    const hang = stand.map(m => new T.Vector3(.5, 1.88, 0).applyMatrix4(m)), lights = posts.map((p, i) => { const l = site.lamp(p.x, 0, p.z, "#ffae58", 8.5, 0, .1); l.at.copy(hang[i]); return l; });
    const mist = halos(hang, 2.6, .8);
    site.own(mist.mesh);
    const bikes = [0, 1].map(() => site.lamp(0, -50, 0, "#fff0d0", 8, 0, .04)), hue = posts.map(() => amber.clone()), c = new T.Color(), p = new T.Vector3();
    const stop = .222;
    let started = 0;
    const riders = [0, 1].map(() => {
      const mesh = new T.Mesh(site.kit.cyclist, plain.material), low = new T.Mesh(site.kit.cyclist, plain.depth);
      for (const m of [mesh, low]) m.frustumCulled = m.matrixAutoUpdate = false;
      site.own(mesh, low);
      return { mesh, low, at: new T.Vector3(), yaw: 0 };
    });
    const q = new T.Quaternion(), up = new T.Vector3(0, 1, 0), one = new T.Vector3(1.12, 1.12, 1.12);
    const ride = (i: number, x: number, z: number, power: number, dt: number) => {
      const r = riders[i];
      p.copy(site.point(x, site.y(x, z), z));
      const dx = p.x - r.at.x, dz = p.z - r.at.z, step = Math.hypot(dx, dz);
      // Turn the bars towards the way it is going, unless it has just been put somewhere new.
      if (step > .0001) { const to = Math.atan2(dx, dz); r.yaw = step > 1.5 ? to : r.yaw + Math.atan2(Math.sin(to - r.yaw), Math.cos(to - r.yaw)) * approach(13, dt); }
      r.at.copy(p);
      r.mesh.visible = r.low.visible = power > .02;
      r.mesh.matrix.compose(p, q.setFromAxisAngle(up, r.yaw), one);
      r.low.matrix.copy(r.mesh.matrix);
      r.mesh.matrixWorldNeedsUpdate = r.low.matrixWorldNeedsUpdate = true;
      p.x += Math.sin(r.yaw) * .62; p.y += .74; p.z += Math.cos(r.yaw) * .62;
      bikes[i].at.copy(p).setY(p.y + .3);
      bikes[i].power = power * 3.1;
      crew.set(posts.length + i, p, 0, "#fff2d4", power * 2.6);
    };
    site.tick(({ stage, time, dt, still }) => {
      if (stage < 1 || !started) started = time;
      const t = still ? 16 : stage * 15, loop = time - started;
      // One bike goes ahead and finds the tree.
      const a = clamp(t / 4.6), first = stop * (1 - (1 - a) ** 1.6), [ax, az] = main.at(first);
      ride(0, ax, az, still ? 1 : smooth(0, .3, t), dt);
      // Word runs back down the road, lantern by lantern, and the way round lights up.
      along.forEach((s, i) => {
        const near = s.t > .17 && s.t < .46, told = near && t > 4.7 + Math.max(0, stop - s.t) * 9;
        hue[i].lerp(c.copy(told ? red : amber), still ? 1 : approach(5, dt));
        lights[i].color.copy(hue[i]);
        lights[i].power = smooth(0, .5, t + 1) * (told ? 2.5 + .7 * Math.sin(time * 3) : near || s.t < .2 ? 1.7 : 1.1);
        crew.set(i, hang[i], i, hue[i], told ? 2.7 : 1.9);
        mist.set(i, glow.copy(hue[i]), .38 * lights[i].power);
      });
      round.forEach((_, j) => {
        const i = along.length + j, on = still ? 1 : smooth(7.6 + j * .32, 8.2 + j * .32, t);
        lights[i].color.copy(go);
        lights[i].power = on * 2.3;
        crew.set(i, hang[i], i, go, .02 + on * 2.5);
        mist.set(i, go, on * .9);
      });
      warn.power = still ? 2.4 : 2.4 * smooth(4.7, 6, t);
      // The next bike never meets it.
      const b = still ? 0 : t < 15 ? t - 9.4 : (loop + 5.6) % 13, onMain = b * 6.2 / main.length, fork = .19, extra = (b * 6.2 - fork * main.length) / detour.length;
      if (b > 0 && !still) {
        const [x, z] = onMain < fork ? main.at(.03 + onMain) : extra < 1 ? detour.at(Math.max(0, extra)) : main.at(.56 + (extra - 1) * detour.length / main.length);
        ride(1, x, z, smooth(0, .4, b) * (1 - smooth(1.6, 2.1, extra)), dt);
      } else ride(1, 0, 20, 0, dt);
    });
  },
};

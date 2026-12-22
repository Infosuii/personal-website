import * as T from "three";
import { approach, clamp, mix, smooth } from "../globals";
import { inPieces } from "../kit";
import { lanterns } from "../lanterns";
import type { Place } from "../places";
import { hours } from "./hours";

const tower: [number, number] = [9, -20], turn = 24, yard: [number, number] = [-2.5, -7];
const agents = 14, span = .16;

const fract = (x: number) => x - Math.floor(x);
/** The shader's own dice, so a lantern knows where its timber is. */
function dice3(x: number, y: number) {
  let a = fract(x * .1031), b = fract(y * .1030), c = fract(x * .0973);
  const d = a * (b + 33.33) + b * (a + 33.33) + c * (c + 33.33);
  a += d; b += d; c += d;
  return [fract((a + b) * c), fract((a + c) * b), fract((b + c) * a)];
}

export const scaffold: Place = {
  models: ["pagoda", "scaffold", "timber", "lantern", "rock0", "rock1", "rock2", "rock3", "rock4"], stems: "daisy", species: ["pine", "cedar"],
  view: "sea", hour: hours.blueHour, reach: 58, biomeAt: [2, -12],
  biome: { tip: ["#86a596", "#5f8076"], root: "#16231d", soil: ["#2b2823", "#4a453d"], height: .42, density: .86, flora: { kind: 3, size: .66, density: .95 } },
  stamps: [
    { kind: "level", x: -1, z: 4, radius: 32, height: 6, soft: .8 },
    { kind: "level", x: tower[0], z: tower[1], radius: 19, height: 7.4, soft: .55, rough: 2 },
    { kind: "add", x: -30, z: -58, radius: 34, height: 9, rough: 7 }, { kind: "add", x: 46, z: -56, radius: 32, height: 8, rough: 7 },
  ],
  bare: [[...tower, 9.4], [...yard, 5.2], [3, -11, 4.4], [-1, 0, 2.8], [-2, 5, 2.4], [-3.4, 10, 2.2]],
  shot: { eye: [-6.4, 1.45, 19.5], look: [6.6, 10.4, -20], fov: 41, shift: [.15, -.05] },
  veil: .06,
  perform: 12,
  labels: ["Claude Code", "Codex", "Devin"].map((text, i) => ({ at: [0, 0, 0], text, from: .1 + i * .06 })),
  drift: { kind: "firefly", amount: .4 },
  build(site) {
    const { geometry, middle } = inPieces(site.kit.pagoda), n = middle.length;
    site.keep(geometry);
    const work = site.makeMatter({ assemble: true }), plain = site.makeMatter(), stone = site.makeMatter({ instanced: true });
    const a = turn * Math.PI / 180, dx = yard[0] - tower[0], dz = yard[1] - tower[1];
    work.uniforms.uYard.value.set(Math.cos(a) * dx - Math.sin(a) * dz, 0, Math.sin(a) * dx + Math.cos(a) * dz);
    work.uniforms.uEmber.value = 2.1;
    plain.uniforms.uEmber.value = 1.5;
    const model = site.put("pagoda", ...tower, { yaw: turn, matter: work, geometry, block: 7 });
    model.frustumCulled = false;
    site.put("scaffold", ...tower, { yaw: turn, matter: plain, sink: .1 });
    for (const [x, z, yaw] of [[-4.6, -9.6, 70], [-.2, -4.6, 96], [3.4, -9, 58]] as const) site.put("timber", x, z, { yaw, matter: plain });
    for (const [x, z] of [[-3.4, 3.4], [2.6, 1.2], [4.6, -6]] as const) site.put("lantern", x, z, { yaw: x * 40, scale: .95, matter: plain });
    site.trees("pine", [{ x: -19, z: -22, scale: 1.5 }, { x: 25, z: -16, scale: 1.35 }, { x: -27, z: -36, scale: 1.7 }], { seed: 61, detail: .85, light: "#5a7a68", dark: "#142a28" });
    site.trees("cedar", Array.from({ length: 26 }, (_, i) => ({ x: (i % 2 ? 1 : -1) * (24 + site.rand() * 34) + 8, z: -34 - site.rand() * 42, scale: .8 + site.rand() * .5 })), { seed: 71, detail: .7, light: "#4a6a5c", dark: "#101f22" });
    site.rocks([[-9, -2, .8], [-10.5, -4, 1.3], [16, -6, 1], [19, -9, 1.6], [-13, -14, 1.2], [3.8, .6, .5], [22, -24, 2]], stone);

    const crew = lanterns(agents, true, 1.15);
    site.own(crew.mesh);
    const lamps = Array.from({ length: 5 }, () => site.lamp(0, 0, 0, "#ffa858", 9.5, 0, .1));
    const stands = [[-3.4, 3.4], [2.6, 1.2]].map(([x, z]) => site.lamp(x, site.y(x, z) + 1.5, z, "#ffb468", 5, 0, .1));
    // Once the roof is on, everyone hangs a lantern from an eave.
    const hooks = Array.from({ length: agents }, (_, i) => {
      const order = [[1, 3], [2, 2], [3, 3], [0, 2], [0, 3], [1, 2], [2, 3], [3, 2], [0, 0], [1, 1], [2, 0], [3, 1], [0, 1], [1, 0]][i], [level, corner] = order;
      let y = .85;
      for (let l = 0; l < level; l++) y += 2.5 - l * .16 + 1.12;
      const e = (4.8 - level * .41) * 1.0;
      return new T.Vector3(corner % 2 ? -e : e, y + 2.5 - level * .16 - .42, corner > 1 ? e : -e).applyMatrix4(model.matrix);
    });
    const spots = Array.from({ length: agents }, (_, i) => site.point(yard[0] + Math.cos(i * 2.4) * (1.2 + i * .22), site.y(...yard) + 1.1 + (i % 3) * .35, yard[1] + Math.sin(i * 2.4) * (1 + i * .16)));
    const at = spots.map(p => p.clone()), task = Array.from({ length: agents }, () => -1), heat = new Float32Array(agents), aim = new T.Vector3();
    let handed = 0, held = 0;
    site.tick(({ stage, time, dt, still, guide }) => {
      const built = still ? 1 : smooth(.05, .9, stage) * .35 + clamp((stage - .05) / .85) * .65, front = built * (1 + span);
      if (stage === 0) { handed = 0; task.fill(-1); if (!guide) { at.forEach((p, i) => p.copy(spots[i])); heat.fill(0); } }
      work.uniforms.uBuilt.value = built;
      work.uniforms.uLitUpTo.value = still ? 1 : smooth(.8, 1, stage) * 1.05;
      held = built >= 1 ? held + dt : 0;
      for (let i = 0; i < agents; i++) {
        let t = task[i] < 0 ? 2 : (front - task[i] / (n - 1)) / span;
        if (t > 1.04 && built > 0 && built < 1) {
          // Next job: the first timber nobody has picked up.
          handed = Math.max(handed + 1, Math.ceil(front * (n - 1)) + 1);
          task[i] = Math.min(n - 1, handed);
          t = (front - task[i] / (n - 1)) / span;
        }
        if (built >= 1) aim.copy(hooks[i]);
        else if (built <= 0 || task[i] < 0) aim.copy(spots[i]);
        else {
          const { id, x, y, z } = middle[task[i]], [hx, hy, hz] = dice3(id, 3.1), u = clamp(t), e = u * u * (3 - 2 * u), home = work.uniforms.uYard.value;
          aim.set(mix(home.x + (hx - .5) * 15, x, e), mix(home.y + .25 + hz * .5, y, e) + Math.sin(e * Math.PI) * (2.5 + 3 * hx) + (1 - e) * e * y * .5 + .75, mix(home.z + (hy - .5) * 7, z, e)).applyMatrix4(model.matrix);
        }
        at[i].lerp(aim, still ? 1 : approach(built >= 1 ? 1.5 : 5, dt));
        const p = at[i];
        // The ember lights the first, and each one lights the next.
        const want = still || stage > .012 + i * .006 ? 1 : 0;
        heat[i] = still ? 1 : mix(heat[i], want, approach(3, dt));
        crew.set(i, aim.copy(p).add(new T.Vector3(0, Math.sin(time * 1.7 + i) * .05, 0)), time * .3 + i, i < 3 ? "#ffc06a" : "#ff9c48", heat[i] * (i < 3 ? 2.5 : 1.9) + .012);
        if (i < 5) { lamps[i].at.copy(p); lamps[i].power = heat[i] * 2.5; }
        if (i < 3) { (site.pins[i] ??= new T.Vector3()).copy(p).y += .85; site.cues[i] = still ? 1 : heat[i] * smooth(.08 + i * .05, .16 + i * .05, stage); }
      }
      stands.forEach(l => { l.power = heat[0] * 1.1; });
    });
  },
};

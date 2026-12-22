import * as T from "three";
import { banners } from "../banners";
import { clamp, shared, smooth } from "../globals";
import { Spring } from "../guide";
import type { Place } from "../places";
import { hours } from "./hours";

const council: [number, number] = [2, -12], radius = 6.6;
const nations = ["Valdoria", "Kessaria", "Nordhaven", "Ostrava", "Zarnia"], dyes = ["#a8201a", "#1e2c4c", "#e4dcc8", "#c78a1e", "#23402f"];
const seats = nations.map((_, i): [number, number] => { const a = (i - 2) * .74; return [council[0] + Math.sin(a) * radius * 1.12, council[1] - Math.cos(a) * radius]; });

export const capital: Place = {
  models: ["castle", "brazier", "wall", "rock0", "rock1", "rock2", "rock3", "rock4"], stems: "susuki", species: ["ginkgo", "pine"],
  view: "mountain", turn: 14, hour: hours.goldNoon, reach: 62, biomeAt: [4, -18],
  biome: { tip: ["#dcb44a", "#b98f38"], root: "#4a4420", soil: ["#5a4a30", "#7c6844"], height: .66, density: .93, flora: { kind: 0, size: 1.02, density: .16 } },
  stamps: [
    { kind: "level", x: 0, z: 0, radius: 34, height: 6.2, soft: .8 },
    { kind: "add", x: 17, z: -70, radius: 50, height: 13, rough: 6 }, { kind: "level", x: 17, z: -70, radius: 20, height: 19, soft: .5 },
    { kind: "add", x: -44, z: -62, radius: 34, height: 8, rough: 8 },
  ],
  bare: [[...council, 3.6], ...seats.map(([x, z]): [number, number, number] => [x, z, .9])],
  shot: { eye: [-5, 1.6, 13], look: [8.6, 9.4, -46], fov: 40, shift: [.145, -.05] },
  perform: 5,
  labels: nations.map((text, i) => ({ at: [seats[i][0] - .55, 6.75, seats[i][1]], text })),
  drift: { kind: "ginkgo", amount: .75 },
  build(site) {
    const plain = site.makeMatter(), stone = site.makeMatter({ instanced: true });
    plain.uniforms.uEmber.value = .25;
    site.put("castle", 17, -70, { yaw: -24, matter: plain, sink: .3, scale: 1.06 });
    site.scatter("wall", Array.from({ length: 11 }, (_, i) => { const a = -1.5 + i * .3; return site.matrix(17 + Math.sin(a) * 25, -70 + Math.cos(a) * 25, { yaw: a * 57.3, scale: 1.24, sink: .4 }); }), stone);
    site.scatter("brazier", [site.matrix(council[0] - 1.9, council[1] + 1, { scale: 1.05 }), site.matrix(council[0] + 2.3, council[1] + .4, { scale: 1.05, yaw: 50 })], stone);
    site.trees("ginkgo", [{ x: -21, z: -30, scale: 1.35 }, { x: 30, z: -29, scale: 1.15 }, { x: -33, z: -46, scale: 1.5 }, { x: 40, z: -38, scale: 1.45 }, { x: -14, z: -50, scale: 1.1 }, { x: 49, z: -58, scale: 1.4 }], { seed: 81, detail: 1.1 });
    site.trees("pine", [{ x: 33, z: -66, scale: 1.3 }, { x: 2, z: -64, scale: 1.2 }, { x: -52, z: -60, scale: 1.8 }], { seed: 61, detail: .8, light: "#6d8a4a", dark: "#27422c" });
    site.trees("pine", [{ x: -55, z: -5, scale: 1.24 }, { x: -62, z: -9 }, { x: -39, z: 35, scale: .82 }, { x: -28, z: 39, scale: 1.32 }], { seed: 61, detail: .8 });
    site.rocks([[-54, -4, 1.9], [-51, -3, .9], [-48, -5, 1.1], [-36, 35, 1.4], [-29, 38, 2.2]], stone);
    site.rocks([[-9, -7, .7], [-11, -8.6, 1.2], [13, -5, .8], [15, -7, 1.5], [-3, 3, .4], [20, -18, 1.8], [6, -46, 2.4], [28, -48, 2.8]], stone);
    // Cloth trails downwind, which from here is to the left, so every emblem faces the visitor.
    const audience = seats.map(([x, z]) => Math.atan2(capital.shot.eye[0] - x, capital.shot.eye[2] - z) - site.seat.heading + Math.PI);
    const facing = audience.map(yaw => new Spring(yaw));
    const cloth = banners(seats.map(([x, z], i) => ({ at: site.matrix(x, z, { sink: .15 }), dye: dyes[i], mark: i })), [1.25, 5.6]);
    site.own(cloth.group, cloth.shade);
    site.keep(cloth);
    const own = seats.map(([x, z]) => site.point(x, site.y(x, z) - .15, z)), one = new T.Vector3(1, 1, 1), q = new T.Quaternion(), up = new T.Vector3(0, 1, 0), m = new T.Matrix4();
    const center = site.seat.world(...council);
    let speaker = -1, said = -99, turnOf = 0;
    site.tick(({ stage, time, dt, still, near }) => {
      if (stage === 0) { said = -99; speaker = -1; turnOf = 0; }
      if (stage > .02 && time - said > (speaker < 0 ? 3.2 : 5.4) && near > .9 && !still) {
        // You speak first. Then the table answers, one leader at a time.
        speaker = turnOf++ % 2 ? (turnOf * 3 + 1) % 5 : -1;
        said = time;
      }
      const age = time - said, [ox, oz] = speaker < 0 ? center : [own[speaker].x, own[speaker].z];
      if (age >= 0 && age < 3.2 && near > .3 && !still) {
        const pulse = smooth(0, .45, age) * (1 - smooth(2, 3.2, age)) * Math.exp(-age * .55);
        shared.uGust.value.set(ox, oz, age * .3, 1.1 * pulse * smooth(.3, .9, near));
      }
      own.forEach((p, i) => {
        const heard = age - .15 - Math.hypot(p.x - ox, p.z - oz) / 10.2;
        // Listeners turn towards the speaker without hiding their crests edge-on, then the wind has the cloth back.
        const front = audience[i], bearing = Math.atan2(ox - p.x, oz - p.z) - front, lee = Math.atan2(-shared.uWind.value.y, shared.uWind.value.x);
        const answer = i === speaker ? 0 : .5 * Math.sin(bearing);
        const release = speaker < 0 ? 1.5 : 2.9;
        const listen = smooth(0, .44, heard) * (1 - smooth(release, release + .84, heard));
        const loose = clamp(Math.sin(lee - front) * (Math.cos(lee - front) > 0 ? 1 : 0), -.5, .5) * .75 + .1 * Math.sin(time * .53 + i * 1.7);
        const target = front + answer * listen + loose * (1 - listen);
        if (still || stage === 0) facing[i].set(front);
        else facing[i].turn(target, 2.2 + .16 * i, dt);
        cloth.set(i, m.compose(p, q.setFromAxisAngle(up, facing[i].x), one));
        site.cues[i] = still ? 1 : clamp((stage - .06 - i * .09) / .1);
      });
      cloth.update(still ? 0 : dt, time);
    });
  },
};

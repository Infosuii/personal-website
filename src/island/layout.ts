import * as T from "three";
import { flights } from "./flights";
import { Guide } from "./guide";
import type { Biome, Land, Stamp } from "./land";
import { place as frame } from "./lens";
import type { Place } from "./places";

/** Places per island. A longer catalogue continues on the next one. */
export const capacity = 14;
const ring = 250, step = Math.PI * 2 / (capacity + 4);

export class Seat {
  readonly origin = new T.Vector3();
  readonly matrix = new T.Matrix4();
  constructor(readonly place: Place, x: number, z: number, readonly heading: number) {
    this.origin.set(x, 0, z);
    this.matrix.makeRotationY(-heading).setPosition(x, 0, z);
  }
  /** Local metres (x right, z towards the viewer) to the island. */
  world(x: number, z: number): [number, number] {
    const c = Math.cos(this.heading), s = Math.sin(this.heading);
    return [this.origin.x + c * x - s * z, this.origin.z + s * x + c * z];
  }
}

export function layout(places: Place[], names: string[]) {
  const seats = places.map((place, k) => {
    const a = k * step, r = ring + 11 * Math.sin(k * 2.3) * (k ? 1 : 0);
    const x = Math.sin(a) * r, z = Math.cos(a) * r;
    // Facing the mountain means looking back at the middle of the ring.
    const inward = Math.atan2(-x, z);
    return new Seat(place, x, z, inward + (place.view === "sea" ? Math.PI : 0) + (place.turn ?? 0) * Math.PI / 180);
  });
  const stamps: Stamp[] = [], biomes: Biome[] = [], bare: [number, number, number][] = [];
  const flat = { at: () => 0 } as unknown as Land;
  seats.forEach((seat, k) => {
    const { place } = seat, route = flights[`${names[k - 1]}>${names[k]}`];
    // A guide that swims gets a stream to do it in, narrow at the spring and wide where it meets the lake.
    if (route && route.level !== undefined) {
      const from = seats[k - 1], line = new Guide(route, [from, seat], flat, [], frame(from.place.shot, from, flat), frame(place.shot, seat, flat)).trace(.5);
      let run = 0, laid = -9;
      line.forEach(([x, z], i) => {
        if (i) run += Math.hypot(x - line[i - 1][0], z - line[i - 1][1]);
        if (run - laid < 4.5) return;
        laid = run;
        const w = Math.min(1, run / 46);
        stamps.push({ kind: "level", x, z, radius: 10.5 + 14 * w * w * (3 - 2 * w) + 1.5 * Math.sin(run * .3), height: -1.6, soft: .86 - .06 * w, rough: 1.4 });
      });
    }
    for (const s of place.stamps ?? []) {
      const [x, z] = seat.world(s.x, s.z);
      stamps.push({ ...s, x, z, angle: (s.angle ?? 0) - seat.heading });
    }
    for (const [x, z, r] of place.bare ?? []) bare.push([...seat.world(x, z), r]);
    const [x, z] = seat.world(...(place.biomeAt ?? [0, -14]));
    biomes.push({ ...place.biome, x, z, radius: place.reach ?? 46 });
    // A rise between neighbours keeps the next place out of sight until you crest it.
    if (k < seats.length - 1) {
      const a = (k + .5) * step;
      for (const [r, h, w] of [[ring - 40, 9, 34], [ring + 42, 10, 36]]) {
        stamps.unshift({ x: Math.sin(a) * r, z: Math.cos(a) * r, radius: w, kind: "add", height: h, rough: 9 });
      }
    }
  });
  return { seats, stamps, biomes, bare };
}
export type Layout = ReturnType<typeof layout>;

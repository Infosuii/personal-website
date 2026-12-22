import * as T from "three";
import { shed, type Drift } from "./drift";
import { dice, shared } from "./globals";
import type { bitKinds, Sheets, Stem } from "./foliage";
import type { Matter } from "./kit";
import type { Biome, Land, Stamp } from "./land";
import type { Seat } from "./layout";
import type { Key } from "./lens";
import type { Hour } from "./palette";
import { grow, plant, type Form, type Grove, type Species } from "./trees";

export type Shot = Key;

/** Moving tags can take separate lanes so the names stay legible when their anchors cross. */
export type Label = { at: [x: number, y: number, z: number]; text: string; note?: string; from?: number; strong?: boolean; lane?: number };

export type Place = {
  view: "mountain" | "sea"; turn?: number;
  hour: Hour;
  biome: Omit<Biome, "x" | "z" | "radius">; biomeAt?: [number, number]; reach?: number;
  stamps?: Stamp[];
  /** Trodden ground where nothing grows: x, z, radius. */
  bare?: [number, number, number][];
  shot: Shot;
  /** Where the guide waits: x, height, z and the radius of its circle. */
  soar?: [number, number, number, number];
  drift: Drift;
  /** Loose leaves the place scatters itself, on water or on a path. */
  litter?: (typeof bitKinds[number])[];
  /** Seconds the scene takes to act itself out on arrival. */
  /** How much further than usual the mist behind the words reaches. */
  veil?: number;
  perform?: number;
  guided?: boolean;
  labels?: Label[];
  mirror?: boolean; calm?: number; deep?: string; shallow?: string;
  /** Files to fetch before build() runs. */
  models: string[]; stems?: Stem; species: Species[];
  build(site: Site): void;
};

export type Beat = {
  time: number; dt: number;
  /** 1 while this is the stop on screen, falling to 0 as it scrolls away. */
  near: number;
  /** How much of its performance the place has given, from 0 to 1. */
  stage: number;
  pointer?: { x: number; z: number };
  /** The strip of paper somebody is pointing at. */
  focus: number;
  /** The guide, while it is bringing this place to life. */
  guide?: T.Vector3;
  still: boolean;
};

export type Lamp = { at: T.Vector3; color: T.Color; reach: number; power: number; flicker: number };

export class Site {
  readonly group = new T.Group();
  readonly shade = new T.Group();
  readonly lamps: Lamp[] = [];
  readonly groves: Grove[] = [];
  /** Overrides when each label appears, from 0 to 1. */
  readonly cues: number[] = [];
  /** World positions for labels that move with something. */
  /** Names for the strips of paper in the grove. */
  slips: string[] = [];
  readonly pins: (T.Vector3 | undefined)[] = [];
  readonly ticks: ((beat: Beat) => void)[] = [];
  readonly blocks: [x: number, z: number, radius: number][] = [];
  readonly rand: () => number;
  private readonly trash: { dispose(): void }[] = [];
  constructor(
    readonly seat: Seat, readonly kit: Record<string, T.BufferGeometry>, readonly land: Land, readonly sheets: { leaves: Sheets<Species>; bits: Sheets<typeof bitKinds[number]> },
    private readonly forms: Map<string, Form>, readonly makeMatter: (o?: { assemble?: boolean; instanced?: boolean }) => Matter, seed: number,
  ) {
    this.rand = dice(seed);
  }
  y(x: number, z: number) { return this.land.at(...this.seat.world(x, z)); }
  point(x: number, y: number, z: number) {
    const [a, b] = this.seat.world(x, z);
    return new T.Vector3(a, y, b);
  }
  keep<X extends { dispose(): void }>(x: X) { this.trash.push(x); return x; }
  matrix(x: number, z: number, { yaw = 0, scale = 1, y, sink = 0, tilt = 0 }: { yaw?: number; scale?: number | [number, number, number]; y?: number; sink?: number; tilt?: number } = {}) {
    const s = typeof scale === "number" ? [scale, scale, scale] : scale;
    return new T.Matrix4().compose(
      this.point(x, (y ?? this.y(x, z)) - sink, z),
      new T.Quaternion().setFromEuler(new T.Euler(tilt, yaw * Math.PI / 180 - this.seat.heading, 0, "YXZ")), new T.Vector3(...s as [number, number, number]));
  }
  put(name: string, x: number, z: number, o: Parameters<Site["matrix"]>[2] & { matter: Matter; block?: number; geometry?: T.BufferGeometry }) {
    const geometry = o.geometry ?? this.kit[name], mesh = new T.Mesh(geometry, o.matter.material), low = new T.Mesh(geometry, o.matter.depth);
    const m = this.matrix(x, z, o);
    for (const t of [mesh, low]) { t.matrixAutoUpdate = false; t.matrix.copy(m); t.matrixWorld.copy(m); }
    this.group.add(mesh);
    this.shade.add(low);
    if (o.block) this.blocks.push([...this.seat.world(x, z), o.block]);
    return mesh;
  }
  scatter(name: string, at: T.Matrix4[], matter: Matter, geometry = this.kit[name]) {
    const make = (material: T.Material) => {
      const mesh = new T.InstancedMesh(geometry, material, at.length);
      at.forEach((m, i) => mesh.setMatrixAt(i, m));
      mesh.computeBoundingSphere();
      return this.keep(mesh);
    };
    const mesh = make(matter.material), low = make(matter.depth);
    low.instanceMatrix = mesh.instanceMatrix;
    this.group.add(mesh);
    this.shade.add(low);
    return mesh;
  }
  /** Trees in a few shared forms. Three shapes, turned and scaled, read as a wood. */
  trees(species: Exclude<Species, "fern">, spots: { x: number; z: number; scale?: number; yaw?: number; sink?: number }[], o: { forms?: number; detail?: number; seed?: number; light?: string; dark?: string; at?: T.Matrix4[] } = {}) {
    const count = Math.min(o.forms ?? 3, spots.length);
    for (let f = 0; f < count; f++) {
      const seed = (o.seed ?? 20) + f, key = `${species}-${seed}-${o.detail ?? 1}`;
      let form = this.forms.get(key);
      if (!form) this.forms.set(key, form = grow(species, seed, o.detail ?? 1));
      const mine = spots.filter((_, i) => i % count === f);
      const grove = plant(species, form, o.at ?? mine.map(s => this.matrix(s.x, s.z, { yaw: s.yaw ?? this.rand() * 360, scale: s.scale ?? 1, sink: s.sink ?? .1 })), this.sheets.leaves.texture, o);
      this.groves.push(grove);
      this.group.add(grove.group);
      this.shade.add(...grove.shade);
      for (const s of mine) if (species !== "bamboo") this.blocks.push([...this.seat.world(s.x, s.z), .7 * (s.scale ?? 1)]);
    }
  }
  rocks(spots: [x: number, z: number, size: number][], matter: Matter) {
    for (let k = 0; k < 5; k++) {
      const mine = spots.filter((_, i) => i % 5 === k);
      if (mine.length) this.scatter(`rock${k}`, mine.map(([x, z, s]) => this.matrix(x, z, { yaw: this.rand() * 360, scale: [s, s * (.8 + this.rand() * .4), s], sink: s * .12 })), matter);
      for (const [x, z, s] of mine) if (s > .8) this.blocks.push([...this.seat.world(x, z), s]);
    }
  }
  lamp(x: number, y: number, z: number, color: string, reach: number, power = 1, flicker = .12) {
    const lamp: Lamp = { at: this.point(x, y, z), color: new T.Color(color), reach, power, flicker };
    this.lamps.push(lamp);
    return lamp;
  }
  /** A mesh of the place's own, already in world space. */
  own(mesh: T.Object3D, shade?: T.Object3D) {
    this.group.add(mesh);
    if (shade) this.shade.add(shade);
    return mesh;
  }
  /** Leaves stream off a crown at x, z. */
  shed(kind: typeof bitKinds[number], x: number, z: number, crown: { y: number; radius: number; height: number }, count: number, tint: string) {
    const mesh = shed(this.sheets.bits.texture, this.sheets.bits.layer(kind), { at: this.point(x, this.y(x, z) + crown.y, z), radius: crown.radius, height: crown.height }, count, tint);
    return this.own(mesh);
  }
  tick(fn: (beat: Beat) => void) { this.ticks.push(fn); }
  dispose() {
    for (const o of [this.group, this.shade]) o.traverse(m => {
      const mesh = m as T.Mesh;
      if (!mesh.isMesh) return;
      (Array.isArray(mesh.material) ? mesh.material : [mesh.material]).forEach(x => x.dispose());
    });
    this.trash.forEach(x => x.dispose());
  }
}

export const uniform = <V>(value: V) => ({ value });
export const world = { ...shared };

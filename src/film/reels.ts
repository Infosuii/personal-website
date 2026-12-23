import flight from "./clips/home-beacons.mp4?url";
import timing from "./clips/home-beacons.json" with { type: "json" };
import home from "./clips/home.mp4?url";
import homeStill from "./clips/home.webp?url";
import beacons from "./clips/beacons.mp4?url";
import beaconsStill from "./clips/beacons.webp?url";
import type { Quad } from "./lay";

export type Clip = {
  src: string;
  /** Seconds the end of a loop dissolves into its start. The picture is filmed to match over that stretch. */
  loop?: number;
  /** Where a loop starts over, if not at the beginning. */
  from?: number;
  /** A second picture of how close everything is, white near and black far. A scene at rest then leans in depth with the pointer. */
  near?: string;
};
export type Rest = {
  /** Shown until the clip has loaded. It is the clip's first picture. */
  still?: string;
  clip: Clip; words: "light" | "dark"; mist: [r: number, g: number, b: number];
  /** How far the mist behind the words reaches across the picture, how thick it is behind the menu, and how far the bare paper reaches in ink. */
  veil?: [reach: number, menu: number, ink?: number];
  /** Which part of the picture to keep when the window is a different shape. */
  keep: [x: number, y: number];
  /** Seconds the scene takes to come to life when it is cut to. */
  perform: number;
  /** `from` is how far through that a tag appears, and `at` where it points in the picture. */
  labels: { text: string; note?: string; strong?: boolean; from: number; at: [x: number, y: number]; near?: number }[];
  /** What can be pressed, by its corners in the picture. `pic` is a file in public/work without its ending, and opens the gallery there. A strip belongs to that row of the list, and strip 0 stays blank. */
  signs?: { at: Quad; near?: number[]; pic?: string; strip?: number }[];
  /** The camera it was drawn with (position, turn, lens), then how many metres away the white in `near` is. */
  view?: number[];
  /** Everything here glows red, so ink has to look harder for what really is red. */
  ember?: boolean;
};
export type Flight = {
  clip: Clip;
  /** Seconds into the clip when the camera lands, and when the scene it lands in has come to life. */
  land: number; done: number;
  /** Seconds into the clip when the resting loop of the stop it reaches shows the very same moment, so one can become the other. */
  meets?: number;
  /** Every `step` seconds: the page's place until landing, and the camera (position, turn, lens) to the end. */
  step: number; page: number[]; view: number[][];
  /** What the page takes for the same way, once it is up to speed. */
  seconds?: number;
  /** Where along the way the light goes, as places on the page: still day, and gone. */
  dusk?: [day: number, night: number];
};

const done = timing.lit[4] + 1, ladder = [["87th", "v48–v50"], ["54th", "v61"], ["68th", "v92"], ["63rd", "v106"], ["41st", "v112"]];
export const rests: Record<string, Rest> = {
  home: { still: homeStill, clip: { src: home, loop: 1 }, words: "dark", mist: [.94, .885, .86], keep: [.56, .5], perform: 4, labels: [], view: timing.view[0] },
  beacons: {
    ember: true, view: timing.view.at(-1),
    still: beaconsStill, clip: { src: beacons, from: .3, loop: .7 }, words: "light", mist: [.17, .05, .065], keep: [.6, .5], perform: 3,
    labels: ladder.map(([text, note], i) => ({ text, note, strong: i === 4, from: (timing.lit[i] - timing.land) / (done - timing.land), at: timing.pins[i] as [number, number] })),
  },
};
type Marks = Record<string, number[][]>;
type Timing = Pick<Flight, "land" | "step" | "page" | "view" | "seconds">;
const files = import.meta.glob<string>("./clips/*.{mp4,webp}", { eager: true, query: "?url", import: "default" });
const notes = import.meta.glob<unknown>("./clips/*.json", { eager: true, import: "default" });

/** A stop filmed in one place and at rest. Blender writes down where its framed pictures, strips and names are. Without a loop it is one still picture. */
function place(shore: string, look: Pick<Rest, "words" | "mist"> & Partial<Rest>): Rest | undefined {
  const still = files[`./clips/${shore}.webp`], loop = files[`./clips/${shore}.mp4`], near = files[`./clips/${shore}-near.webp`], marks = notes[`./clips/${shore}.json`] as Marks | undefined;
  if (!still || !marks) return;
  // A name that starts with "free" is room kept for something later, and nothing to press yet.
  const all = Object.entries(marks).filter(([n]) => n !== "camera" && !n.startsWith("free")), named = all.filter(([n]) => n.startsWith("tag "));
  return {
    ...(loop ? { still, clip: { src: loop, loop: 1, near } } : { clip: { src: still, near } }),
    keep: [.6, .5], perform: 2.5, view: marks.camera?.[0],
    labels: named.map(([n, [p]], i) => ({ text: n.slice(4), from: .15 + .6 * i / named.length, at: [p[0], p[1]], near: p[3] })),
    signs: all.filter(([n]) => !n.startsWith("tag ")).map(([n, p]) => ({ at: p.map(([x, y]) => [x, y]) as Quad, near: p.map(q => q[3] ?? 0), ...(n.startsWith("strip") ? { strip: +n.slice(5) } : { pic: n }) })),
    ...look,
  };
}
const places: Record<string, Pick<Rest, "words" | "mist"> & Partial<Rest>> = {
  scaffold: { words: "light", mist: [.07, .12, .24] },
  capital: { words: "dark", mist: [.95, .9, .87] },
  terraces: { words: "light", mist: [.13, .08, .2] },
  riders: { words: "light", mist: [.04, .08, .09], veil: [.33, 0, .47] },
  peaks: { words: "light", mist: [.04, .09, .14] },
  college: { words: "dark", mist: [.9, .94, .88], veil: [.44, .8] },
  about: { words: "dark", mist: [.97, .9, .9], veil: [.33, .55] },
};
for (const [shore, look] of Object.entries(places)) { const r = place(shore, look); if (r) rests[shore] = r; }

/** Keyed by the two stops they join. */
export const flights: Record<string, Flight> = { "home-beacons": { clip: { src: flight }, land: timing.land, done, meets: 15.267, step: timing.step, page: timing.page, view: timing.view, dusk: [.44, .58] } };
for (const [path, src] of Object.entries(files)) {
  const name = path.slice(8, -4), t = notes[`./clips/${name}.json`] as Timing | undefined;
  if (path.endsWith(".mp4") && t?.page && !flights[name]) flights[name] = { clip: { src }, ...t, done: t.land + 2.5, meets: t.land };
}

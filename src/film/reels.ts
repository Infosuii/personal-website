import timing from "./clips/home-beacons.json" with { type: "json" };
import homeStill from "./clips/home.webp?url";
import beaconsStill from "./clips/beacons.webp?url";
import type { Quad } from "./lay";
import { turns, type Turn } from "./menu";
import { full, light, weight } from "./quality";
import { winds } from "./spool";

export type Clip = {
  src: string;
  /** The same clip in full quality, in parts, for those who can have it. */
  full?: string[];
  /** How many bytes that is. */
  weight?: number;
  /** A flight follows the scrolling, so it comes in short groups of frames that the page unpacks itself (IVF), and in parts too. */
  wound?: string[];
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
  /** When the first place's camera gives way to the second's. */
  turn?: number;
  /** When the name of the place it leads to comes up, and when it goes again. */
  name?: [from: number, to: number];
  /** What the page takes for the same way, once it is up to speed. */
  seconds?: number;
  /** Where along the way the light goes, as places on the page: still day, and gone. */
  dusk?: [day: number, night: number];
  /** When the menu changes between light and dark words, by the sky behind it. */
  menu?: Turn[];
};

const files = import.meta.glob<string>("./clips/*.{mp4,webp}", { eager: true, query: "?url", import: "default" });
/** The film is in AV1. A browser that can't play it, like Safari on a Mac before the M3, gets the still pictures and turns the page between them. */
const av1 = document.createElement("video").canPlayType('video/mp4; codecs="av01.0.09M.10"') !== "";
const film = (name: string): Pick<Clip, "src" | "full" | "weight"> | undefined => { const src = files[`./clips/${name}.mp4`]; return av1 && src ? { src, full: full(name), weight: weight(name) } : undefined; };
const flight = (name: string): Clip | undefined => { const wound = light(`${name}.ivf`); return av1 && winds && wound ? { src: name, wound, full: full(`${name}.ivf`), weight: weight(`${name}.ivf`) } : undefined; };
const moving = (name: string, still: string, more: Omit<Clip, "src">): Clip => { const clip = film(name); return clip ? { ...clip, ...more } : { src: still }; };

const done = timing.lit[4] + 1, ladder = [["87th", "v48–v50"], ["54th", "v61"], ["68th", "v92"], ["63rd", "v106"], ["41st", "v112"]];
export const rests: Record<string, Rest> = {
  home: { still: homeStill, clip: moving("home", homeStill, { loop: 1 }), words: "dark", mist: [.94, .885, .86], keep: [.56, .5], perform: 4, labels: [], view: timing.view[0] },
  beacons: {
    ember: true, view: timing.view.at(-1),
    still: beaconsStill, clip: moving("beacons", beaconsStill, { from: .3, loop: .7 }), words: "light", mist: [.17, .05, .065], keep: [.6, .5], perform: 3,
    labels: ladder.map(([text, note], i) => ({ text, note, strong: i === 4, from: (timing.lit[i] - timing.land) / (done - timing.land), at: timing.pins[i] as [number, number] })),
  },
};
type Marks = Record<string, number[][]>;
type Timing = Pick<Flight, "land" | "step" | "page" | "view" | "seconds" | "turn">;
const notes = import.meta.glob<unknown>("./clips/*.json", { eager: true, import: "default" });

/** A stop filmed in one place and at rest. Blender writes down where its framed pictures, strips and names are. Without a loop it is one still picture. */
function place(shore: string, look: Pick<Rest, "words" | "mist"> & Partial<Rest>): Rest | undefined {
  const still = files[`./clips/${shore}.webp`], loop = film(shore), near = files[`./clips/${shore}-near.webp`], marks = notes[`./clips/${shore}.json`] as Marks | undefined;
  if (!still || !marks) return;
  // A name that starts with "free" is room kept for something later, and nothing to press yet.
  const all = Object.entries(marks).filter(([n]) => n !== "camera" && !n.startsWith("free")), named = all.filter(([n]) => n.startsWith("tag "));
  return {
    ...(loop ? { still, clip: { ...loop, loop: 1, near } } : { clip: { src: still, near } }),
    keep: [.6, .5], perform: 2.5, view: marks.camera?.[0],
    labels: named.map(([n, [p]], i) => ({ text: n.slice(4), from: .15 + .6 * i / named.length, at: [p[0], p[1]], near: p[3] })),
    signs: all.filter(([n]) => !n.startsWith("tag ")).map(([n, p]) => ({ at: p.map(([x, y]) => [x, y]) as Quad, near: p.map(q => q[3] ?? 0), ...(n.startsWith("strip") ? { strip: +n.slice(5) } : { pic: n }) })),
    ...look,
  };
}
const places: Record<string, Pick<Rest, "words" | "mist"> & Partial<Rest>> = {
  scaffold: { words: "light", mist: [.07, .12, .24] },
  capital: { words: "dark", mist: [.95, .9, .87], veil: [.33, .22, .45] },
  terraces: { words: "light", mist: [.13, .08, .2], veil: [.33, 0, .5] },
  riders: { words: "light", mist: [.04, .08, .09], veil: [.33, 0, .47] },
  peaks: { words: "light", mist: [.04, .09, .14] },
  college: { words: "dark", mist: [.9, .94, .88], veil: [.52, .8] },
  about: { words: "dark", mist: [.97, .9, .9], veil: [.33, .55] },
};
for (const [shore, look] of Object.entries(places)) { const r = place(shore, look); if (r) rests[shore] = r; }

/** How long after a flight has come through into a place its name comes up there, and how long it stays before it goes. The clouds, the water and the sky take a moment to clear. */
const names: Record<string, [after: number, stays: number]> = { scaffold: [1, 4.35], capital: [1.3, 4.8], terraces: [1, 4.8], riders: [1.9, 4.8], peaks: [1, 4.8], college: [1.7, 4.8], about: [.4, 3.4] };
/** Keyed by the two stops they join. */
export const flights: Record<string, Flight> = {};
for (const path of Object.keys(notes)) {
  const name = path.slice(8, -5), t = notes[path] as Timing, clip = flight(name);
  if (clip && t.page) flights[name] = name === "home-beacons" ? { clip, land: timing.land, done, meets: 15.267, step: timing.step, page: timing.page, view: timing.view, dusk: [.44, .58], name: [6.4, 9.6] } : { clip, ...t, done: t.land + 2.5, meets: t.land };
  const f = flights[name], [a, b] = name.split("-").map(shore => rests[shore]), [after, stays] = names[name.split("-")[1]] ?? [];
  if (f?.turn && after && stays) f.name = [f.turn + after, f.turn + after + stays];
  if (f && a && b) f.menu = turns(name, f.land, s => { const i = Math.min(f.page.length - 1, s / f.step), k = Math.floor(i); return f.page[k] + ((f.page[k + 1] ?? f.page[k]) - f.page[k]) * (i - k); }, a, b);
}

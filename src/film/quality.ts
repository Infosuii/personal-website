import { parts as sizes } from "../../content/film.json" with { type: "json" };

/** The film comes in two copies. The full one is all but indistinguishable from the frames as they were drawn, and large. It's worth a loading screen. Only a slow line starts with a light one, until the full one is there. */
const best = import.meta.glob<string>("./full/*.[0-9]", { eager: true, query: "?url", import: "default" }), slim = import.meta.glob<string>("./clips/*.[0-9]", { eager: true, query: "?url", import: "default" });
const asked = new URLSearchParams(location.search).get("film"), here = /^(localhost|127\.|\[::1\])/.test(location.hostname);
/** Bytes a second, and how many are still to come. The last couple of seconds of loading count most, so neither the start of the next file nor something out of the cache says much. */
const span = 2000;
let pace = 0, flow = 0, time = 0, last = 0, busy = 0, due = 0;
export const loads = {
  start() { if (!busy++) { last = performance.now(); due = 0; } },
  expect(bytes: number) { due += bytes; },
  add(bytes: number) {
    const now = performance.now(), gone = now - last;
    last = now;
    time += gone;
    flow = flow * Math.exp(-gone / span) + bytes / span * 1e3;
    pace = flow / (1 - Math.exp(-Math.max(1, time) / span));
    due = Math.max(0, due - bytes);
  },
  stop() { busy--; },
  /** Seconds that so many bytes take to get here. */
  takes(bytes: number) { return bytes / pace; },
  /** Seconds until what is loading now is here. */
  get left() { return busy ? due / pace : 0; },
};

/** A 2560 by 1440 film at sixty frames a second is too much for some graphics cards. */
let smooth = false;
export const decided = navigator.mediaCapabilities?.decodingInfo({ type: "file", video: { contentType: 'video/mp4; codecs="av01.0.12M.10"', width: 2560, height: 1440, bitrate: 5e7, framerate: 60 } })
  .then(i => { smooth = i.supported && i.smooth; }, () => {});

/** Hosts take files up to 25 MB, so a large clip arrives in parts. With a gap between them it counts as missing. */
function whole(parts: Record<string, string>, name: string) {
  const found = Object.keys(parts).filter(p => p.split("/").at(-1)!.slice(0, -2) === name).sort();
  return found.length && found.every((p, i) => p.endsWith(`.${i}`)) ? found.map(p => parts[p]) : undefined;
}
export const full = (name: string) => whole(best, name), light = (name: string) => whole(slim, name);
/** How many bytes the full copy of a clip has. */
export const weight = (name: string) => Object.entries(sizes).reduce((sum, [part, { bytes }]) => part.slice(0, -2) === name ? sum + bytes : sum, 0) || Infinity;

/** Whether to load the full copy of a clip now, if it may take this many seconds to get here. A flight has up to 300 MB of it, and two of them are in memory at a time. */
export function wantsFull(bytes: number, patience: number) {
  if (asked === "light" || asked === "full") return asked === "full";
  if (!smooth) return false;
  const { connection, deviceMemory = 8 } = navigator as Navigator & { connection?: { saveData?: boolean }; deviceMemory?: number };
  return here || (!connection?.saveData && deviceMemory >= 8 && (pace > 2e7 || loads.takes(bytes) < patience));
}

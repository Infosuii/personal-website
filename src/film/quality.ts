import { parts as sizes } from "../../content/film.json" with { type: "json" };

/** The film comes in two copies. The full one is all but indistinguishable from the frames as they were drawn, and large. So most visitors see a light one first, until the full one is there. */
const best = import.meta.glob<string>("./full/*.[0-9]", { eager: true, query: "?url", import: "default" }), slim = import.meta.glob<string>("./clips/*.[0-9]", { eager: true, query: "?url", import: "default" });
const asked = new URLSearchParams(location.search).get("film"), here = /^(localhost|127\.|\[::1\])/.test(location.hostname);
/** Bytes a second, over everything that has been loading at the same time. */
let pace = 0, busy = 0, since = 0, got = 0;
export const loads = {
  start() { if (!busy++) { since = performance.now(); got = 0; } },
  add(bytes: number) { got += bytes; const ms = performance.now() - since; if (got > 2e6 && ms > 100) pace = got / ms * 1e3; },
  stop() { busy--; },
};

/** A 2560 by 1440 film at sixty frames a second is too much for some graphics cards. */
const smooth = navigator.mediaCapabilities?.decodingInfo({ type: "file", video: { contentType: 'video/mp4; codecs="av01.0.12M.10"', width: 2560, height: 1440, bitrate: 5e7, framerate: 60 } })
  .then(i => i.supported && i.smooth, () => false) ?? Promise.resolve(false);

/** Hosts take files up to 25 MB, so a large clip arrives in parts. With a gap between them it counts as missing. */
function whole(parts: Record<string, string>, name: string) {
  const found = Object.keys(parts).filter(p => p.split("/").at(-1)!.slice(0, -2) === name).sort();
  return found.length && found.every((p, i) => p.endsWith(`.${i}`)) ? found.map(p => parts[p]) : undefined;
}
export const full = (name: string) => whole(best, name), light = (name: string) => whole(slim, name);
/** How many bytes the full copy of a clip has. */
export const weight = (name: string) => Object.entries(sizes).reduce((sum, [part, { bytes }]) => part.slice(0, -2) === name ? sum + bytes : sum, 0) || Infinity;

/** Whether to load the full copy of a clip now, if it may take this many seconds to get here. A flight has up to 300 MB of it, and two of them are in memory at a time. */
export async function wantsFull(bytes: number, patience: number) {
  if (asked === "light" || asked === "full") return asked === "full";
  if (!await smooth) return false;
  const { connection, deviceMemory = 8 } = navigator as Navigator & { connection?: { saveData?: boolean }; deviceMemory?: number };
  return here || (!connection?.saveData && deviceMemory >= 8 && (pace > 2e7 || bytes / pace < patience));
}

/** The film comes in two copies. The full one is all but indistinguishable from the frames as they were drawn, and large, so it's for fast lines. Everyone else gets a light one. */
const parts = import.meta.glob<string>("./full/*.[0-9]", { eager: true, query: "?url", import: "default" });
const asked = new URLSearchParams(location.search).get("film"), here = /^(localhost|127\.|\[::1\])/.test(location.hostname);
/** Bytes a second, from what has been loaded so far. */
let pace = 0;
export function timed(bytes: number, ms: number) { if (bytes > 3e5 && ms > 0) pace = Math.max(pace * .6, bytes / ms * 1e3); }

/** A 2560 by 1440 film at sixty frames a second is too much for some graphics cards. */
const smooth = navigator.mediaCapabilities?.decodingInfo({ type: "file", video: { contentType: 'video/mp4; codecs="av01.0.12M.10"', width: 2560, height: 1440, bitrate: 5e7, framerate: 60 } })
  .then(i => i.supported && i.smooth, () => false) ?? Promise.resolve(false);

/** Hosts take files up to 25 MB, so a full clip arrives in parts. With a gap between them it counts as missing. */
export function full(name: string) {
  const found = Object.keys(parts).filter(p => p.slice(7, -2) === name).sort();
  return found.every((p, i) => p.endsWith(`.${i}`)) ? found.map(p => parts[p]) : [];
}

/** Whether to load the full copy. A stop needs about 150 MB of it, and somebody reads for ten seconds or more. */
export async function wantsFull() {
  if (asked === "light" || asked === "full") return asked === "full";
  if (!await smooth) return false;
  const line = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection;
  return here || (!line?.saveData && pace > 12e6);
}

/** Loads and unpacks a flight away from the page, a group of frames at a time. Every group starts with a whole picture, so any of them can be asked for. */
const page = globalThis as unknown as { postMessage(m: unknown, over?: Transferable[]): void; onmessage: ((e: MessageEvent<Order>) => void) | null };
export type Order = { film: string[] } | { groups: number[] } | { spare: ArrayBuffer };
/** Three planes of numbers, as the decoder left them, for browsers that are slow to turn them into a picture themselves. */
export type Planes = { data: ArrayBuffer; deep: boolean };
export type News = { film: typeof about } | { got: number; bytes: number } | { at: number; picture: VideoFrame | Planes } | { group: number } | { error: string };
const tell = (news: News, over?: Transferable[]) => page.postMessage(news, over);

/** How many frames there are, how many make up a group, their size, and how many go by in a second. */
const about = { count: 0, group: 0, width: 0, height: 0, rate: 60 };
const frames: Uint8Array<ArrayBuffer>[] = [], spares: ArrayBuffer[] = [];
let decoder: VideoDecoder | undefined, config: VideoDecoderConfig, queue: number[] = [], doing = -1, tidy = 0;

/** The film arrives in pieces of any size: a short head, and then every frame with its length before it (IVF). */
let want = new Uint8Array(32), filled = 0, next: "head" | "size" | "frame" = "head";
function read(piece: Uint8Array) {
  for (let at = 0; at < piece.length;) {
    const n = Math.min(want.length - filled, piece.length - at);
    want.set(piece.subarray(at, at + n), filled);
    at += n;
    if ((filled += n) < want.length) return;
    const v = new DataView(want.buffer);
    filled = 0;
    if (next === "size") { want = new Uint8Array(v.getUint32(0, true)); next = "frame"; continue; }
    if (next === "frame") frames.push(want);
    else {
      if (v.getUint32(0) !== 0x444b4946) throw new Error("This is no film");
      Object.assign(about, { width: v.getUint16(12, true), height: v.getUint16(14, true), rate: v.getUint32(16, true) / v.getUint32(20, true), count: v.getUint32(24, true) });
    }
    want = new Uint8Array(12);
    next = "size";
  }
}

async function open() {
  // A frame that starts a group brings the description of the film with it, right after the marker that starts every frame.
  const second = frames.findIndex((f, i) => i > 0 && f[0] === 0x12 && f[2] === 0x0a);
  if (second < 0) return;
  about.group = second;
  config = { codec: about.width > 1920 ? "av01.0.12M.10" : "av01.0.09M.10", codedWidth: about.width, codedHeight: about.height };
  if (!(await VideoDecoder.isConfigSupported(config)).supported) throw new Error("This browser can't unpack the film");
  start();
  tell({ film: about });
}
function start() {
  // Whatever goes wrong comes out where the frames are waited for.
  decoder = new VideoDecoder({ output: hand, error: () => {} });
  decoder.configure(config);
}

/** Passes a frame on to the page: as it is, or as its three planes if the browser would take too long to draw it. */
function hand(f: VideoFrame) {
  const at = f.timestamp / 1000, { width, height } = about;
  if (!f.format?.startsWith("I420")) return tell({ at, picture: f }, [f]);
  const deep = f.format.includes("P1"), size = deep ? 2 : 1, y = width * height * size, spare = spares.pop(), data = spare?.byteLength === y * 1.5 ? spare : new ArrayBuffer(y * 1.5);
  f.copyTo(data, { layout: [{ offset: 0, stride: width * size }, { offset: y, stride: width * size / 2 }, { offset: y * 1.25, stride: width * size / 2 }] })
    .then(() => { f.close(); tell({ at, picture: { data, deep } }, [data]); }, e => { f.close(); tell({ error: String(e) }); });
}

async function load(parts: string[]) {
  let bytes = 0, told = 0;
  const report = () => { tell({ got: frames.length, bytes }); told = frames.length; bytes = 0; void unwind(); };
  for (const url of parts) {
    const answer = await fetch(url);
    if (!answer.ok || !answer.body) throw new Error(`Could not load ${url}: ${answer.status}`);
    for (const pieces = answer.body.getReader(); ;) {
      const { done, value } = await pieces.read();
      if (done) break;
      read(value);
      bytes += value.length;
      if (!about.group) await open();
      if (about.group && frames.length >= told + 8) report();
    }
  }
  if (!about.group || frames.length < about.count) throw new Error("The film did not arrive whole");
  report();
}

/** Unpacks what was asked for, first things first. What has not arrived yet has to wait until it has. */
async function unwind() {
  if (doing >= 0 || !decoder) return;
  const end = (g: number) => Math.min((g + 1) * about.group, about.count);
  while ((doing = queue.find(g => frames.length >= end(g)) ?? -1) >= 0) {
    const g = doing;
    queue = queue.filter(x => x !== g);
    try {
      for (let i = g * about.group; i < end(g); i++) decoder.decode(new EncodedVideoChunk({ type: i % about.group ? "delta" : "key", timestamp: i * 1000, data: frames[i] }));
      await decoder.flush();
      tell({ group: g });
    } catch (error) {
      // A graphics card can give up on a film. Then the processor takes over.
      if (config.hardwareAcceleration) throw error;
      config.hardwareAcceleration = "prefer-software";
      start();
      queue.unshift(g);
    }
  }
}

const failed = (e: unknown) => tell({ error: String(e) });
page.onmessage = ({ data }) => {
  if ("film" in data) load(data.film).catch(failed);
  else if ("spare" in data) {
    // Used again for the next frames, but not kept while nothing moves: each is 11 MB.
    if (spares.length < 16) spares.push(data.spare);
    clearTimeout(tidy);
    tidy = setTimeout(() => { spares.length = 0; }, 1000) as unknown as number;
  }
  else { queue = data.groups.filter(g => g !== doing); unwind().catch(failed); }
};

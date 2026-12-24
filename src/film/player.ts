import * as T from "three";
import { clamp } from "../island/globals";
import { Pieces } from "./pieces";
import { loads } from "./quality";
import type { Clip } from "./reels";
import { Spool } from "./spool";

/** Whether the browser plays no film at all without being asked, as Safari in low power mode may decide. */
let refused = false;

/** One picture that can be on screen: a still, a video with its own playhead, or a flight that follows the scrolling. */
export class Layer {
  readonly texture: T.Texture;
  readonly video?: HTMLVideoElement;
  readonly spool?: Spool;
  private broken = false;
  /** Whether this is the full copy. */
  fine = false;
  /** A second copy of a loop, so its start can fade in over its end. */
  twin?: Layer;
  /** Done once all of the film is here, if it could be opened before that. */
  whole?: Promise<unknown>;
  /** How close everything in a still picture is. */
  readonly near?: T.Texture;
  constructor(readonly clip: Clip, private readonly source: HTMLVideoElement | ImageBitmap | Spool, near?: ImageBitmap, private readonly closed: () => void = () => {}) {
    if (source instanceof Spool) { this.spool = source; this.whole = source.whole; this.texture = source.texture; return; }
    if (source instanceof HTMLVideoElement) {
      this.video = source;
      this.texture = new T.VideoTexture(source);
      // A paused video hands over its first frame only when asked, and again after each seek.
      source.addEventListener("seeked", () => { this.texture.needsUpdate = true; });
    } else {
      this.texture = new T.Texture(source as unknown as HTMLImageElement);
      // An ImageBitmap ignores the flip, so it arrives already turned over.
      this.texture.flipY = false;
    }
    this.texture.colorSpace = T.NoColorSpace;
    this.texture.minFilter = this.texture.magFilter = T.LinearFilter;
    // A still is drawn larger than most windows, so it needs smaller copies of itself to stay clean.
    const still = !this.video && !!near;
    this.texture.generateMipmaps = still;
    if (still) this.texture.minFilter = T.LinearMipmapLinearFilter;
    if (near) {
      this.near = new T.Texture(near as unknown as HTMLImageElement);
      this.near.flipY = this.near.generateMipmaps = false;
      this.near.minFilter = this.near.magFilter = T.LinearFilter;
      this.near.needsUpdate = true;
    }
    this.texture.needsUpdate = true;
  }
  /** It won't play, so a still or a page turn has to stand in for it. */
  get failed() { return this.spool ? this.spool.failed : refused || this.broken; }
  /** Seconds into the film. */
  get time() { return this.spool?.time ?? this.video?.currentTime ?? 0; }
  fail(error: DOMException) {
    if (error.name === "NotAllowedError") refused ||= !document.hidden;
    else if (error.name !== "AbortError") this.broken = true;
  }
  rewind() {
    const v = this.video, start = this.clip.from ?? 0;
    if (!v) return;
    v.pause();
    v.playbackRate = 1;
    if (Math.abs(v.currentTime - start) > .001) v.currentTime = start;
  }
  dispose() {
    const v = this.video;
    if (this.spool) { this.spool.dispose(); return; }
    if (v) { v.pause(); v.removeAttribute("src"); v.load(); } else (this.source as ImageBitmap).close();
    this.texture.dispose();
    this.near?.dispose();
    this.closed();
  }
}

/** Fetches a clip whole, so a seek or a replay never waits on the network. A large one comes in parts, and is no use if one of them is missing. */
export async function fetched(src: string | string[], progress: (n: number) => void = () => {}, stop = new AbortController()) {
  const all = [src].flat(), done = all.map(() => 0);
  let type = "video/mp4";
  loads.start();
  const pieces = await Promise.all(all.map(async (url, i) => {
    const answer = await fetch(url, { signal: stop.signal });
    if (!answer.ok || !answer.body) throw new Error(`Could not load ${url}: ${answer.status}`);
    const size = Number(answer.headers.get("content-length")) || 24e6, got: BlobPart[] = [], reader = answer.body.getReader();
    loads.expect(size);
    // A part of a clip has no type of its own.
    const says = answer.headers.get("content-type") ?? "";
    if (/^(image|video)\//.test(says)) type = says;
    for (let n = 0; ;) {
      const { done: end, value } = await reader.read();
      if (end) break;
      got.push(value as Uint8Array<ArrayBuffer>);
      loads.add(value.length);
      done[i] = Math.min(1, (n += value.length) / size);
      progress(done.reduce((x, y) => x + y) / all.length);
    }
    return got;
  })).catch(error => { stop.abort(); throw error; }).finally(() => loads.stop());
  progress(1);
  return new Blob(pieces.flat(), { type });
}

const ready = (v: HTMLVideoElement) => new Promise<void>((yes, no) => {
  const check = () => { if (v.readyState >= 2 && !v.seeking) yes(); };
  for (const e of ["loadeddata", "canplay", "seeked"]) v.addEventListener(e, check);
  v.addEventListener("error", () => no(new Error(v.error?.message || "The film would not play")), { once: true });
  check();
});

const screen = (url: string, from?: number) => {
  const v = document.createElement("video");
  v.muted = v.playsInline = true;
  v.preload = "auto";
  v.src = url;
  if (from) v.currentTime = from;
  return v;
};
const picture = (b: Blob) => createImageBitmap(b, { imageOrientation: "flipY" }), depth = async (clip: Clip) => clip.near ? picture(await fetched(clip.near)) : undefined;

const kind = 'video/mp4; codecs="av01.0.12M.10"';
/** Whether this browser plays a film that is still arriving. */
export const early = typeof MediaSource !== "undefined" && MediaSource.isTypeSupported(kind);
/** How much of a loop's length its rest may take to arrive, once it plays. Lines are not steady. */
const steady = .85;

/** Opens the full copy of a loop as soon as it will play to its end without a stop, and hands over the whole film later. Gives up if that would take longer than somebody has patience for. */
export async function hurried(clip: Clip, patience: number, stop: AbortController, progress: (n: number) => void = () => {}) {
  const media = new MediaSource(), url = URL.createObjectURL(media), v = screen(url, clip.from), pieces = new Pieces(), from = clip.from ?? 0, all: BlobPart[] = [], begun = performance.now();
  loads.start();
  loads.expect(clip.weight!);
  let here = 0, open = false, fed: Promise<unknown> = new Promise(yes => media.addEventListener("sourceopen", yes, { once: true })), sink: SourceBuffer;
  const feed = (piece?: Uint8Array<ArrayBuffer>) => fed = fed.then(() => new Promise<void>((yes, no) => {
    if (media.readyState !== "open") return yes();
    if (!piece) { media.endOfStream(); return yes(); }
    sink ??= media.addSourceBuffer(kind);
    sink.onupdateend = () => yes();
    sink.onerror = () => no(new Error("The film would not play while it was arriving"));
    sink.appendBuffer(piece);
  }));
  const near = depth(clip);
  return new Promise<{ first: Layer; whole: Promise<Blob> }>((yes, no) => {
    const whole = (async () => {
      for (const part of clip.full!) {
        const answer = await fetch(part, { signal: stop.signal });
        if (!answer.ok || !answer.body) throw new Error(`Could not load ${part}: ${answer.status}`);
        for (const reader = answer.body.getReader(); ;) {
          const { done, value } = await reader.read();
          if (done) break;
          all.push(value as Uint8Array<ArrayBuffer>);
          here += value.length;
          loads.add(value.length);
          for (const piece of pieces.add(value as Uint8Array<ArrayBuffer>)) feed(piece).catch(no);
          if (open || !pieces.seconds) continue;
          const gone = (performance.now() - begun) / 1e3, wait = Math.max(0, loads.takes(clip.weight! - here) - (pieces.seconds - from) * steady), ahead = Math.min(1, pieces.ready / (from + 1));
          if (wait > patience && here > 3e6 && gone > 1) throw new Error("It would take too long");
          progress(Math.min(ahead, gone / (gone + wait)));
          if (ahead < 1 || wait > 0) continue;
          open = true;
          fed.then(() => ready(v)).then(async () => yes({ first: new Layer(clip, v, await near, () => { URL.revokeObjectURL(url); void near.then(n => n?.close()); }), whole })).catch(no);
        }
      }
      feed().catch(no);
      return new Blob(all, { type: "video/mp4" });
    })().finally(() => loads.stop());
    whole.catch(no);
  }).catch(error => { stop.abort(); v.removeAttribute("src"); v.load(); URL.revokeObjectURL(url); throw error; });
}

export async function layer(clip: Clip, blob: Blob): Promise<Layer> {
  const near = await depth(clip);
  if (blob.type.startsWith("image/")) return new Layer(clip, await picture(blob), near, () => near?.close());
  // The clip stays in memory for as long as its address does.
  let users = 0;
  const url = URL.createObjectURL(blob), closed = () => { if (--users <= 0) { URL.revokeObjectURL(url); near?.close(); } }, open = async () => {
    const v = screen(url, clip.from);
    users++;
    try { await ready(v); } catch (error) { v.removeAttribute("src"); v.load(); closed(); throw error; }
    return new Layer(clip, v, near, closed);
  };
  const first = await open();
  if (clip.loop) try { first.twin = await open(); first.twin.twin = first; } catch (error) { first.dispose(); throw error; }
  return first;
}

/** Shows one layer at a time and dissolves between them. A loop is two copies of a clip handing over to each other. */
export class Player {
  top?: Layer;
  under?: Layer;
  private fade = 1;
  private rate = 1;
  private idle = 0;

  show(next: Layer, seconds: number) {
    if (next === this.top || (next.twin && next.twin === this.top && seconds <= 0)) return;
    if (this.under !== this.top && this.under !== next) this.under?.rewind();
    this.under = this.top ?? next;
    this.top = next;
    this.fade = seconds > 0 && this.under !== next ? 0 : 1;
    this.rate = 1 / Math.max(.01, seconds);
    if (this.fade === 1) this.settle();
  }
  private settle() { if (this.under !== this.top) this.under?.rewind(); this.under = this.top; }

  update(dt: number, still: boolean) {
    if (this.fade < 1) { this.fade = Math.min(1, this.fade + dt * this.rate); if (this.fade === 1) this.settle(); }
    const v = this.top?.video, { loop } = this.top?.clip ?? {}, twin = this.top?.twin;
    if (v && loop && twin && this.fade === 1 && v.duration - v.currentTime < loop) this.show(twin, loop - .05);
    for (const l of new Set([this.top, this.under])) {
      if (!l?.video || l.video.ended) continue;
      if (still && !l.video.paused) l.video.pause();
      else if (!still && l.video.paused && !l.failed) void l.video.play().catch(error => l.fail(error));
    }
    // Nothing decodes while the page has stopped asking for frames.
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => this.pause(), 400);
  }
  pause() { this.top?.video?.pause(); this.under?.video?.pause(); }
  get mix() { const x = clamp(this.fade); return x * x * (3 - 2 * x); }
  dispose() { clearTimeout(this.idle); this.pause(); }
}

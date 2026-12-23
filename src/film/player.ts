import * as T from "three";
import { clamp } from "../island/globals";
import type { Clip } from "./reels";

/** One picture that can be on screen: a still, or a video with its own playhead. */
export class Layer {
  readonly texture: T.Texture;
  readonly video?: HTMLVideoElement;
  /** A second copy of a loop, so its start can fade in over its end. */
  twin?: Layer;
  /** How close everything in a still picture is. */
  readonly near?: T.Texture;
  constructor(readonly clip: Clip, source: HTMLVideoElement | ImageBitmap, near?: ImageBitmap) {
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
  rewind() {
    const v = this.video, start = this.clip.from ?? 0;
    if (!v) return;
    v.pause();
    v.playbackRate = 1;
    if (Math.abs(v.currentTime - start) > .001) v.currentTime = start;
  }
  dispose() {
    const v = this.video;
    if (v) { v.pause(); v.removeAttribute("src"); v.load(); }
    this.texture.dispose();
    this.near?.dispose();
  }
}

/** Fetches a clip whole, so a seek or a replay never waits on the network. */
export async function fetched(src: string, progress: (n: number) => void = () => {}) {
  const answer = await fetch(src);
  if (!answer.ok || !answer.body) throw new Error(`Could not load ${src}: ${answer.status}`);
  const size = Number(answer.headers.get("content-length")) || 24e6, parts: BlobPart[] = [], reader = answer.body.getReader();
  for (let got = 0; ;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value as Uint8Array<ArrayBuffer>);
    got += value.length;
    progress(Math.min(1, got / size));
  }
  progress(1);
  return new Blob(parts, { type: answer.headers.get("content-type") ?? "video/mp4" });
}

const ready = (v: HTMLVideoElement) => new Promise<void>((yes, no) => {
  const check = () => { if (v.readyState >= 2 && !v.seeking) yes(); };
  for (const e of ["loadeddata", "canplay", "seeked"]) v.addEventListener(e, check);
  v.addEventListener("error", () => no(new Error(v.error?.message || "The film would not play")), { once: true });
  check();
});

export async function layer(clip: Clip, blob: Blob): Promise<Layer> {
  const picture = (b: Blob) => createImageBitmap(b, { imageOrientation: "flipY" }), near = clip.near ? await picture(await fetched(clip.near)) : undefined;
  if (blob.type.startsWith("image/")) return new Layer(clip, await picture(blob), near);
  const url = URL.createObjectURL(blob), open = async () => {
    const v = document.createElement("video");
    v.muted = v.playsInline = true;
    v.preload = "auto";
    v.src = url;
    if (clip.from) v.currentTime = clip.from;
    await ready(v);
    return new Layer(clip, v, near);
  };
  const first = await open();
  if (clip.loop) { first.twin = await open(); first.twin.twin = first; }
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
      else if (!still && l.video.paused) void l.video.play().catch(() => {});
    }
    // Nothing decodes while the page has stopped asking for frames.
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => this.pause(), 400);
  }
  pause() { this.top?.video?.pause(); this.under?.video?.pause(); }
  get mix() { const x = clamp(this.fade); return x * x * (3 - 2 * x); }
  dispose() { clearTimeout(this.idle); this.pause(); }
}

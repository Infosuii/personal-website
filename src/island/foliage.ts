import * as T from "three";
import { flat, Pass } from "./globals";

/** Four variants per sheet, one sheet per layer. A layer stays empty until a place asks for it. */
export class Sheets<K extends string> {
  readonly texture: T.Texture;
  private readonly target: T.WebGLArrayRenderTarget;
  private readonly asked = new Map<K, Promise<void>>();
  private readonly pass = new Pass({
    uniforms: { uMap: { value: null }, uCutout: { value: false } },
    // Filter cutouts in premultiplied space so transparent black can't darken the finer mips.
    fragmentShader: `
      varying vec2 vUv;
      uniform sampler2D uMap;
      uniform bool uCutout;
      void main(){
        vec4 t=texture2D(uMap,vUv);
        gl_FragColor=uCutout?vec4(t.rgb*t.a,t.a):t;
      }`,
  });

  constructor(private readonly renderer: T.WebGLRenderer, private readonly folder: "stems" | "leaves" | "bits", private readonly kinds: readonly K[], width: number, height: number) {
    this.target = new T.WebGLArrayRenderTarget(width, height, kinds.length, {
      depthBuffer: false, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, anisotropy: 4, wrapS: T.ClampToEdgeWrapping, wrapT: T.ClampToEdgeWrapping,
    });
    this.texture = this.target.texture;
    this.pass.uniforms.uCutout.value = folder !== "bits";
  }
  private url(kind: K) {
    if (this.folder === "stems") return new URL(`./files/stems/${kind}.webp`, import.meta.url).href;
    if (this.folder === "leaves") return new URL(`./files/leaves/${kind}.webp`, import.meta.url).href;
    return new URL(`./files/bits/${kind}.webp`, import.meta.url).href;
  }
  layer(kind: K) { return this.kinds.indexOf(kind); }
  need(kind: K) {
    let ready = this.asked.get(kind);
    if (!ready) this.asked.set(kind, ready = new T.TextureLoader().loadAsync(this.url(kind)).then(source => {
      source.generateMipmaps = false;
      source.minFilter = T.LinearFilter;
      this.pass.uniforms.uMap.value = source;
      this.renderer.setRenderTarget(this.target, this.layer(kind));
      this.renderer.render(this.pass.scene, flat);
      this.renderer.setRenderTarget(null);
      source.dispose();
    }));
    return ready;
  }
  dispose() { this.target.dispose(); this.pass.material.dispose(); }
}

export const stemKinds = ["susuki", "lily", "iris", "daisy"] as const;
export const leafKinds = ["maple", "ginkgo", "sakura", "pine", "bamboo", "cedar", "fern"] as const;
export const bitKinds = ["maple", "ginkgo", "petal", "paper"] as const;
export type Stem = typeof stemKinds[number];

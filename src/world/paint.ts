export type Painting = ImageBitmap | HTMLImageElement;

// Flip and decode off the render path. Feeding a large, undecoded WebP to
// texImage2D can hold up the very frame that first reveals the shore.
export async function readPainting(src: string, signal: AbortSignal): Promise<Painting> {
  if (typeof createImageBitmap !== "function") {
    const image = new Image();
    image.src = src;
    await image.decode();
    return image;
  }
  const response = await fetch(src, { signal });
  if (!response.ok) throw new Error(`Unable to load ${src}`);
  return createImageBitmap(await response.blob(), {
    imageOrientation: "flipY", premultiplyAlpha: "none", colorSpaceConversion: "none",
  });
}

export function closePainting(image: Painting | null) {
  if (image && "close" in image) image.close();
}

// Start the field textures in parallel with the Three.js module.
export function loadField(signal: AbortSignal, progress: (n: number) => void) {
  const valley = window.innerWidth > 1600 ? "scene/valley" : "scene/valley-sm";
  const paths = [valley, "world/fibers", "world/momiji", "world/susuki", "world/leaf"];
  let loaded = 0;
  return Promise.all(paths.map(async path => {
    const image = await readPainting(`/${path}.webp`, signal);
    progress(++loaded / (paths.length + 1));
    return image;
  }));
}

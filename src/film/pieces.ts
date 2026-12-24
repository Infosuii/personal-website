type Bytes = Uint8Array<ArrayBuffer>;
const numbers = (...all: number[]) => { const out = new Uint8Array(all.length * 4), v = new DataView(out.buffer); all.forEach((n, i) => v.setUint32(i * 4, n)); return out; };
const join = (...parts: Bytes[]) => { const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0)); let at = 0; for (const p of parts) { out.set(p, at); at += p.length; } return out; };
const head = (name: string, size: number) => join(numbers(8 + size), new TextEncoder().encode(name));
const box = (name: string, ...inside: Bytes[]) => { const all = join(...inside); return join(head(name, all.length), all); };
const view = (b: Bytes) => new DataView(b.buffer, b.byteOffset, b.length);
function* boxes(b: Bytes) {
  for (let at = 0; at + 8 <= b.length;) {
    const size = view(b).getUint32(at), name = String.fromCharCode(...b.subarray(at + 4, at + 8));
    yield { name, inside: b.subarray(at + 8, at + size), from: at + 8 };
    if (size < 8) throw new Error("This is no film");
    at += size;
  }
}

/** Frames in a piece: a fifth of a second. */
const many = 12;

/** Cuts a film into pieces that play while the rest is still arriving. Browsers want every such piece to say what it holds, which an ordinary MP4 says once, in a table at its start. It has to have one track, with frames of equal length. */
export class Pieces {
  /** How long the film is, and how much of it has been handed out, in seconds. Known once its table is here. */
  seconds = 0;
  ready = 0;
  private tail: Bytes[] = [];
  private held = 0;
  private sizes: number[] = [];
  private keys = new Set<number>();
  private track = 0;
  private every = 0;
  private next = 0;

  /** Takes in what has arrived, and returns what can be played now. */
  add(bytes: Bytes) {
    const out: Bytes[] = [];
    this.tail.push(bytes);
    this.held += bytes.length;
    if (!this.seconds) {
      const all = join(...this.tail), film = [...boxes(all)].find(b => b.name === "mdat");
      this.tail = [all];
      if (!film) return out;
      out.push(this.table(all.subarray(0, film.from - 8)));
      this.cut(film.from);
    }
    for (; this.next < this.sizes.length;) {
      const sizes = this.sizes.slice(this.next, this.next + many), size = sizes.reduce((a, b) => a + b);
      if (this.held < size) break;
      out.push(join(this.label(sizes, size), this.cut(size)));
      this.next += sizes.length;
      this.ready = this.seconds * this.next / this.sizes.length;
    }
    return out;
  }

  private cut(size: number) {
    const all = join(...this.tail);
    this.tail = [all.subarray(size)];
    this.held = all.length - size;
    return all.subarray(0, size);
  }

  /** Reads the table, and writes one that is empty and announces pieces instead. */
  private table(start: Bytes) {
    const found: Record<string, DataView> = {};
    const bare = ({ name, inside }: { name: string; inside: Bytes }): Bytes[] => {
      found[name] = view(inside);
      if (["moov", "trak", "mdia", "minf", "stbl"].includes(name)) {
        const kept = [...boxes(inside)].flatMap(bare);
        if (name === "moov") kept.push(box("mvex", box("trex", numbers(0, this.track = found.tkhd.getUint32(12), 1, this.every = found.stts.getUint32(12), 0, 0x1010000))));
        return [box(name, ...kept)];
      }
      if (["stss", "edts", "free"].includes(name)) return [];
      return [box(name, ...name === "stsz" ? [numbers(0, 0, 0)] : ["stts", "stsc", "stco"].includes(name) ? [numbers(0, 0)] : [inside])];
    };
    const out = join(...[...boxes(start)].flatMap(bare)), { stsz, stss, stts, mdhd } = found;
    if (stts.getUint32(4) !== 1 || stsz.getUint32(4)) throw new Error("The frames of this film differ in length");
    this.sizes = Array.from({ length: stsz.getUint32(8) }, (_, i) => stsz.getUint32(12 + i * 4));
    this.keys = new Set(Array.from({ length: stss.getUint32(4) }, (_, i) => stss.getUint32(8 + i * 4) - 1));
    this.seconds = this.sizes.length * this.every / mdhd.getUint32(12);
    return out;
  }

  /** What a piece says about itself: when it starts, and for each frame how large it is and whether it stands alone. */
  private label(sizes: number[], size: number) {
    const { next, every, track, keys } = this, frames = sizes.flatMap((n, i) => [n, keys.has(next + i) ? 0x2000000 : 0x1010000]);
    const says = (from: number) => box("moof", box("mfhd", numbers(0, next + 1)), box("traf", box("tfhd", numbers(0x20000, track)), box("tfdt", numbers(0, next * every)), box("trun", numbers(0x601, sizes.length, from, ...frames))));
    return join(says(says(0).length + 8), head("mdat", size));
  }
}

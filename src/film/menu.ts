import skies from "./clips/skies.json" with { type: "json" };
import type { Rest } from "./reels";

type Look = Pick<Rest, "words" | "mist" | "veil">;
/** From this second on, the menu's words are light, or dark again. */
export type Turn = [from: number, light: boolean];

const EVERY = .25, PAPER = .9, INK = .01;
/** Light words bring some shade along, and the menu's mist is thickest at the very top. */
const SHADE = .49, THICK = .85;
/** What a change of colour costs, in seconds of words that are hard to read. */
const CHANGE = .5;

const linear = (v: number) => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
const bright = ([r, g, b]: readonly number[]) => .2126 * linear(r) + .7152 * linear(g) + .0722 * linear(b);
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const ease = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const contrast = (a: number, b: number) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05);

/** When the menu has to change colour on a flight so that it always reads against the sky it really has behind it. `place` is how far along the page is at a given second. */
export function turns(name: string, land: number, place: (second: number) => number, a: Look, b: Look): Turn[] | undefined {
  const sky = (skies as Record<string, number[][]>)[name], n = sky && Math.min(sky.length, Math.ceil(land / EVERY));
  if (!n) return;
  const hard = sky.slice(0, n).map((sides, i) => {
    const t = place(i * EVERY), mist = mix(bright(a.mist), bright(b.mist), ease(.45, .75, t)), thick = THICK * mix(a.veil?.[1] ?? 0, b.veil?.[1] ?? 0, ease(.4, .58, t));
    return [0, 1].map(light => sides.reduce((sum, l) => {
      const ground = mix(l, mist, thick), c = light ? contrast(PAPER, mix(ground, INK, SHADE)) : contrast(INK, ground);
      return sum + Math.max(0, Math.log(6 / c)) * EVERY;
    }, 0));
  });
  // The cheapest way from one stop's words to the other's, paying for every change.
  const first = a.words === "light" ? 1 : 0, last = b.words === "light" ? 1 : 0, came: number[][] = [];
  let sum = [0, 1].map(w => w === first ? hard[0][w] : Infinity);
  for (let i = 1; i < n; i++) {
    const from = [0, 1].map(w => sum[w] <= sum[1 - w] + CHANGE ? w : 1 - w);
    came.push(from);
    sum = from.map((v, w) => sum[v] + (v === w ? 0 : CHANGE) + hard[i][w]);
  }
  const way = [last];
  for (let i = came.length - 1; i >= 0; i--) way.unshift(came[i][way[0]]);
  return way.flatMap((w, i): Turn[] => i && w === way[i - 1] ? [] : [[i * EVERY, w === 1]]);
}

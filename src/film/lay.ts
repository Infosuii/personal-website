import { seen } from "./seen";

export type Quad = [x: number, y: number][];

/** Where something in the picture is on the page right now, in pixels. `near` says how close each corner is, from 0 to 1. */
export function corners({ at, near }: { at: Quad; near?: number[] }) {
  const { fit: { x, y, z, w }, lean } = seen;
  return at.map(([u, v], j) => { const n = near?.[j] ?? 0; return [(u + lean.x * n - z) / x * innerWidth, (1 - (1 - v + lean.y * n - w) / y) * innerHeight]; }) as Quad;
}

/** The CSS transform that lays a flat box of w by h over four points: top left, top right, bottom right, bottom left. */
export function lay(w: number, h: number, [p, q, r, s]: Quad) {
  const [ax, ay] = [q[0] - r[0], q[1] - r[1]], [bx, by] = [s[0] - r[0], s[1] - r[1]], [cx, cy] = [p[0] - q[0] + r[0] - s[0], p[1] - q[1] + r[1] - s[1]];
  const d = ax * by - bx * ay, g = (cx * by - bx * cy) / d, k = (ax * cy - cx * ay) / d;
  const m = [
    (q[0] - p[0] + g * q[0]) / w, (q[1] - p[1] + g * q[1]) / w, 0, g / w,
    (s[0] - p[0] + k * s[0]) / h, (s[1] - p[1] + k * s[1]) / h, 0, k / h,
    0, 0, 1, 0,
    p[0], p[1], 0, 1,
  ];
  return `matrix3d(${m.map(n => +n.toPrecision(7)).join()})`;
}

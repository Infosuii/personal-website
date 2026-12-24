import { useEffect, useRef } from "react";
import { Seal } from "./Seal";

/** An ensō brushed round as the island loads, while `draw` paints the first place beside it. When it closes, the seal comes down and the colour runs out from there. */
export function Loader({ progress, draw, onStamped, still }: { progress: { current: number }; draw: (part: number) => boolean; onStamped: (x: number, y: number) => void; still: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null), box = useRef<HTMLDivElement>(null), label = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const el = canvas.current!, g = el.getContext("2d")!, size = el.width = el.height = 720, c = size / 2;
    let seed = 7, drawn = 0, shown = 0, since = -1, frame = 0, timer = 0, last = performance.now();
    const rand = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    // Each bristle keeps its own ink, wobble and habit of running dry.
    const hairs = Array.from({ length: 74 }, (_, i) => ({ r: (i / 73 - .5) * 2, ink: .35 + .65 * rand(), dry: rand(), a: rand() * 6.28, b: rand() * 6.28, w: .8 + 1.9 * rand() }));
    const steps = 900, from = -1.95, sweep = 5.95;
    g.lineCap = "round";
    const stroke = (k: number) => {
      const t = k / steps, a = from + t * sweep, b = a + sweep / steps * 1.6;
      const press = Math.min(1, t * 14) * (1 - .42 * t) * (t > .94 ? (1 - t) / .06 : 1), wide = 46 * press;
      const ox = c + 5 * Math.sin(a * 1.3), oy = c + 6 * Math.cos(a * .9 + .6), radius = 236 + 7 * Math.sin(a * 2 + .4) - 10 * t;
      for (const h of hairs) {
        const thirst = Math.sin(a * 9 + h.a) * .5 + Math.sin(a * 23 + h.b) * .3;
        if (h.dry < (t - .3) * .8 + thirst * .22) continue;
        const r = radius + h.r * wide * (.92 + .08 * Math.sin(a * 5 + h.b)) + Math.sin(a * 3 + h.a) * 2.2;
        g.strokeStyle = `rgba(23,26,24,${.5 * h.ink})`;
        g.lineWidth = h.w * (.5 + .5 * press);
        g.beginPath();
        g.moveTo(ox + Math.cos(a) * r, oy + Math.sin(a) * r);
        g.lineTo(ox + Math.cos(b) * r, oy + Math.sin(b) * r);
        g.stroke();
      }
    };
    const tick = (now: number) => {
      const dt = Math.min(.05, (now - last) / 1000);
      last = now;
      const goal = progress.current;
      shown = still ? goal : Math.min(goal, shown + Math.max(.02, (goal - shown) * 3.2) * dt + (goal >= 1 ? dt * .55 : 0));
      for (; drawn < shown * steps; drawn++) stroke(drawn);
      // The drawing starts whenever its picture gets here, and is done when the ensō is.
      const part = since < 0 ? 0 : still ? 1 : Math.min(1, (shown - since) / Math.max(.01, .96 - since));
      if (draw(part) && since < 0) { since = shown; box.current!.parentElement!.dataset.drawn = "true"; }
      const percent = String(Math.floor(shown * 100));
      if (label.current && label.current.textContent !== percent) {
        label.current.textContent = percent;
        box.current!.setAttribute("aria-valuenow", percent);
      }
      if (shown >= 1) {
        box.current!.dataset.stamped = "true";
        box.current!.setAttribute("aria-busy", "false");
        const { x, y, width, height } = box.current!.getBoundingClientRect();
        timer = window.setTimeout(() => onStamped((x + width / 2) / innerWidth, 1 - (y + height / 2) / innerHeight), still ? 0 : 490);
        return;
      }
      frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => { cancelAnimationFrame(frame); clearTimeout(timer); };
  }, [draw, onStamped, progress, still]);
  return (
    <div className="enso" ref={box} role="progressbar" aria-label="Loading" aria-busy="true" aria-valuenow={0}>
      <canvas ref={canvas} aria-hidden="true"/>
      <Seal/>
      <span ref={label} aria-hidden="true">0</span>
    </div>
  );
}

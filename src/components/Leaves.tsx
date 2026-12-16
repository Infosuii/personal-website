import { useEffect, useRef, type RefObject } from "react";

export type Gust = { x: number; y: number; at: number };

// Opening positions, size and fall distance. Keep most leaves in the lee of
// the tree, with just a few crossing the lens close to the viewer.
const flights = [
  [47, 24, 16, 12], [62, 16, 7, 21], [91, 51, 10, 27],
  [49, 46, 7, 22], [42, 49, 19, 27], [54, 36, 5, 12],
  [45, 55, 8, 30], [57, 56, 13, 29], [66, 49, 5, 8],
  [31, 57, 13, 20], [24, 64, 18, 16], [17, 70, 8, 13],
  [9, 54, 25, 21], [5, 36, 10, 6], [78, 69, 9, 19],
  [89, 61, 13, 17], [63, 76, 26, 14], [32, 89, 36, 26],
  [92, 81, 49, 16], [34, 19, 5, 17], [48, 29, 8, 24],
];

// This gust follows scroll progress, so reversing direction returns the
// leaves to the field. The page still uses normal browser anchor navigation.
export function Crossing() {
  return (
    <div className="crossing" aria-hidden="true">
      {flights.slice(0, 15).map(([, y, size], i) => (
        <i key={i} style={{
          left: `${52 + (i * 27) % 41}%`,
          top: `${49 + y * .59}%`,
          width: size + 7,
          rotate: `${i * 37}deg`,
        }} />
      ))}
    </div>
  );
}

type Props = {
  active: boolean;
  gust: RefObject<Gust>;
  onFrame: (elapsed: number, now: number, scroll: number) => void;
};

export function Leaves({ active, gust, onFrame }: Props) {
  const plane = useRef<HTMLDivElement>(null);
  const clock = useRef(0);
  useEffect(() => {
    if (!active) return;
    const root = plane.current!;
    const leaves = Array.from(root.children) as HTMLElement[];
    const lifted: { el: HTMLElement; x: number; y: number; time: number }[] = [];
    let last = performance.now();
    let lastLeaf = 0;
    let frame = 0;
    let scroll = 0;
    const height = () => { scroll = Math.min(1, window.scrollY / window.innerHeight); };
    height();
    window.addEventListener("scroll", height, { passive: true });

    function tick(now: number) {
      frame = requestAnimationFrame(tick);
      if (now - last < 1000 / 60 - 1) return;
      clock.current += Math.min(now - last, 60) / 1000;
      const elapsed = clock.current;
      last = now;
      onFrame(elapsed, now, scroll);

      for (const [i, el] of leaves.entries()) {
        const [x, y, size, fall] = flights[i];
        const p = (elapsed * (2.8 + size * .22) + 34 * scroll) % 116;
        const dx = x - p < -8 ? 116 - p : -p;
        const turn = elapsed * (1.65 + (i % 4) * .44) + 73 * i;
        const dy = -dx * fall / 100 + 2.5 * Math.sin(turn * .52) + Math.cos(turn * .4 + i);
        const clearance = Math.max((Math.abs(y + dy - 39) - 10) / 8, (x + dx - 39) / 8);
        el.style.opacity = String(Math.min(1, Math.max(.08, clearance)));
        el.style.transform = `translate3d(${dx}vw,${dy}svh,0) rotate(${turn * .57}rad) scaleY(${.74 + .41*Math.sin(turn)})`;
      }

      const air = gust.current;
      if (air.at - lastLeaf > 125 && now - air.at < 100 && air.y > .11) {
        const el = document.createElement("i");
        el.style.left = `${air.x * 100}%`;
        el.style.top = `${air.y * 100}%`;
        root.append(el);
        lifted.push({ el, x: 60 + Math.random() * 105, y: 24 + Math.random() * 52, time: now });
        lastLeaf = air.at;
      }
      for (let i = lifted.length - 1; i >= 0; i--) {
        const { el, x, y, time } = lifted[i];
        const t = (now - time) / 1440;
        if (t >= 1) {
          el.remove();
          lifted.splice(i, 1);
        } else {
          el.style.opacity = String(Math.sin(t * Math.PI));
          el.style.transform = `translate(${-x*t}px,${-y*Math.sin(t*3.6)}px) rotate(${t*7}rad) scaleY(${Math.cos(t*6)})`;
        }
      }
    }
    frame = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", height);
      for (const leaf of lifted) leaf.el.remove();
    };
  }, [active, gust, onFrame]);

  return (
    <div className="leaves" ref={plane}>
      {flights.map(([x, y, size], i) => (
        <i key={i} style={{
          left: `${x}%`, top: `${y}%`, width: `clamp(${size * .68}px,${size / 14}vw,${size * 1.45}px)`,
          transform: `rotate(${i * 61}deg)`, filter: size > 25 ? "blur(2px)" : undefined,
        }} />
      ))}
    </div>
  );
}

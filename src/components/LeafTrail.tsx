import { useEffect, useRef } from "react";

const spacing = 22;
const leaves = Array.from({length: 10}, (_, i) => <i key={i} />);

export function LeafTrail() {
  const trail = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const slots = trail.current!.children;
    let index = 0, carry = 0, x = 0, y = 0, last = -Infinity;

    // Sample distance along the stroke, not the mouse polling rate.
    function move(e: PointerEvent) {
      if (e.pointerType === "touch" || !e.isPrimary) return;
      const dx = e.clientX - x, dy = e.clientY - y;
      const distance = Math.hypot(dx, dy);
      if (e.timeStamp - last > 140 || distance > 200) {
        carry = 0;
      } else {
        for (let step = spacing - carry; step <= distance; step += spacing) {
          const leaf = slots[index++ % slots.length];
          const px = x + dx * step / distance - 6;
          const py = y + dy * step / distance - 6;
          const angle = index * 137;
          const size = .68 + (index % 4) * .13;
          const drift = 14 * Math.sin(index * 1.7) - 7;
          leaf.getAnimations().forEach(animation => animation.cancel());
          leaf.animate([
            {transform:`translate(${px}px,${py}px) rotate(${angle}deg) scale(${size})`, opacity:.92},
            {transform:`translate(${px+drift*.42}px,${py+5}px) rotate(${angle+44}deg) scale(${size*.8})`, opacity:.74, offset:.37},
            {transform:`translate(${px+drift}px,${py+26}px) rotate(${angle+118}deg) scale(.18)`, opacity:0},
          ], {duration: 520 + (index % 3) * 60});
        }
        carry = (carry + distance) % spacing;
      }
      x = e.clientX;
      y = e.clientY;
      last = e.timeStamp;
    }
    window.addEventListener("pointermove", move, {passive:true});
    return () => window.removeEventListener("pointermove", move);
  }, []);

  return <div ref={trail} aria-hidden="true" className="leaf-trail">{leaves}</div>;
}

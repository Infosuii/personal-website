import { type ReactNode } from "react";
import { useReducedMotionConfig } from "motion/react";

type Props = {
  layers: ReactNode[];
  label: string;
  enabled: boolean;
  onGust: (x: number, y: number) => void;
};

// The enclosing scene owns the pause control so that parallax, grass and leaves
// stop together. Updating the camera here never re-renders the React layers.
export function DepthTheatre({ layers, label, enabled, onGust }: Props) {
  const reduced = useReducedMotionConfig();
  const active = enabled && !reduced;
  function move(el: HTMLElement, x: number, y: number) {
    el.style.setProperty('--camera-x', `${(0.5 - x) * 18}px`);
    el.style.setProperty('--camera-y', `${(0.5 - y) * 10}px`);
  }

  if (!layers.length) return <p role="status">No layers to display.</p>;
  return (
      <div
        role="img"
        aria-label={label}
        tabIndex={active ? 0 : undefined}
        className="landscape"
        data-active={active}
        onPointerMove={(e) => {
          if (active) {
            const box = e.currentTarget.getBoundingClientRect();
            const x = (e.clientX - box.left) / box.width;
            const y = (e.clientY - box.top) / box.height;
            move(e.currentTarget, x, y);
            onGust(x, y);
          }
        }}
        onPointerLeave={e => move(e.currentTarget, .5, .5)}
        onBlur={e => move(e.currentTarget, .5, .5)}
        onKeyDown={(e) => {
          const keys: Record<string, [number, number]> = {
            ArrowLeft: [.14, .7],
            ArrowRight: [.86, .7],
            ArrowDown: [.5, .84],
            ArrowUp: [.5, .2],
            Home: [.5, .5],
          };
          if (active && keys[e.key]) {
            e.preventDefault();
            move(e.currentTarget, ...keys[e.key]);
            onGust(...keys[e.key]);
          }
        }}
      >
        {layers.map((layer, i) => {
          const depth = (i + 1) / layers.length;
          return (
            <div
              key={i}
              className="depth-plane"
              style={{ transform: active ? `translate3d(calc(var(--camera-x) * ${depth}), calc(var(--camera-y) * ${depth}), 0)` : "none" }}
            >
              {layer}
            </div>
          );
        })}
      </div>
  );
}

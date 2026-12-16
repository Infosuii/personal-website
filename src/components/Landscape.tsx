import { useCallback, useEffect, useRef, useState } from "react";
import { DepthTheatre } from "@/registry/motion/depth-theatre";
import { prepareField } from "./grass";
import { Leaves } from "./Leaves";

function Plate({ name, onError }: { name: string; onError?: () => void }) {
  const base = `/scene/${name}`;
  const sizes = name === "maple" ? "(max-aspect-ratio: 1/1) 87vw, 51vw"
    : name === "valley" ? "102vw" : "max(109vw, 116vh)";
  const width = name === "maple" ? 1800 : 2880;
  return (
    <img
      className={name === "valley" ? undefined : name}
      src={`${base}.webp`}
      srcSet={`${base}-sm.webp ${width * 2 / 3}w, ${base}.webp ${width}w`}
      sizes={sizes}
      onError={onError}
      alt=""
    />
  );
}

function Swifts() {
  return (
    <svg className="swifts" viewBox="0 0 158 67" fill="currentColor">
      <path d="M53 26q8-3 15 2 5-9 16-10-10 4-15 14-6-5-16-6Z"/>
      <path d="M13 17q7 .4 11 5 3-4 9-5-7 3-9 8-4-6-11-8Z"/>
      <path opacity=".74" d="M113 4q6 2 8 5 3-2 8-1-6 0-8 4-4-6-8-8ZM90 46q5 0 9 2 1-4 8-5-5 3-7 8-4-3-10-5Z"/>
      <path opacity=".67" d="M137 29q3-3 7-1 3-3 9-2-5 0-9 4-4-2-7-1ZM47 56q5 1 7 3 2-3 5-3-4 2-5 5z"/>
    </svg>
  );
}

export function Landscape({ enabled, visible }: { enabled: boolean; visible: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const renderer = useRef<ReturnType<typeof prepareField>>(undefined);
  const gust = useRef({ x: .74, y: .6, at: -2000 });
  const [failed, setFailed] = useState(false);
  const active = enabled && visible && !failed;

  useEffect(() => {
    if (!enabled || failed) return;
    const target = canvas.current!;
    const plates = Array.from(target.parentElement!.querySelectorAll("img"));
    let disposed = false;
    const lost = () => {
      target.removeAttribute("data-ready");
      renderer.current?.dispose();
      renderer.current = undefined;
    };
    target.addEventListener("webglcontextlost", lost);
    Promise.all(plates.map(img => img.decode())).then(() => {
      if (!disposed) renderer.current = prepareField(target, plates);
    }).catch(() => {
      if (!disposed) lost();
    });
    return () => {
      disposed = true;
      target.removeEventListener("webglcontextlost", lost);
      lost();
    };
  }, [enabled, failed]);

  const onFrame = useCallback((time: number, now: number, scroll: number) => {
    const field = renderer.current;
    if (!field) return;
    const { x, y, at } = gust.current;
    const age = (now - at) / 1000;
    const push = Math.exp(-age*2.65) + Math.sin(scroll * Math.PI) * .6;
    field.draw(time + scroll * 2.1, x - Math.min(age, .7) * .24, (y - .5) * 2, push);
    if (!canvas.current!.dataset.ready) canvas.current!.dataset.ready = "true";
  }, []);

  return (
    <DepthTheatre
      enabled={active}
      label={failed ? "Mountain landscape unavailable" : `A red maple above a field of silver grass.${active ? " Use the arrow keys to stir the wind." : ""}`}
      onGust={(x, y) => { gust.current = { x, y, at: performance.now() }; }}
      layers={[
        <div className="valley" key="valley">
          <Plate name="valley" onError={() => setFailed(true)} />
          <Swifts />
        </div>,
        <div className="hillside" key="hill">
          <Plate name="maple" onError={() => setFailed(true)} />
          <Plate name="bank" />
        </div>,
        <div className="meadow" key="meadow">
          <canvas ref={canvas} />
          <Plate name="field" />
          <Plate name="reeds" />
        </div>,
        <Leaves key="leaves" active={active} gust={gust} onFrame={onFrame} />,
      ]}
    />
  );
}

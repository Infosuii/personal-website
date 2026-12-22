import { useEffect, useRef, type MouseEvent } from "react";
import type { Project } from "../projects";
import { lay, type Quad } from "./lay";
import { rests } from "./reels";
import { seen } from "./seen";
import "./signs.css";

const span = (a: Quad[number], b: Quad[number]) => Math.hypot(a[0] - b[0], a[1] - b[1]);

/** The things in the picture you can press. A framed picture opens the gallery, and a paper strip carries the name of a project and leads to it. */
export default function Signs({ shore, shown, project, others, open, visit }: {
  shore: string; shown: boolean; project?: Project; others: Project[]; open: (slide: number) => void; visit: (e: MouseEvent, p: Project) => void;
}) {
  const box = useRef<HTMLDivElement>(null), signs = rests[shore].signs;
  useEffect(() => {
    if (!signs) return;
    let frame = 0, last = "";
    const place = () => {
      frame = requestAnimationFrame(place);
      const { fit: { x, y, z, w }, lean, strip } = seen, now = [x, y, z, w, lean.x, lean.y].map(n => n.toFixed(5)).join() + innerWidth + "x" + innerHeight + "s" + strip;
      if (now === last || !box.current) return;
      last = now;
      signs.forEach((s, i) => {
        const el = box.current!.children[i] as HTMLElement | undefined;
        if (!el) return;
        const [a, b, c, d] = s.at.map(([u, v], j) => {
          const n = s.near?.[j] ?? 0;
          return [(u + lean.x * n - z) / x * innerWidth, (1 - (1 - v + lean.y * n - w) / y) * innerHeight];
        }) as Quad;
        const wide = (span(a, b) + span(d, c)) / 2, tall = (span(a, d) + span(b, c)) / 2;
        el.style.width = `${wide.toFixed(1)}px`;
        el.style.height = `${tall.toFixed(1)}px`;
        el.style.transform = lay(wide, tall, [a, b, c, d]);
        el.dataset.lit = String(s.strip !== undefined && s.strip === strip);
      });
    };
    place();
    return () => cancelAnimationFrame(frame);
  }, [signs]);
  if (!signs) return null;
  return (
    <div className="signs" ref={box} data-shown={shown} inert={!shown}>
      {signs.map((s, i) => {
        const p = s.strip === undefined ? undefined : others[s.strip - 1], slide = project?.slides.findIndex(x => x.src.endsWith(`/${s.pic}.webp`)) ?? -1;
        // The list on the page already has these links, so only the pointer needs the strips.
        if (s.strip !== undefined) return p ? <a key={i} href={`#${p.id}`} tabIndex={-1} aria-hidden="true" onClick={e => visit(e, p)}><b>{p.title}</b></a> : <span key={i}/>;
        if (slide < 0) return <span key={i}/>;
        return <button key={i} type="button" aria-haspopup="dialog" aria-label={`Open picture: ${project!.slides[slide].caption}`} onClick={() => open(slide)}/>;
      })}
    </div>
  );
}

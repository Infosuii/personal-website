import { ArrowLeft, ArrowUpRight, Play } from "lucide-react";
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type CSSProperties, type MouseEvent, type ReactNode } from "react";
import type { Project } from "../projects";
import { about, Email } from "../site/about";
import { cvPath, linkedIn } from "../site/Mobile";
import { Blocks } from "../site/Notes";
import { corners, lay, type Quad } from "./lay";
import { rests } from "./reels";
import "./exhibit.css";

type Phase = "closed" | "opening" | "open" | "closing";
/** How much larger the scene gets while the camera leans in. */
const LEAN = .34;
const ease = (t: number) => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2;
const area = ([a, b, , d]: Quad) => Math.abs((b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1]));

type Slides = Project["slides"];
type View = {
  shore: string; shown: boolean;
  /** Told when it has opened, and when it begins to close. */
  settle: (open: boolean) => void;
  close: (e?: MouseEvent) => void;
  /** The picture someone pressed in the scene, if any. */
  first?: () => number | undefined;
  zoom?: (slide: number) => void;
};

/** Something up close. The camera leans in, the scene goes out of focus, and the words open in front of it. A picture that hangs in the scene comes off its board, and hangs itself up again on the way back. */
function Board({ id, back, slides, shore, shown, first, settle, close, zoom, children }: View & { id: string; back?: string; slides: Slides; children: ReactNode }) {
  const box = useRef<HTMLElement>(null), tale = useRef<HTMLDivElement>(null), at = useRef(0);
  const { signs, mist, still } = rests[shore];
  const sign = useCallback((src: string) => signs?.find(s => s.pic && src.endsWith(`/${s.pic}.webp`)), [signs]);
  /** The biggest of the pictures that hang in the scene comes first. It is fetched ahead, and the others once the view opens. */
  const lead = useMemo(() => {
    const size = (src: string) => { const s = sign(src); return s ? area(s.at) : 0; };
    return slides.reduce((best, s, i) => size(s.src) > size(slides[best].src) ? i : best, 0);
  }, [slides, sign]);
  const [phase, setPhase] = useState<Phase>("closed"), [now, setNow] = useState(lead), [clip, setClip] = useState(false), [all, setAll] = useState(false);

  useEffect(() => {
    if (shown === (phase === "open" || phase === "opening")) return;
    if (shown) { setAll(true); if (phase === "closed") setNow(first?.() ?? lead); } else settle(false);
    setClip(false);
    setPhase(shown ? "opening" : "closing");
  }, [shown, phase, lead, first, settle]);

  // Someone may leave for another stop while it is open.
  useEffect(() => () => { settle(false); const canvas = document.querySelector<HTMLElement>(".site > canvas"); if (canvas) canvas.style.transform = canvas.style.visibility = ""; }, [settle]);

  useLayoutEffect(() => {
    const el = box.current!, canvas = document.querySelector<HTMLElement>(".site > canvas");
    if (canvas) canvas.style.visibility = phase === "open" ? "hidden" : "";
    if (phase === "closed") { el.style.setProperty("--k", "0"); at.current = 0; if (canvas) canvas.style.transform = ""; return; }
    if (phase === "open") return;
    if (phase === "opening") tale.current!.scrollTop = 0;
    const pic = el.querySelector<HTMLElement>('[data-now="true"]'), s = sign(slides[now]?.src ?? "");
    if (pic) pic.style.transform = "none";
    // Where the picture hangs in the scene, and where it belongs on the page. One that hangs nowhere rises out of the middle.
    const r = pic?.getBoundingClientRect(), from = s ? corners(s) : undefined;
    const middle: Quad[number] = from ? [from.reduce((n, p) => n + p[0], 0) / 4, from.reduce((n, p) => n + p[1], 0) / 4] : [innerWidth * .6, innerHeight * .52];
    if (canvas) canvas.style.transformOrigin = `${middle[0]}px ${middle[1]}px`;
    const draw = (k: number) => {
      const e = ease(k), big = 1 + LEAN * e;
      el.style.setProperty("--k", String(Math.min(1, Math.max(0, (e - .12) / .8))));
      if (canvas) canvas.style.transform = `scale(${big})`;
      if (!pic || !r) return;
      if (from) {
        const to: Quad = [[r.left, r.top], [r.right, r.top], [r.right, r.bottom], [r.left, r.bottom]];
        const on = from.map(([x, y], i) => { const [u, v] = [middle[0] + (x - middle[0]) * big, middle[1] + (y - middle[1]) * big]; return [u + (to[i][0] - u) * e - r.left, v + (to[i][1] - v) * e - r.top]; }) as Quad;
        pic.style.transform = e >= 1 ? "" : lay(r.width, r.height, on);
        pic.style.opacity = e >= 1 ? "" : String(Math.min(1, e * 14));
      } else {
        pic.style.transform = e >= 1 ? "" : `translate(${(1 - e) * r.width * .02}px, ${(1 - e) * r.height * .16}px) scale(${.96 + .04 * e})`;
        pic.style.opacity = e >= 1 ? "" : String(Math.max(0, e * 1.6 - .6));
      }
    };
    const goal = phase === "opening" ? 1 : 0, land = () => { setPhase(goal ? "open" : "closed"); if (goal) settle(true); };
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { at.current = goal; draw(goal); return land(); }
    let frame = 0, last = performance.now();
    draw(at.current);
    const tick = (time: number) => {
      at.current = Math.min(1, Math.max(0, at.current + (goal ? 1 / 1.15 : -1 / .85) * Math.min(.05, (time - last) / 1000)));
      last = time;
      draw(at.current);
      if (at.current === goal) return land();
      frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [phase]); // eslint-disable-line react-hooks/exhaustive-deps

  const pick = useCallback((i: number) => { setClip(false); setNow((i + slides.length) % slides.length); }, [slides.length]);
  useEffect(() => { if (phase === "open") tale.current?.focus({ preventScroll: true }); }, [phase]);
  useEffect(() => {
    if (phase !== "open") return;
    const key = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).closest("video,dialog")) return;
      if (e.key === "ArrowRight") pick(now + 1);
      if (e.key === "ArrowLeft") pick(now - 1);
    };
    addEventListener("keydown", key);
    return () => removeEventListener("keydown", key);
  }, [phase, now, pick]);

  const { caption, video } = slides[now] ?? {};
  return (
    <article className="exhibit" ref={box} data-phase={phase} inert={!shown} aria-labelledby={`${id}-notes`} style={{ "--mist": mist.map(n => Math.round(n * 255)).join(" ") } as CSSProperties}>
      <div className="haze" aria-hidden="true">{all && still && <img src={still} alt="" draggable={false}/>}</div>
      <div className="tale" ref={tale} data-scroll tabIndex={-1}>
        <button type="button" className="plain" onClick={close}><ArrowLeft size={17} aria-hidden="true"/> Back{back && ` to ${back}`}</button>
        {children}
      </div>
      {slides.length > 0 && <div className="stage">
        <div className="plate">
          {slides.map((s, i) => (all || i === lead) && <img key={s.src} data-now={i === now && !clip} src={s.src} alt={i === now ? s.caption : ""} aria-hidden={i !== now} draggable={false} onClick={() => zoom?.(i)}/>)}
          {clip && video && <video key={video} src={video} autoPlay controls playsInline aria-label={caption}/>}
          {video && !clip && <button type="button" className="play" onClick={() => setClip(true)}><Play size={16} fill="currentColor" strokeWidth={0} aria-hidden="true"/> Play the clip</button>}
        </div>
        <div className="under">
          <p className="caption" aria-live="polite">{caption}</p>
          {slides.length > 1 && <div className="thumbs" role="group" aria-label="Pictures">
            {all && slides.map((s, i) => <button key={s.src} type="button" aria-pressed={i === now} aria-label={`Picture ${i + 1} of ${slides.length}`} onClick={() => pick(i)}><img src={s.src} alt="" draggable={false}/></button>)}
          </div>}
        </div>
      </div>}
    </article>
  );
}

/** A project: how it works on the left, its pictures on the right. */
export default function Exhibit({ project, ...view }: View & { project: Project }) {
  const t = project.technical!;
  return (
    <Board id={project.id} back={project.title} slides={project.slides} {...view}>
      <h2 id={`${project.id}-notes`}>How {project.title} works</h2>
      <p className="intro">{t.intro}</p>
      <ol className="steps">{t.flow.map(s => <li key={s.title}><h3>{s.title}</h3><p>{s.text}</p></li>)}</ol>
      <dl className="facts">{t.facts.map(f => <div key={f.label}><dt>{f.label}</dt><dd>{f.value}</dd></div>)}</dl>
      <div className="points">{t.sections.map(s => <section key={s.title}><h3>{s.title}</h3><p>{s.text}</p></section>)}</div>
      <p className="stack">Built with {t.stack}. <a className="plain" href={project.url}>{project.linkLabel ?? "Read the code"} <ArrowUpRight size={15} aria-hidden="true"/></a></p>
    </Board>
  );
}

const none: Slides = [];
/** About: who I am stays on the left, and the rest scrolls past on the right. */
export function Me({ visit, ...view }: View & { visit: (e: MouseEvent, id: string) => void }) {
  return (
    <Board id="about" slides={none} {...view}>
      <div className="me">
        <div className="card">
          <h2 id="about-notes">A bit more about me</h2>
          <p className="intro">{about.intro}</p>
          <Email/>
          <p className="stack"><a className="plain" href={cvPath} target="_blank" rel="noopener">CV <ArrowUpRight size={15} aria-hidden="true"/></a><a className="plain" href={linkedIn}>LinkedIn <ArrowUpRight size={15} aria-hidden="true"/></a></p>
        </div>
        <div className="life">
          <Blocks list={about.blocks} visit={visit}/>
          <h2 className="second">How this site works</h2>
          <Blocks list={about.site} visit={visit}/>
        </div>
      </div>
    </Board>
  );
}

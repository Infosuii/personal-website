import { ArrowDown, ArrowLeft, ArrowUp, ArrowUpRight, CirclePlay, Images, Mail, Pause, Play, ScanSearch } from "lucide-react";
import { lazy, Suspense, useCallback, useEffect, useRef, useState, type CSSProperties, type MouseEvent } from "react";
import { Gallery } from "../components/Gallery";
import { profile, type Project } from "../projects";
import { about, Email } from "./about";
import { Index } from "./Index";
import { Journey, type Cue, type State } from "./journey";
import { Loader } from "./Loader";
import { Crest, cvPath, email, linkedIn } from "./Mobile";
import { memory, visit as session } from "./memory";
import { film } from "../film/on";
import { AboutNotes, Notes } from "./Notes";
import { Seal } from "./Seal";
import { Slides, type Driver } from "./slides";
import { address, grove, others, spot, stops, strips, type Spot } from "./stops";

/** Only the filmed version has things in its picture to press. */
const Signs = import.meta.env.MODE !== "island" ? lazy(() => import("../film/Signs")) : undefined;
/** A project up close, in the filmed version. ?view=paper shows the older view on paper, to compare. */
const Exhibit = import.meta.env.MODE !== "island" && new URLSearchParams(location.search).get("view") !== "paper" ? lazy(() => import("../film/Exhibit")) : undefined;
const Me = import.meta.env.MODE !== "island" && Exhibit ? lazy(() => import("../film/Exhibit").then(m => ({ default: m.Me }))) : undefined;

const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const plainClick = (e: MouseEvent) => !(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey);
const centre = (e: MouseEvent): [number, number] => {
  const r = e.currentTarget.getBoundingClientRect();
  return [(r.x + r.width / 2) / innerWidth, 1 - (r.y + r.height / 2) / innerHeight];
};

function Links({ project, open }: { project: Project; open: () => void }) {
  return <>
    {project.slides.length > 0 && <button type="button" className="plain" aria-haspopup="dialog" onClick={open}>
      Gallery {project.slides.some(s => s.video) ? <CirclePlay size={17} strokeWidth={1.6} aria-hidden="true"/> : <Images size={17} strokeWidth={1.6} aria-hidden="true"/>}
    </button>}
    <a className="plain" href={project.url}>{project.linkLabel ?? (project.url.includes("//github.com/") ? "GitHub" : "Visit")} <ArrowUpRight size={16} aria-hidden="true"/></a>
    {project.demo && <a className="plain" href={project.demo}>Demo <ArrowUpRight size={16} aria-hidden="true"/></a>}
  </>;
}

/** Where each tag goes. Tags that would cover each other move aside in a fixed order, and none goes up under the header. */
function tags(cues: Cue[], box: HTMLElement) {
  const list = cues.flatMap(({ label, x, y, show, lane }) => {
    const el = box.children[label] as HTMLElement | undefined, tag = el?.firstElementChild as HTMLElement | undefined;
    if (!el || !tag) return [];
    const w = tag.offsetWidth, h = tag.offsetHeight;
    return [{ el, w, h, x: x * innerWidth, y: show ? Math.max(y * innerHeight, h + innerHeight * .13) : y * innerHeight, aside: 0, show, order: lane ?? label }];
  }).sort((a, b) => a.order - b.order);
  for (let pass = 0; pass < 2; pass++) for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
    const a = list[i], b = list[j], tall = (a.h + b.h) / 2 + 8, over = Math.min(1, Math.max(0, 2 - Math.abs(a.y - b.y) / tall)) * Math.min(1, a.show * b.show * 4);
    const short = (a.w + b.w) / 2 + 12 - (b.x + b.aside - a.x - a.aside);
    if (short > 0) { a.aside -= short * over / 2; b.aside += short * over / 2; }
  }
  return list;
}

/** Words made for this stop are drawn hidden first. Shown from the start, they would have nothing to soak in from. */
function useSoaked(shown: boolean) {
  const [on, set] = useState(false);
  useEffect(() => {
    let frame = requestAnimationFrame(() => { frame = requestAnimationFrame(() => set(shown)); });
    return () => cancelAnimationFrame(frame);
  }, [shown]);
  return on && shown;
}

/** A main project: a title, what it is, and how it did. */
function Lead({ project, shown, open, look }: { project: Project; shown: boolean; open: () => void; look: (e: MouseEvent) => void }) {
  const soaked = useSoaked(shown);
  return (
    <section className="page" data-scroll data-shown={soaked} inert={!shown} aria-labelledby={`${project.id}-title`}>
      <div className="story">
        <h2 id={`${project.id}-title`} tabIndex={-1}>{project.title}</h2>
        {film ? <><p className="line">{project.summary}</p>{project.note && <p className="note">{project.note}</p>}</> : <><p className="line">{project.line ?? project.summary}</p>
          {project.result && <p className="result"><strong>{project.result.value}</strong> <span>{project.result.label}</span></p>}</>}
        <div className="acts">
          {project.technical && <button type="button" className="primary" onClick={look}><ScanSearch size={18} strokeWidth={1.7} aria-hidden="true"/> Look closer</button>}
          <Links project={project} open={open}/>
        </div>
      </div>
    </section>
  );
}

/** One of the others, read among the bamboo. */
function Other({ project, shown, open, back }: { project: Project; shown: boolean; open: () => void; back: (e: MouseEvent) => void }) {
  const soaked = useSoaked(shown);
  return (
    <section className="page other" data-scroll data-shown={soaked} inert={!shown} aria-labelledby={`${project.id}-title`}>
      <div className="story">
        <p className="kind"><a className="plain" href="#more" onClick={back}><ArrowLeft size={16} aria-hidden="true"/> All of them</a><span>{project.category}{project.status && `, ${project.status.toLowerCase()}`}</span></p>
        <h2 id={`${project.id}-title`} tabIndex={-1} data-long={project.title.length > 12}>{project.title}</h2>
        <p className="line">{project.line ?? project.summary}</p>
        {project.note && <p className="note">{project.note}</p>}
        <div className="acts"><Links project={project} open={open}/></div>
      </div>
    </section>
  );
}

export function Site() {
  const canvas = useRef<HTMLCanvasElement>(null), pins = useRef<HTMLDivElement>(null), trail = useRef<HTMLOListElement>(null), progress = useRef(0), hint = useRef("");
  const driver = useRef<Driver>(null), focus = useRef(false), from = useRef<[number, number]>([.3, .4]);
  const [first] = useState(() => spot(location.hash));
  const [state, setState] = useState<State>(() => ({ stop: first.stop, moving: false, read: false, ink: memory.get("look") === "ink", ready: false }));
  const [pick, setPick] = useState<Project | null>(first.pick);
  const [failed, setFailed] = useState(false);
  const [paused, setPaused] = useState(false);
  const [reduce, setReduce] = useState(calm);
  const [gallery, setGallery] = useState<Project | null>(null), slide = useRef(0), picked = useRef<number>(undefined);
  const [index, setIndex] = useState(false);
  const [labels, setLabels] = useState<{ text: string; note?: string; strong?: boolean }[][]>([]);
  const [opened, setOpened] = useState(false);
  /** The project view lies over the scene, which can hold still meanwhile. */
  const [laid, setLaid] = useState(false);
  const { stop, moving, ink, read, ready } = state, here = stops[stop], last = stops.length - 1, settled = ready && !state.revealing, shown = settled && (!moving || !!state.near) && !read;
  const chosen = stop === grove ? pick : null, soaked = useSoaked(shown);

  const start = useCallback((x: number, y: number) => {
    const j = driver.current;
    if (j instanceof Journey) j.begin(x, y, spot(location.hash).read);
  }, []);
  /** Paints the first place in ink while its film loads. */
  const painter = useRef<(part: number) => boolean>(undefined), draw = useCallback((part: number) => painter.current?.(part) ?? false, []);

  useEffect(() => {
    const abort = new AbortController(), { signal } = abort, on = { signal, passive: true };
    let mine: Driver | null = null;
    const listen = (d: Driver & { onWheel(e: WheelEvent): void; follows?: boolean; drag?(way: number, off?: boolean): void }) => {
      addEventListener("wheel", e => {
        // Let long lists and the write-up scroll first.
        const box = (e.target as Element).closest?.("[data-scroll]");
        if (box && box.scrollHeight > box.clientHeight + 2) return;
        d.onWheel(e);
      }, on);
      // Tablets: a finger drags a flight along and lets it run out. Where flights don't follow, a swipe up or down is one push of the wheel.
      let touch: { x: number; y: number; last: number; time: number; speed: number } | undefined;
      addEventListener("touchstart", e => { const t = e.touches[0]; touch = e.touches.length === 1 && !(e.target as Element).closest?.("[data-scroll],dialog") ? { x: t.clientX, y: t.clientY, last: t.clientY, time: e.timeStamp, speed: 0 } : undefined; }, on);
      addEventListener("touchmove", e => {
        const y = e.touches[0].clientY;
        if (!touch || !d.follows) return;
        const way = touch.last - y, ms = Math.max(1, e.timeStamp - touch.time);
        touch.speed += (way / ms - touch.speed) * .5;
        touch.last = y;
        touch.time = e.timeStamp;
        d.drag?.(way * 1.6);
      }, on);
      addEventListener("touchend", e => {
        const t = e.changedTouches[0], from = touch;
        touch = undefined;
        if (from && d.follows) { if (e.timeStamp - from.time < 60) d.drag?.(from.speed * 400, true); return; }
        if (!from || Math.abs(t.clientY - from.y) < 60 || Math.abs(t.clientY - from.y) < Math.abs(t.clientX - from.x)) return;
        if (t.clientY < from.y) d.next(); else d.previous();
      }, on);
      addEventListener("hashchange", () => { const s = spot(location.hash); focus.current = true; setPick(s.pick); d.go(s.stop, true); d.read(s.read, ...from.current); }, on);
    };
    const rest = (error: unknown) => {
      if (signal.aborted) return;
      console.info("Showing still pictures instead of the live scene.", error);
      mine?.dispose();
      const { stop, read } = spot(location.hash), slides = mine = driver.current = new Slides({ stop, moving: false, read, ink: memory.get("look") === "ink", ready: false }, stops.length, setState);
      listen(slides);
      setFailed(true);
    };
    (async () => {
      progress.current = .04;
      const { World } = await (import.meta.env.MODE !== "island" ? import("../film/world") : import("../island/world"));
      await document.fonts.load('600 60px "Cormorant Garamond Variable"').catch(() => {});
      if (signal.aborted) return;
      const world = await World.create(canvas.current!, stops.map(s => s.shore), strips, n => { progress.current = Math.max(progress.current, n); });
      if (signal.aborted) return world.dispose();
      setLabels(stops.map((_, i) => world.labels(i)));
      const j = mine = driver.current = new Journey(world, spot(location.hash).stop, stops.length, memory.get("look") === "ink", setState, cues => {
        const box = pins.current;
        if (box) for (const { el, x, y, aside, show } of tags(cues, box)) {
          el.style.translate = `${x.toFixed(1)}px ${y.toFixed(1)}px`;
          el.style.setProperty("--show", show.toFixed(3));
          el.style.setProperty("--aside", `${aside.toFixed(1)}px`);
        }
      });
      j.open = !!Exhibit;
      j.onPage = page => trail.current?.style.setProperty("--page", page.toFixed(4));
      world.resize(innerWidth, innerHeight, devicePixelRatio);
      // Without a graphics card every frame is a wait, so show the scenes as pictures.
      if (world.software) setReduce(true);
      j.setStill(calm() || world.software);
      addEventListener("resize", () => j.resize(), on);
      if ("sketch" in world) painter.current = part => world.sketch(j.page, part);
      await world.warm(n => { progress.current = Math.max(progress.current, n); }, j.page);
      if (signal.aborted) return;
      listen(j);
      addEventListener("pointermove", e => { if (e.pointerType === "mouse") j.onPointer(e.clientX, e.clientY); }, on);
      document.addEventListener("pointerleave", () => j.onLeave(), on);
      document.addEventListener("visibilitychange", () => j.wake(), on);
      // A lost graphics context gets one fresh start. If it happens again, stay with the pictures.
      canvas.current!.addEventListener("webglcontextlost", () => {
        if (signal.aborted) return;
        if (session.get("lost") || !session.set("lost", "1")) return rest("The graphics context was lost twice");
        location.reload();
      }, on);
      if (import.meta.env.DEV) Object.assign(window, { journey: j, world });
      progress.current = 1;
    })().catch(rest);
    matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change", e => setReduce(e.matches), on);
    return () => { abort.abort(); mine?.dispose(); driver.current = null; };
  }, []);

  useEffect(() => { driver.current?.setStill(reduce || paused); }, [reduce, paused]);
  useEffect(() => { driver.current?.setBusy(!!gallery || index || laid); }, [gallery, index, laid]);
  useEffect(() => { driver.current?.focus(chosen ? others.indexOf(chosen) + 1 : -1); }, [chosen, ready]);
  useEffect(() => { document.documentElement.dataset.look = ink ? "ink" : "colour"; memory.set("look", ink ? "ink" : "colour"); }, [ink]);
  useEffect(() => {
    if (!ready || moving) return;
    const hash = address({ stop, pick: chosen, read });
    if (location.hash !== hash && (location.hash || stop)) history.replaceState(history.state, "", hash);
    if (focus.current && settled && !read) { focus.current = false; document.getElementById(`${chosen?.id ?? here.id}-title`)?.focus({ preventScroll: true }); }
  }, [stop, moving, read, ready, settled, chosen, here]);

  // The menus come in with the first picture, even for somebody who sets off at once.
  useEffect(() => { if (settled) setOpened(true); }, [settled]);

  /** Every link inside the site ends up here. */
  const visit = useCallback((to: Partial<Spot>) => {
    const next: Spot = { stop, pick: null, read: false, ...to };
    if (address(next) !== location.hash) history.pushState(null, "", address(next));
    focus.current = true;
    setPick(next.pick);
    if (next.stop !== stop) driver.current?.go(next.stop);
    driver.current?.read(next.read, ...from.current);
  }, [stop]);
  const travel = (e: MouseEvent, to: Partial<Spot>) => { if (plainClick(e)) { e.preventDefault(); visit(to); } };
  const look = (e: MouseEvent) => { from.current = centre(e); visit({ read: true }); };
  const close = useCallback(() => visit({}), [visit]);
  /** The picture someone pressed in the scene, once. */
  const pressed = useCallback(() => { const n = picked.current; picked.current = undefined; return n; }, []);

  useEffect(() => {
    if (gallery || index) return;
    function key(e: KeyboardEvent) {
      if (e.defaultPrevented || e.metaKey || e.altKey || e.ctrlKey || e.shiftKey) return;
      const d = driver.current, on = e.target as HTMLElement;
      if (!d || !ready || (e.key === " " && on.closest("button,a"))) return;
      if (e.key === "/") { e.preventDefault(); setIndex(true); return; }
      if (e.key === "Escape" && (read || chosen)) { visit({}); return; }
      if (read) return;
      const act: Record<string, () => void> = {
        ArrowDown: () => d.next(), ArrowRight: () => d.next(), PageDown: () => d.next(), " ": () => d.next(),
        ArrowUp: () => d.previous(), ArrowLeft: () => d.previous(), PageUp: () => d.previous(), Home: () => d.go(0), End: () => d.go(last),
      };
      if (!act[e.key]) return;
      e.preventDefault();
      focus.current = true;
      act[e.key]();
    }
    addEventListener("keydown", key);
    return () => removeEventListener("keydown", key);
  }, [gallery, index, read, ready, chosen, visit, last]);

  const hinted = state.hint === undefined ? moving && !state.near : !!state.hint;
  if (hinted) hint.current = state.hint || "Scroll again to skip";
  const lit = ready && !ink && (!read || !!Exhibit), light = lit && (state.dusk ?? here.light), sky = lit ? state.sky : undefined;
  return (
    <main className="site" data-tone={light ? "light" : "dark"} data-ready={ready} data-opened={opened} data-moving={moving} data-read={read} data-look={ink || (read && !Exhibit) ? "ink" : "colour"} data-view={Exhibit && "board"} data-failed={failed} data-shore={here.shore}>
      <canvas ref={canvas} aria-hidden="true" onClick={() => driver.current?.gust()}/>
      {failed && <img key={here.shore + (ink || read)} className="still" src={`/stills/${here.shore}${ink || read ? "-ink" : ""}.webp`} alt=""/>}
      <div className="pins" ref={pins} aria-hidden="true">
        {(labels[stop] ?? []).map((l, i) => <span key={`${stop}-${i}`} data-strong={l.strong}><em><b>{l.text}</b>{l.note && <i>{l.note}</i>}</em></span>)}
      </div>

      {Signs && ready && !failed && <Suspense><Signs key={here.shore} shore={here.shore} shown={shown && !moving} project={here.project} others={others} open={(n, e) => { slide.current = n; if (Exhibit && here.project?.technical) { picked.current = n; look(e); } else setGallery(here.project!); }} visit={(e, p) => travel(e, { pick: p })}/></Suspense>}

      <header className="bar" data-tone={sky === undefined || sky === light ? undefined : sky ? "light" : "dark"} inert={!ready}>
        <a href="#home" className="brand" aria-label="Om Dhande, home" onClick={e => travel(e, { stop: 0 })}><Crest/><span data-shown={stop > 0 && (!moving || !!state.near)}>Om Dhande</span></a>
        <nav aria-label="Main">
          <button type="button" aria-haspopup="dialog" aria-keyshortcuts="/" title="Search projects (/)" onClick={() => setIndex(true)}>Projects</button>
          <a href={cvPath} target="_blank" rel="noopener">CV</a>
          <a href={profile}>GitHub</a>
          <a href={linkedIn}>LinkedIn</a>
          <div className="looks" role="group" aria-label="Look">
            <button type="button" aria-pressed={!ink} onClick={e => driver.current?.setInk(false, ...centre(e))}>Colour</button>
            <button type="button" aria-pressed={ink} onClick={e => driver.current?.setInk(true, ...centre(e))}>Ink</button>
          </div>
        </nav>
      </header>

      <section className="page opening" data-scroll data-shown={shown && stop === 0} inert={!shown || stop !== 0} aria-labelledby="home-title">
        <div className="story">
          <h1 id="home-title" tabIndex={-1}>Om Dhande<Seal/></h1>
          <p className="line" data-tight={film}>I’m a UCL computer science student and a researcher at Nexus Labs. I build competitive game AI and systems that coordinate teams of coding agents.</p>
          <div className="acts">
            <button type="button" className="primary" onClick={() => { focus.current = true; driver.current?.next(); }}>See my work <ArrowDown size={18} strokeWidth={1.7} aria-hidden="true"/></button>
            <a className="plain" href={`mailto:${email}`}>Get in touch <Mail size={16} strokeWidth={1.7} aria-hidden="true"/></a>
          </div>
        </div>
      </section>

      {here.project && <Lead key={here.id} project={here.project} shown={shown} look={look} open={() => { slide.current = 0; setGallery(here.project!); }}/>}
      {here.project?.technical && (Exhibit && !failed ? ready && <Suspense><Exhibit key={`${here.id}-notes`} project={here.project} shore={here.shore} shown={read && settled} first={pressed} settle={setLaid} close={close} zoom={n => { slide.current = n; setGallery(here.project!); }}/></Suspense> : <Notes key={`${here.id}-notes`} project={here.project} shown={read && settled} close={close}/>)}

      {stop === grove && <section className="page" data-scroll data-shown={soaked && !chosen} inert={!shown || !!chosen} aria-labelledby="more-title">
        <div className="story">
          <h2 id="more-title" tabIndex={-1}>More projects</h2>
          <ol className="strips" data-scroll>
            <li className="kept"><span>Kept for a new quant project</span><span>Coming soon</span></li>
            {others.map((p, i) => <li key={p.id}>
              <a href={`#${p.id}`} onClick={e => travel(e, { pick: p })} onPointerEnter={() => driver.current?.focus(i + 1)} onPointerLeave={() => driver.current?.focus(-1)} onFocus={() => driver.current?.focus(i + 1)} onBlur={() => driver.current?.focus(-1)}>
                <span>{p.title}</span><span>{p.category}</span>
              </a>
            </li>)}
          </ol>
        </div>
      </section>}
      {chosen && <Other key={chosen.id} project={chosen} shown={shown} open={() => { slide.current = 0; setGallery(chosen); }} back={e => travel(e, {})}/>}

      {here.id === "about" && <section className="page" data-scroll data-shown={soaked} inert={!shown} aria-labelledby="about-title">
        <div className="story">
          <h2 id="about-title" tabIndex={-1}>About me</h2>
          <p className="line">{about.intro}</p>
          <Email/>
          <div className="acts">
            <button type="button" className="primary" onClick={look}><ScanSearch size={18} strokeWidth={1.7} aria-hidden="true"/> Read more</button>
            <a className="plain" href={cvPath} target="_blank" rel="noopener">CV <ArrowUpRight size={16} aria-hidden="true"/></a>
            <a className="plain" href={linkedIn}>LinkedIn <ArrowUpRight size={16} aria-hidden="true"/></a>
          </div>
        </div>
      </section>}
      {here.id === "about" && (Me && !failed ? ready && <Suspense><Me shore={here.shore} shown={read && settled} settle={setLaid} close={close} visit={(e, id) => travel(e, spot(`#${id}`))}/></Suspense> : <AboutNotes shown={read && settled} close={close} visit={(e, id) => travel(e, spot(`#${id}`))}/>)}

      <p className="skip" data-shown={hinted} data-soon={!moving} aria-hidden="true">{hint.current}</p>
      <footer className="bar" inert={!ready}>
        <ol className="trail" aria-label="Stops" ref={trail}>
          {stops.map((s, i) => <li key={s.id} style={{ "--i": i } as CSSProperties}><a href={`#${s.id}`} aria-current={i === stop ? "step" : undefined} onClick={e => travel(e, { stop: i })}><span>{s.name}</span></a></li>)}
        </ol>
        <div className="steer">
          {!reduce && !failed && <button type="button" onClick={() => setPaused(!paused)} aria-label={paused ? "Play motion" : "Pause motion"} title={paused ? "Play motion" : "Pause motion"}>{paused ? <Play size={16} fill="currentColor" strokeWidth={0}/> : <Pause size={17} fill="currentColor" strokeWidth={0}/>}</button>}
          <button type="button" disabled={stop === 0} onClick={() => driver.current?.previous()} aria-label="Previous stop"><ArrowUp size={20} strokeWidth={1.6}/></button>
          <button type="button" disabled={stop === last} onClick={() => driver.current?.next()} aria-label="Next stop"><ArrowDown size={20} strokeWidth={1.6}/></button>
        </div>
      </footer>
      {!failed && <div className="cover" data-lifted={ready} aria-hidden={ready}><Loader progress={progress} draw={draw} onStamped={start} still={reduce}/>
        {/* On a slow line there is something to read, and a way on, before the island is ready. */}
        <p className="wait" inert={ready}><b>Om Dhande</b><a href={cvPath}>CV</a><a href={profile}>GitHub</a><a href={linkedIn}>LinkedIn</a><a href={`mailto:${email}`}>Email</a></p></div>}
      <span className="sr-only" role="status">{!ready ? "Loading" : moving ? "" : state.hint ? "Loading the way there" : read ? "Write-up open" : chosen?.title ?? (stop ? here.project?.title ?? here.name : "Om Dhande")}</span>
      {gallery && <Gallery project={gallery} first={slide.current} close={() => setGallery(null)}/>}
      {index && <Index current={chosen?.id ?? here.id} close={() => setIndex(false)} select={p => { setIndex(false); visit(spot(`#${p.id}`)); }}/>}
    </main>
  );
}

import { ArrowDown, ArrowLeft, ArrowUp, ArrowUpRight, CirclePlay, Images, Mail, Pause, Play, ScanSearch } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type MouseEvent } from "react";
import { Gallery } from "../components/Gallery";
import { profile, type Project } from "../projects";
import { about, Email } from "./about";
import { Index } from "./Index";
import { Journey, type State } from "./journey";
import { Loader } from "./Loader";
import { Crest, cvPath, email, linkedIn } from "./Mobile";
import { AboutNotes, Notes } from "./Notes";
import { Seal } from "./Seal";
import { Slides, type Driver } from "./slides";
import { address, grove, others, spot, stops, strips, type Spot } from "./stops";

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

/** A main project: a title, a sentence and one result. */
function Lead({ project, shown, open, look }: { project: Project; shown: boolean; open: () => void; look: (e: MouseEvent) => void }) {
  return (
    <section className="page" data-shown={shown} inert={!shown} aria-labelledby={`${project.id}-title`}>
      <div className="story">
        <h2 id={`${project.id}-title`} tabIndex={-1}>{project.title}</h2>
        <p className="line">{project.line ?? project.summary}</p>
        {project.result && <p className="result"><strong>{project.result.value}</strong> <span>{project.result.label}</span></p>}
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
  return (
    <section className="page other" data-shown={shown} inert={!shown} aria-labelledby={`${project.id}-title`}>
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
  const canvas = useRef<HTMLCanvasElement>(null), pins = useRef<HTMLDivElement>(null), progress = useRef(0);
  const driver = useRef<Driver>(null), focus = useRef(false), from = useRef<[number, number]>([.3, .4]);
  const [first] = useState(() => spot(location.hash));
  const [state, setState] = useState<State>(() => ({ stop: first.stop, moving: false, read: false, ink: localStorage.getItem("look") === "ink", ready: false }));
  const [pick, setPick] = useState<Project | null>(first.pick);
  const [failed, setFailed] = useState(false);
  const [paused, setPaused] = useState(false);
  const [reduce, setReduce] = useState(calm);
  const [gallery, setGallery] = useState<Project | null>(null);
  const [index, setIndex] = useState(false);
  const [labels, setLabels] = useState<{ text: string; note?: string; strong?: boolean }[][]>([]);
  const { stop, moving, ink, read, ready } = state, here = stops[stop], last = stops.length - 1, shown = ready && !moving && !read;
  const chosen = stop === grove ? pick : null;

  const start = useCallback(() => {
    const j = driver.current;
    if (j instanceof Journey) j.begin(.5, .5);
    if (spot(location.hash).read) j?.read(true);
  }, []);

  useEffect(() => {
    const abort = new AbortController(), { signal } = abort, on = { signal, passive: true };
    let mine: Driver | null = null;
    const listen = (d: Driver & { onWheel(e: WheelEvent): void }) => {
      addEventListener("wheel", e => {
        // Let long lists and the write-up scroll first.
        const box = (e.target as Element).closest?.("[data-scroll]");
        if (box && box.scrollHeight > box.clientHeight + 2) return;
        d.onWheel(e);
      }, on);
      // Tablets: a swipe up or down is one push of the wheel.
      let touch: { x: number; y: number } | undefined;
      addEventListener("touchstart", e => { const t = e.touches[0]; touch = e.touches.length === 1 && !(e.target as Element).closest?.("[data-scroll],dialog") ? { x: t.clientX, y: t.clientY } : undefined; }, on);
      addEventListener("touchend", e => {
        const t = e.changedTouches[0], from = touch;
        touch = undefined;
        if (!from || Math.abs(t.clientY - from.y) < 60 || Math.abs(t.clientY - from.y) < Math.abs(t.clientX - from.x)) return;
        if (t.clientY < from.y) d.next(); else d.previous();
      }, on);
      addEventListener("hashchange", () => { const s = spot(location.hash); setPick(s.pick); d.go(s.stop, true); d.read(s.read, ...from.current); }, on);
    };
    const rest = (error: unknown) => {
      if (signal.aborted) return;
      console.info("Showing still pictures instead of the live scene.", error);
      mine?.dispose();
      const { stop, read } = spot(location.hash), slides = mine = driver.current = new Slides({ stop, moving: false, read, ink: localStorage.getItem("look") === "ink", ready: false }, stops.length, setState);
      listen(slides);
      setFailed(true);
    };
    (async () => {
      progress.current = .04;
      const { World } = await import("../island/world");
      await document.fonts.load('600 60px "Cormorant Garamond Variable"').catch(() => {});
      if (signal.aborted) return;
      const world = await World.create(canvas.current!, stops.map(s => s.shore), strips, n => { progress.current = Math.max(progress.current, n); });
      if (signal.aborted) return world.dispose();
      setLabels(stops.map((_, i) => world.labels(i)));
      const j = mine = driver.current = new Journey(world, spot(location.hash).stop, stops.length, localStorage.getItem("look") === "ink", setState, cues => {
        const box = pins.current;
        if (box) for (const { label, x, y, show } of cues) {
          const el = box.children[label] as HTMLElement | undefined;
          if (el) { el.style.translate = `${(x * innerWidth).toFixed(1)}px ${(y * innerHeight).toFixed(1)}px`; el.style.setProperty("--show", show.toFixed(3)); }
        }
      });
      world.resize(innerWidth, innerHeight, devicePixelRatio);
      // Without a graphics card every frame is a wait, so show the scenes as pictures.
      if (world.software) setReduce(true);
      j.setStill(calm() || world.software);
      await world.warm(n => { progress.current = Math.max(progress.current, n); });
      if (signal.aborted) return;
      listen(j);
      addEventListener("resize", () => j.resize(), on);
      addEventListener("pointermove", e => { if (e.pointerType === "mouse") j.onPointer(e.clientX, e.clientY); }, on);
      document.addEventListener("pointerleave", () => j.onLeave(), on);
      document.addEventListener("visibilitychange", () => j.wake(), on);
      // A lost graphics context gets one fresh start. If it happens again, stay with the pictures.
      canvas.current!.addEventListener("webglcontextlost", () => {
        if (signal.aborted) return;
        if (sessionStorage.getItem("lost")) return rest("The graphics context was lost twice");
        sessionStorage.setItem("lost", "1");
        location.reload();
      }, on);
      if (import.meta.env.DEV) Object.assign(window, { journey: j, world });
      progress.current = 1;
    })().catch(rest);
    matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change", e => setReduce(e.matches), on);
    return () => { abort.abort(); mine?.dispose(); driver.current = null; };
  }, []);

  useEffect(() => { driver.current?.setStill(reduce || paused); }, [reduce, paused]);
  useEffect(() => { driver.current?.setBusy(!!gallery || index); }, [gallery, index]);
  useEffect(() => { driver.current?.focus(chosen ? others.indexOf(chosen) + 1 : -1); }, [chosen, ready]);
  useEffect(() => { document.documentElement.dataset.look = ink ? "ink" : "colour"; localStorage.setItem("look", ink ? "ink" : "colour"); }, [ink]);
  useEffect(() => {
    if (!ready || moving) return;
    const hash = address({ stop, pick: chosen, read });
    if (location.hash !== hash && (location.hash || stop)) history.replaceState(history.state, "", hash);
    if (focus.current && !read) { focus.current = false; document.getElementById(`${chosen?.id ?? here.id}-title`)?.focus({ preventScroll: true }); }
  }, [stop, moving, read, ready, chosen, here]);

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
      act[e.key]();
    }
    addEventListener("keydown", key);
    return () => removeEventListener("keydown", key);
  }, [gallery, index, read, ready, chosen, visit, last]);

  return (
    <main className="site" data-tone={ready && !ink && !read && here.light ? "light" : "dark"} data-ready={ready} data-moving={moving} data-read={read} data-look={ink || read ? "ink" : "colour"} data-failed={failed} data-shore={here.shore}>
      <canvas ref={canvas} aria-hidden="true" onClick={() => driver.current?.gust()}/>
      {failed && <img key={here.shore + (ink || read)} className="still" src={`/stills/${here.shore}${ink || read ? "-ink" : ""}.webp`} alt=""/>}
      <div className="pins" ref={pins} aria-hidden="true">
        {(labels[stop] ?? []).map((l, i) => <span key={`${stop}-${i}`} data-strong={l.strong}><em><b>{l.text}</b>{l.note && <i>{l.note}</i>}</em></span>)}
      </div>

      <header className="bar" inert={!ready}>
        <a href="#home" className="brand" aria-label="Om Dhande, home" onClick={e => travel(e, { stop: 0 })}><Crest/><span data-shown={stop > 0 && !moving}>Om Dhande</span></a>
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

      <section className="page opening" data-shown={shown && stop === 0} inert={!shown || stop !== 0} aria-labelledby="home-title">
        <div className="story">
          <h1 id="home-title" tabIndex={-1}>Om Dhande<Seal/></h1>
          <p className="line">I’m a UCL computer science student and a researcher at Nexus Labs. I build competitive game AI and systems that coordinate teams of coding agents.</p>
          <div className="acts">
            <button type="button" className="primary" onClick={() => driver.current?.next()}>See my work <ArrowDown size={18} strokeWidth={1.7} aria-hidden="true"/></button>
            <a className="plain" href={`mailto:${email}`}>Get in touch <Mail size={16} strokeWidth={1.7} aria-hidden="true"/></a>
          </div>
        </div>
      </section>

      {here.project && <Lead key={here.id} project={here.project} shown={shown} look={look} open={() => setGallery(here.project!)}/>}
      {here.project?.technical && <Notes key={`${here.id}-notes`} project={here.project} shown={read} close={close}/>}

      {stop === grove && <section className="page" data-shown={shown && !chosen} inert={!shown || !!chosen} aria-labelledby="more-title">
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
      {chosen && <Other key={chosen.id} project={chosen} shown={shown} open={() => setGallery(chosen)} back={e => travel(e, {})}/>}

      {here.id === "about" && <section className="page" data-shown={shown} inert={!shown} aria-labelledby="about-title">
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
      {here.id === "about" && <AboutNotes shown={read} close={close} visit={(e, id) => travel(e, spot(`#${id}`))}/>}

      <p className="skip" data-shown={moving} aria-hidden="true">Scroll again to skip</p>
      <footer className="bar" inert={!ready}>
        <ol className="trail" aria-label="Stops">
          {stops.map((s, i) => <li key={s.id}><a href={`#${s.id}`} aria-current={i === stop ? "step" : undefined} onClick={e => travel(e, { stop: i })}><span>{s.name}</span></a></li>)}
        </ol>
        <div className="steer">
          {!reduce && !failed && <button type="button" onClick={() => setPaused(!paused)} aria-label={paused ? "Play motion" : "Pause motion"} title={paused ? "Play motion" : "Pause motion"}>{paused ? <Play size={16} fill="currentColor" strokeWidth={0}/> : <Pause size={17} fill="currentColor" strokeWidth={0}/>}</button>}
          <button type="button" disabled={stop === 0} onClick={() => driver.current?.previous()} aria-label="Previous stop"><ArrowUp size={20} strokeWidth={1.6}/></button>
          <button type="button" disabled={stop === last} onClick={() => driver.current?.next()} aria-label="Next stop"><ArrowDown size={20} strokeWidth={1.6}/></button>
        </div>
      </footer>
      {!failed && <div className="cover" data-lifted={ready} aria-hidden={ready}><Loader progress={progress} onStamped={start} still={reduce}/></div>}
      <span className="sr-only" role="status">{!ready ? "Loading" : moving ? "" : read ? "Write-up open" : chosen?.title ?? (stop ? here.project?.title ?? here.name : "Om Dhande")}</span>
      {gallery && <Gallery project={gallery} close={() => setGallery(null)}/>}
      {index && <Index current={chosen?.id ?? here.id} close={() => setIndex(false)} select={p => { setIndex(false); visit(spot(`#${p.id}`)); }}/>}
    </main>
  );
}

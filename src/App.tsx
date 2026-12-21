import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp, ArrowUpRight, Contrast, Pause, Play, Search } from "lucide-react";
import { useEffect, useRef, useState, type CSSProperties, type MouseEvent } from "react";
import { About, cvPath, linkedIn } from "./components/About";
import { Behind } from "./components/Behind";
import { Gallery } from "./components/Gallery";
import { Journey, StillLake } from "./components/Journey";
import { Landscape } from "./components/Landscape";
import { LeafTrail } from "./components/LeafTrail";
import { WindSweep } from "./components/WindSweep";
import { ProjectIndex, Work } from "./components/Work";
import { number, profile, projects, type Project } from "./projects";
import { destination, finish, journeySpeed, last, visit, type Chapter } from "./route";

function OmSeal() {
  return (
    <svg aria-hidden="true" viewBox="0 0 40 41" className="seal">
      <title lang="sa">ॐ</title>
      <path fill="currentColor" d="m2 2 12 .2L27 1l10 .5 1 9-.4 5 .7 6-.3 16-9 .5-4-.2L4 39l-2-1 .3-11L1 21l.6-9Z" />
      <g fill="var(--paper)">
        <circle cx="22.9" cy="7.7" r="1.85" />
        <path d="M16.1 7.9 18 7.1Q19.4 11.1 23 11Q26.8 11 27.5 6.7L31 7.7Q29.8 14 23.5 14Q18.3 14 16.1 7.9Z"/>
        <path d="M5.1 24.4 7 23.5Q10 30.8 14.2 30.8C18 30.8 18.7 27.3 16.4 24.5L13.5 25.7 11.7 22.2C18.8 20 18.5 16.7 15.4 16.7Q13.3 16.7 11.1 18L9.1 14.3Q11.6 13.1 14 13.2C18.9 13.2 22.6 19.9 18.2 23.2C23.2 23.4 22.4 16.2 27.3 16.2C30.4 16.2 33.9 20.2 33.9 24.7C33.9 32.7 27.1 33.7 22.3 27.3L23.6 26.1C27.6 30.3 30.8 27.4 30.8 23.2C30.8 20.9 29.8 19.4 28.4 19.4C25.4 19.4 25.8 27.3 19 25.3C22.9 30.5 19.9 34.5 15.2 34.5Q8.8 34.5 5.1 24.4Z"/>
      </g>
    </svg>
  );
}

const clock=new Intl.DateTimeFormat("en-GB",{
  timeZone:"Europe/London", hour:"2-digit", minute:"2-digit", second:"2-digit",
});

function London({paused}:{paused:boolean}) {
  const [now,setNow]=useState(()=>clock.format(new Date()));
  useEffect(()=>{
    const id=window.setInterval(()=>setNow(clock.format(new Date())),paused?10000:1000);
    return ()=>window.clearInterval(id);
  },[paused]);
  return <span className="london technical">London, UK <time>{paused?now.slice(0,5):now}</time></span>;
}

function Passage({current}:{current:number}) {
  if (last < 2) return null;
  return (
    <div className="passage technical">
      <span>{number(current+1)}</span>
      <div className="course" style={{backgroundSize:`${100 / Math.min(45,last-1)}% 100%`}}>
        <input type="range" min={1} max={last} value={current+1} aria-label="Choose project"
          aria-valuetext={projects[current]?.title} onChange={e => visit(e.currentTarget.valueAsNumber,"instant")}/>
      </div>
      <span>{number(last)}</span>
    </div>
  );
}

export function App() {
  const root = useRef<HTMLElement>(null);
  const focusProject = useRef<string | null>(null);
  const [reduce, setReduce] = useState(() => matchMedia("(prefers-reduced-motion: reduce)").matches);
  const [paused, setPaused] = useState(false);
  const [mono, setMono] = useState(false);
  const [active,setActive]=useState<Chapter>("home");
  const [current,setCurrent]=useState(0);
  const [mode,setMode]=useState<"loading"|"ready"|"fallback">("loading");
  const [gallery,setGallery]=useState<Project|null>(null);
  const [indexOpen,setIndexOpen]=useState(false);
  const [behindOpen,setBehindOpen]=useState(false);
  const busy=!!gallery || indexOpen || behindOpen;
  const still=reduce||paused||mode==="fallback";
  const home=active==="home";
  const about=active==="about";
  const page=home?0:about?finish:current+1;

  useEffect(() => {
    if (busy || active !== "work" || projects[current]?.id !== focusProject.current) return;
    root.current?.querySelector<HTMLElement>(".sheet h2")?.focus({preventScroll:true});
    focusProject.current=null;
  }, [active,busy,current]);

  useEffect(() => {
    const media = matchMedia("(prefers-reduced-motion: reduce)");
    const change = () => setReduce(media.matches);
    media.addEventListener("change", change);
    return () => media.removeEventListener("change", change);
  }, []);

  useEffect(()=>{
    if(busy)return;
    function onKey(e:KeyboardEvent){
      if(e.defaultPrevented||e.metaKey||e.altKey||e.ctrlKey||e.shiftKey)return;
      if((e.target as Element).closest("input,textarea,dialog"))return;
      if(e.key==="/" && projects.length){
        e.preventDefault();
        setIndexOpen(true);
        return;
      }
      if((e.target as Element).closest(".stir,[role=tablist]"))return;
      if(e.key!=="ArrowLeft" && e.key!=="ArrowRight")return;
      e.preventDefault();
      visit(page+(e.key==="ArrowRight"?1:-1));
    }
    window.addEventListener("keydown",onKey);
    return ()=>window.removeEventListener("keydown",onKey);
  },[busy,page]);

  function travel(event:MouseEvent<HTMLElement>){
    if(busy || event.defaultPrevented || event.button!==0 || event.metaKey || event.altKey || event.ctrlKey || event.shiftKey)return;
    const link=(event.target as Element).closest<HTMLAnchorElement>('a[href^="#"]');
    if(!link)return;
    const page=destination(link.hash.slice(1));
    if(page===undefined)return;
    event.preventDefault();
    if(location.hash!==link.hash)history.pushState(null,"",link.hash);
    visit(page);
  }

  function choose(project:Project){
    focusProject.current=project.id;
    setIndexOpen(false);
    if(location.hash!==`#${project.id}`)history.pushState(null,"",`#${project.id}`);
    visit(destination(project.id)!,"shortcut");
  }

  return (
    <main ref={root} data-mono={mono} data-still={still} data-mode={mode} onClick={travel}
      data-chapter={active} style={{ "--journey-speed": journeySpeed } as CSSProperties}>
      <div className="scenery">
        <Journey root={root} paused={reduce || paused} busy={busy} onChapter={setActive} onProject={setCurrent} onStatus={setMode}/>
        {mode==="fallback" && home && <Landscape enabled={false} visible/>}
        {mode==="fallback" && active==="work" && <StillLake current={current}/>}
      </div>
      <WindSweep/>
      {!still && !busy && mode==="ready" && <LeafTrail/>}
      <div className="loader" aria-hidden={mode!=="loading"}>
        <img src="/crest.svg" alt="" width={58} height={58}/>
        <span className="meter technical">000%</span>
      </div>
      <header className="masthead">
        <div className="brand">
          <a href="#home" aria-label="Om Dhande, home">
            <img src="/crest.svg" width="48" height="48" alt="" />
          </a>
          {home?<London paused={still}/>:<a href="#home" className="technical wordmark">Om Dhande</a>}
        </div>
        <nav aria-label="Main" className="technical">
          {projects.length ?
            <button type="button" aria-haspopup="dialog" aria-keyshortcuts="/"
              title="Search projects (/)" className="show-index" onClick={()=>setIndexOpen(true)}>
              <Search aria-hidden="true" size={15} strokeWidth={1.7}/>
              <span className="index-label">Project index</span><span className="index-short">Projects</span>
            </button> :
            <a href="#work">Work</a>}
          <a href="#about" aria-current={about?"location":undefined}>About</a>
          <a href={profile}>GitHub <ArrowUpRight aria-hidden="true" size={15} /></a>
          <a href={linkedIn}>LinkedIn <ArrowUpRight aria-hidden="true" size={15} /></a>
        </nav>
      </header>

      <section id="home" aria-labelledby="name" inert={!home}>
        <div className="identity copy">
          <h1 id="name">Om Dhande<OmSeal /></h1>
          <p>I’m a UCL computer science student and a researcher at Nexus Labs. I build competitive game AI and systems that coordinate teams of coding agents.</p>
          <div className="profile-links">
            <a className="ink-link" href="#about">Get in touch <ArrowRight aria-hidden="true" size={16} /></a>
            <a className="ink-link" href={cvPath} target="_blank" rel="noopener" title="Open CV in a new tab (PDF)">
              View CV <ArrowUpRight aria-hidden="true" size={16} />
            </a>
          </div>
        </div>
        {!still && home && <button type="button" className="stir" aria-label="Stir the leaves" aria-description="Use Space or the arrow keys to send a gust through the maple and grass."/>}
      </section>
      <Work active={active==="work"} current={current} open={setGallery}/>
      <section id="about" aria-labelledby="about-heading" inert={!about}>
        <About openBehind={()=>setBehindOpen(true)} />
      </section>
      <footer className="scene-bar">
        {home || about ?
          <a className="follow technical" href={home?"#work":"#home"}>
            {home ? <ArrowDown size={23} strokeWidth={1.35}/> : <ArrowUp size={23} strokeWidth={1.35}/>}
            {home?"Scroll to view work":"Back to the field"}
          </a> :
          <div className="page-arrows">
            <button type="button" onClick={()=>visit(page-1)} aria-label={current===0?"Return to field":"Previous project"}>
              <ArrowLeft size={23} strokeWidth={1.4}/>
            </button>
            <button type="button" onClick={()=>visit(page+1)} aria-label={current===last-1?"Continue to About":"Next project"}>
              <ArrowRight size={23} strokeWidth={1.4}/>
            </button>
          </div>
        }
        {active==="work" && <Passage current={current}/>}
        <div className="toggles">
          <button type="button" aria-label="Monochrome" aria-pressed={mono} onClick={() => setMono(!mono)}>
            <Contrast aria-hidden="true" size={19} />
            <span className="hint">{mono ? "Restore colour" : "Monochrome"}</span>
          </button>
          {!reduce && mode!=="fallback" && (
            <button type="button" onClick={() => setPaused(!paused)} aria-label={paused ? "Play motion" : "Pause motion"}>
              {paused ? <Play size={15} fill="currentColor" /> : <Pause size={16} fill="currentColor" />}
              <span className="hint">{paused ? "Play motion" : "Pause motion"}</span>
            </button>
          )}
        </div>
      </footer>
      <span className="sr-only" role="status">{home?"The field":about?"About":projects[current]?.title ?? "Projects"}</span>
      {indexOpen && <ProjectIndex current={active==="work"?current:-1} close={()=>setIndexOpen(false)} select={choose}/>}
      {gallery && <Gallery project={gallery} close={()=>setGallery(null)}/>}
      {behindOpen && <Behind close={()=>setBehindOpen(false)}/>}
    </main>
  );
}

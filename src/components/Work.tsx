import { ArrowUpRight, CirclePlay, Images, Search, X } from "lucide-react";
import { useLayoutEffect, useRef, useState, type CSSProperties, type KeyboardEvent } from "react";
import { InViewReveal } from "@/registry/motion/in-view-reveal";
import { number, projects, type Project } from "../projects";
import { last } from "../route";
import { Dialog } from "./Gallery";

const entries = projects.map((project, index) => ({
  project, index,
  text: [project.title, project.id, project.category, project.status, project.summary, project.note,
    project.linkLabel, project.url.split("/").pop()].join(" ").toLowerCase(),
}));

type WorkProps = {
  active: boolean;
  current: number;
  open: (project: Project) => void;
};

function Sheet({ project, open }: Pick<WorkProps, "open"> & { project: Project }) {
  const github = new URL(project.url).hostname === "github.com";
  const GalleryIcon = project.slides.some(slide => slide.video) ? CirclePlay : Images;
  const titleSize = project.title.length > 16 ? "long" : project.title.length > 9 ? "medium" : "short";
  const [more, setMore] = useState(false);
  const toggle = useRef<HTMLButtonElement>(null);
  useLayoutEffect(() => {
    const button = toggle.current;
    // Reveal the extra lines inside the sheet without scrolling the camera.
    if (button) button.parentElement!.scrollTop = more ? button.offsetTop : 0;
  }, [more]);
  return (
    <article id={project.id} className="sheet" data-size={titleSize}>
      <div className="sheet-body">
        <div className="sheet-story">
          <div className="project-meta technical">
            <span>{project.category}</span>
            {project.status && <span>{project.status}</span>}
          </div>
          <h2 className="project-title" tabIndex={-1}>{project.title}</h2>
          <p className="summary">{project.summary}</p>
          {project.note && (
            <>
              <button ref={toggle} type="button" className="read-more" aria-expanded={more} onClick={() => setMore(!more)}>
                {more ? "Less" : "Read more"}
              </button>
              <p className="project-note" data-open={more}>{project.note}</p>
            </>
          )}
        </div>
        <div className="project-links">
          <a className="ink-link" href={project.url}>{project.linkLabel ?? (github ? "View on GitHub" : "View project")} <ArrowUpRight size={16}/></a>
          {project.demo && <a className="ink-link" href={project.demo}>Demo <ArrowUpRight size={16}/></a>}
          {project.slides.length > 0 &&
            <button type="button" className="ink-link" aria-haspopup="dialog" onClick={() => open(project)}>
              Gallery <GalleryIcon size={17} strokeWidth={1.55}/>
            </button>}
        </div>
      </div>
    </article>
  );
}

export function Work({ active, current, open }: WorkProps) {
  const project = projects[current];
  return (
    <section id="work" aria-label="Projects" inert={!active} style={{ "--legs": last - 1 } as CSSProperties}>
      <div className="book">
        {project ? <Sheet key={project.id} project={project} open={open}/> : <div className="empty">
          <h2>Projects</h2>
          <p>No projects published yet.</p>
          <a className="ink-link" href="#about">About me <ArrowUpRight size={16}/></a>
        </div>}
      </div>
    </section>
  );
}

export function ProjectIndex({ current, close, select }: {
  current: number; close: () => void; select: (project: Project) => void;
}) {
  const [query, setQuery] = useState("");
  const search = useRef<HTMLInputElement>(null);
  const results = useRef<HTMLOListElement>(null);
  const terms = query.toLowerCase().trim().split(/\s+/);
  const matches = entries.filter(row => terms.every(term => row.text.includes(term)));

  function browse(e: KeyboardEvent) {
    if (e.key === "Enter" && e.target === search.current && matches.length) {
      e.preventDefault();
      select(matches[0].project);
    }
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    const links = Array.from(results.current!.querySelectorAll("a"));
    const i = links.indexOf(document.activeElement as HTMLAnchorElement);
    const next = i + (e.key === "ArrowDown" ? 1 : -1);
    (links[next] ?? search.current)?.focus();
  }

  return (
    <Dialog title="Project index" className="index" close={close}>
      <div onKeyDown={browse}>
        <div className="find-project">
          <Search size={19} aria-hidden="true"/>
          <input ref={search} autoFocus type="search" aria-label="Search projects" placeholder="Search projects"
            value={query} onChange={event => {
              setQuery(event.target.value);
              results.current!.scrollTop = 0;
            }}/>
          <span className="technical" role="status">{matches.length} / {projects.length}</span>
          {query && <button type="button" aria-label="Clear search" onClick={() => {
            setQuery("");
            search.current?.focus();
          }}><X size={17}/></button>}
        </div>
        <ol ref={results} className="index-list">
          {matches.map(({ project, index }) =>
            <li key={project.id}>
              <a href={`#${project.id}`} aria-current={index === current ? "location" : undefined}
                onClick={event => {
                  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
                  event.preventDefault();
                  select(project);
                }}>
                <span className="technical">{number(index + 1)}</span>
                <span>{project.title}</span>
                <span className="technical">{project.category}</span>
                <ArrowUpRight size={17} aria-hidden="true"/>
              </a>
            </li>)}
        </ol>
        {!matches.length && <InViewReveal preset="fade" className="empty-result">
          <p>No projects match your search.</p>
        </InViewReveal>}
      </div>
    </Dialog>
  );
}

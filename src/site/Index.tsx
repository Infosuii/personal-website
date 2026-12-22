import { ArrowUpRight, Search, X } from "lucide-react";
import { useRef, useState, type KeyboardEvent } from "react";
import { Dialog } from "../components/Gallery";
import { film } from "../film/on";
import { projects as all, type Project } from "../projects";
import { main } from "./stops";

const projects = film ? main : all;
const entries = projects.map(project => ({
  project, text: [project.title, project.id, project.category, project.status, project.line, project.summary, project.note, project.linkLabel, project.technical?.stack, project.url.split("/").pop()].join(" ").toLowerCase(),
}));

/** Every project, searchable. Enter opens the first match and the arrow keys move through the list. */
export function Index({ current, close, select }: { current?: string; close: () => void; select: (p: Project) => void }) {
  const [query, setQuery] = useState(""), search = useRef<HTMLInputElement>(null), list = useRef<HTMLOListElement>(null);
  const terms = query.toLowerCase().trim().split(/\s+/), matches = entries.filter(e => terms.every(t => e.text.includes(t)));
  function browse(e: KeyboardEvent) {
    if (e.key === "Enter" && e.target === search.current && matches.length) { e.preventDefault(); select(matches[0].project); }
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    const links = [...list.current!.querySelectorAll("a")], i = links.indexOf(document.activeElement as HTMLAnchorElement);
    (links[i + (e.key === "ArrowDown" ? 1 : -1)] ?? search.current)?.focus();
  }
  return (
    <Dialog title="All projects" className="find" close={close}>
      <div onKeyDown={browse}>
        <div className="field">
          <Search size={20} strokeWidth={1.7} aria-hidden="true"/>
          <input ref={search} type="search" aria-label="Search projects" placeholder="Search by name, tool or topic" value={query} onChange={e => { setQuery(e.target.value); list.current!.scrollTop = 0; }}/>
          <span role="status">{matches.length} of {projects.length}</span>
          {query && <button type="button" aria-label="Clear search" onClick={() => { setQuery(""); search.current?.focus(); }}><X size={18}/></button>}
        </div>
        <ol ref={list}>
          {matches.map(({ project: p }) => (
            <li key={p.id}>
              <a href={`#${p.id}`} aria-current={p.id === current ? "location" : undefined} onClick={e => { if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); select(p); }}>
                <b>{p.title}</b><span>{p.category}</span><ArrowUpRight size={18} strokeWidth={1.6} aria-hidden="true"/>
              </a>
            </li>
          ))}
        </ol>
        {!matches.length && <p className="none">No projects match that.</p>}
      </div>
    </Dialog>
  );
}

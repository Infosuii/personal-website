import { ArrowLeft, ArrowUpRight } from "lucide-react";
import { useEffect, useRef, type CSSProperties, type MouseEvent, type ReactNode } from "react";
import type { Project } from "../projects";
import { about, Email, type Block } from "./about";
import { cvPath, linkedIn } from "./Mobile";

/** A sheet of paper beside the drawing. */
function Sheet({ id, title, back, shown, close, children }: { id: string; title: string; back: string; shown: boolean; close: (e?: MouseEvent) => void; children: ReactNode }) {
  const sheet = useRef<HTMLElement>(null);
  useEffect(() => {
    if (!shown) return;
    sheet.current!.scrollTop = 0;
    sheet.current!.focus({ preventScroll: true });
  }, [shown]);
  return (
    <article className="notes" ref={sheet} data-shown={shown} data-scroll inert={!shown} tabIndex={-1} aria-labelledby={`${id}-notes`}>
      <div className="notes-body">
        <button type="button" className="plain" onClick={close}><ArrowLeft size={17} aria-hidden="true"/> {back}</button>
        <h2 id={`${id}-notes`}>{title}</h2>
        {children}
      </div>
    </article>
  );
}

export function Notes({ project, shown, close }: { project: Project; shown: boolean; close: (e?: MouseEvent) => void }) {
  const t = project.technical!;
  return (
    <Sheet id={project.id} title={`How ${project.title} works`} back={`Back to ${project.title}`} shown={shown} close={close}>
      <p className="intro">{t.intro}</p>
      <ol className="flow" style={{ "--steps": t.flow.length } as CSSProperties}>
        {t.flow.map((s, i) => <li key={s.title} style={{ "--n": i } as CSSProperties}><h3>{s.title}</h3><p>{s.text}</p></li>)}
      </ol>
      <div className="sections">{t.sections.map(s => <section key={s.title}><h3>{s.title}</h3><p>{s.text}</p></section>)}</div>
      <dl className="facts">{t.facts.map(f => <div key={f.label}><dt>{f.label}</dt><dd>{f.value}</dd></div>)}</dl>
      <p className="stack">Built with {t.stack}. <a className="plain" href={project.url}>{project.linkLabel ?? "Read the code"} <ArrowUpRight size={15} aria-hidden="true"/></a></p>
    </Sheet>
  );
}

export const Blocks = ({ list, visit }: { list: Block[]; visit: (e: MouseEvent, id: string) => void }) => (
  <div className="sections">
    {list.map(b => <section key={b.title}><h3>{b.title}</h3><p>{b.text.map((t, i) => typeof t === "string" ? t : <a key={i} href={`#${t.id}`} onClick={e => visit(e, t.id)}>{t.text}</a>)}</p></section>)}
  </div>
);

export function AboutNotes({ shown, close, visit }: { shown: boolean; close: (e?: MouseEvent) => void; visit: (e: MouseEvent, id: string) => void }) {
  return (
    <Sheet id="about" title="A bit more about me" back="Back" shown={shown} close={close}>
      <p className="intro">{about.intro}</p>
      <Blocks list={about.blocks} visit={visit}/>
      <h2 className="second">How this site works</h2>
      <Blocks list={about.site} visit={visit}/>
      <div className="stack"><Email/><a className="plain" href={cvPath} target="_blank" rel="noopener">CV</a> <a className="plain" href={linkedIn}>LinkedIn</a></div>
    </Sheet>
  );
}

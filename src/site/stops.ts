import { film, filmed } from "../film/on";
import { projects, type Project } from "../projects";
import data from "../shores.json" with { type: "json" };

/** `scene` marks a finished one, `dark` a sky that needs light words. A project among the first six becomes a stop of its own once it is pinned to a finished scene. */
const shores = data as Record<string, { name: string; scene?: boolean; dark?: boolean }>;

const taken = new Set<string>();
export const main: Project[] = projects.slice(0, 6).filter(p => !!p.shore && (!film || filmed.includes(p.shore)) && !!shores[p.shore]?.scene && !taken.has(p.shore) && taken.add(p.shore));
export const others: Project[] = projects.filter(p => !main.includes(p));

export type Stop = { id: string; name: string; shore: string; light: boolean; project?: Project };
export const stops: Stop[] = [
  { id: "home", name: "Start", shore: "home", light: false },
  ...main.map(p => ({ id: p.id, name: p.title, shore: p.shore!, light: !!shores[p.shore!].dark, project: p })),
  ...(projects.length && (!film || filmed.includes("college")) ? [{ id: "more", name: "More", shore: "college", light: false }] : []),
  ...(film && !filmed.includes("about") ? [] : [{ id: "about", name: "About", shore: "about", light: false }]),
];
export const grove = stops.findIndex(s => s.id === "more");
/** One strip of paper each. The first is blank, kept for a project that isn't ready yet. */
export const strips = ["", ...others.map(p => p.title)].slice(0, 14);

export type Spot = { stop: number; pick: Project | null; read: boolean };

/** Every address the site answers to. */
export function spot(hash: string): Spot {
  const [id, page] = hash.replace(/^#/, "").split("/"), pick = grove < 0 ? null : others.find(p => p.id === id) ?? null;
  const stop = pick ? grove : id === "work" ? Math.min(1, stops.length - 1) : Math.max(0, stops.findIndex(s => s.id === id));
  return { stop, pick, read: page === "notes" && (stops[stop].id === "about" || !!stops[stop].project?.technical) };
}
export const address = ({ stop, pick, read }: Spot) => `#${pick?.id ?? stops[stop].id}${read ? "/notes" : ""}`;

import { projects, type Project } from "../projects";

export const clamp = (n: number) => Math.max(0, Math.min(1, n));
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export function ease(n: number) {
  const t = clamp(n);
  return t * t * (3 - 2 * t);
}

const motifs: [RegExp, string][] = [
  [/sport|athlet|nfl|football/, "arena"],
  [/bike|cycl/, "riders"],
  [/financ|invest|portfoli/, "scales"],
  [/forecast|predict/, "peaks"],
  [/simulat|econom|model/, "terraces"],
  [/time|clock|calendar/, "clocktower"],
  [/education|course|student|university/, "college"],
  [/water|hydro|environment/, "gorge"],
  [/robot|driv|car\b/, "pass"],
  [/market|shop|price/, "village"],
  [/developer|tool|collaborat/, "scaffold"],
  [/game|agent/, "beacons"],
];

function shore(project: Project) {
  if (project.shore) return project.shore;
  const subject = `${project.category} ${project.title} ${project.summary}`.toLowerCase();
  const match = motifs.find(([pattern]) => pattern.test(subject));
  if (match) return match[1];
  const seed = Array.from(project.id).reduce((n, ch) => (31 * n + ch.charCodeAt(0)) >>> 0, 0);
  return ["capital", "village", "gate", "gorge", "maple"][seed % 5];
}

export const shores = projects.length ? projects.map(shore) : ["capital"];

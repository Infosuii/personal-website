import catalogue from "../content/projects.json" with { type: "json" };

export const profile: string = "https://github.com/Infosuii";
export const number = (n: number): string => String(n).padStart(2, "0");

export type Project = {
  id: string;
  title: string;
  category: string;
  url: string;
  linkLabel?: string;
  summary: string;
  shore?: string;
  note?: string;
  status?: "Fork" | "Deprecated";
  slides: { src: string; caption: string; video?: string }[];
  demo?: string;
};

// `npm run projects -- check` validates the JSON before the build.
type Entry = Omit<Project, "slides"> & { slides?: Project["slides"] };
export const projects: Project[] = (catalogue as Entry[]).map(project => ({
  ...project,
  slides: project.slides ?? [],
}));

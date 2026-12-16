import { projects } from "./projects";

export type Chapter = "home" | "work" | "about";
export const last = Math.max(1, projects.length);
export const finish = last + 1;
export const bounded = (n: number) => Math.max(0, Math.min(finish, n));

export function destination(id: string) {
  if (id === "home") return 0;
  if (id === "about") return finish;
  if (id === "work") return 1;
  const index = projects.findIndex(p => p.id === id);
  return index < 0 ? undefined : index + 1;
}

// Native scroll distance is the timeline. The field and the homecoming each
// get a longer tracking shot; every other integer is a readable project.
export function measureRoute() {
  const start = document.getElementById("work")!.offsetTop;
  const end = document.getElementById("about")!.offsetTop;
  const leg = (end - start) / (last - 1 + 1.5);
  const landing = start + leg * (last - 1);
  return {
    start, end,
    position(y: number) {
      if (y < start) return Math.max(0, y / start);
      if (y < landing) return 1 + (y - start) / leg;
      return bounded(last + (y - landing) / (end - landing));
    },
    distance(page: number) {
      if (page < 1) return start * page;
      if (page <= last) return start + (page - 1) * leg;
      return landing + (page - last) * (end - landing);
    },
  };
}

export function visit(page: number, direct = false) {
  window.dispatchEvent(new CustomEvent("voyage", { detail: { page: bounded(page), direct } }));
}

// Keep the visible project's link shareable without adding a history entry for
// every stop the visitor passes on the way there.
export function reflectStop(chapter: Chapter, index: number) {
  const hash = location.hash.slice(1);
  if (chapter === "home" && !hash) return;
  if (chapter === "work" && index === 0 && hash === "work") return;
  const id = chapter === "work" ? projects[index]?.id ?? "work" : chapter;
  if (id !== hash) history.replaceState(history.state, "", `#${id}`);
}

// Integrate an over-the-shoulder camera with critically damped suspension.
// Exact exponential integration keeps the same coast on 60 and 144 Hz screens.
export function dolly(position: number, velocity: number, target: number, dt: number) {
  const crossing = Math.min(position, target) < 1 || Math.max(position, target) > last;
  const spring = crossing ? 3.45 : 4.15;
  const gap = position - target;
  const decay = Math.exp(-spring * dt);
  const impulse = (velocity + spring * gap) * dt;
  const next = target + (gap + impulse) * decay;
  const speed = (crossing ? .29 : .56) * Math.max(1, Math.abs(gap));
  const step = Math.min(speed * dt, Math.max(-speed * dt, next - position));
  if (Math.abs(gap) < .00015 && Math.abs(velocity) < .003) return [target, 0];
  return [bounded(position + step), Math.min(speed, Math.max(-speed, (velocity - spring * impulse) * decay))];
}

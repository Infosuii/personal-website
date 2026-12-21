import { projects } from "./projects";

export type Chapter = "home" | "work" | "about";
export const last = Math.max(1, projects.length);
export const finish = last + 1;
export const bounded = (n: number) => Math.max(0, Math.min(finish, n));

// Compare seconds per project locally, e.g. /?crossing=3.5#work.
const previewSeconds = typeof window !== "undefined" && import.meta.env.DEV
  ? Number(new URLSearchParams(window.location.search).get("crossing"))
  : 0;
const legSeconds = previewSeconds >= 1 && previewSeconds <= 12 ? previewSeconds : 3.75;

// Scale the scroll distance and camera suspension against the original 4.5s glide.
export const journeySpeed = 4.5 / legSeconds;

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
    start, end, leg,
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

export type Travel = "auto" | "shortcut" | "instant";

export function visit(page: number, travel: Travel = "auto") {
  window.dispatchEvent(new CustomEvent("voyage", { detail: { page: bounded(page), travel } }));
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

// Seconds per crossing. Wheel and touch travel at most as fast as the
// average speed of an arrow-key glide, even when the scroll target is far away.
export function crossingTime(from: number, to: number) {
  if (Math.min(from, to) < 1) return 2 * legSeconds;
  if (Math.max(from, to) > last) return 1.5 * legSeconds;
  return legSeconds;
}

// Integrate an over-the-shoulder camera with critically damped suspension.
// Exact exponential integration keeps the same coast on 60 and 144 Hz screens.
export function dolly(position: number, velocity: number, target: number, dt: number) {
  const spring = 3.6 * journeySpeed;
  const speed = 1 / crossingTime(position, target);
  const gap = position - target;
  velocity = Math.min(speed, Math.max(-speed, velocity));
  // At full pull, integrate drag towards cruise speed. Clipping the spring's
  // target each frame instead makes the boat slower on low-refresh screens.
  if (Math.abs(gap) > 2 * speed / spring) {
    const cruise = -Math.sign(gap) * speed;
    const next = cruise + (velocity - cruise) * Math.exp(-2 * spring * dt);
    const step = cruise * dt + (velocity - next) / (2 * spring);
    return [bounded(position + step), next];
  }
  if (Math.abs(gap) < .00015 && Math.abs(velocity) < .003) return [target, 0];
  const decay = Math.exp(-spring * dt);
  const impulse = (velocity + spring * gap) * dt;
  return [bounded(target + (gap + impulse) * decay), (velocity - spring * impulse) * decay];
}

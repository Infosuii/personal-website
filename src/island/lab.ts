import * as T from "three";
import { launch, Spring } from "./guide";
import { World, type View } from "./world";

// A bench for judging frames and flights without the page around them. Development only.
const canvas = document.querySelector("canvas")!;
const stops = (new URLSearchParams(location.search).get("stops") ?? "home,beacons").split(",");
const world = await World.create(canvas, stops, ["", "Futures Trading", "Chess960", "Mandate", "Self Driving Car", "Frontline", "Iris", "Rush Threat Explorer", "UCL Moodle MCP", "Tech Price Watch"], () => {});
let size = "";
function fit(w: number, h: number) {
  if (size !== `${w}x${h}`) { size = `${w}x${h}`; world.resize(w, h, 1); }
  canvas.style.cssText = `display:block;width:${w}px;height:${h}px`;
}
const view = (o: Partial<View>): View => ({ dt: 1 / 60, page: 0, goal: o.page ?? 0, stage: stops.map(() => 1), still: false, veil: 0, ink: false, read: false, ...o });

function look(o: Partial<View> & { w: number; h: number; warm?: number }) {
  fit(o.w, o.h);
  const v = view(o);
  if (o.page === Math.round(o.page ?? 0)) world.cut(o.page ?? 0);
  for (let i = 0; i < (o.warm ?? 60); i++) world.update(v);
  world.render(v);
  const { calls, triangles } = world.renderer.info.render;
  return { calls, triangles };
}

/** Flies between two stops at 60 frames a second and lays the asked-for moments out as a contact sheet. */
function film(o: { from: number; to: number; at: number[]; w: number; h: number; cols?: number; turnAt?: number; ink?: boolean; tile?: number }) {
  const cols = o.cols ?? 4, tw = o.tile ?? 480, th = Math.round(tw * o.h / o.w), sheet = document.createElement("canvas"), g = sheet.getContext("2d")!;
  sheet.width = cols * tw; sheet.height = Math.ceil(o.at.length / cols) * th;
  canvas.style.display = "none";
  size = ""; world.resize(o.w, o.h, 1); size = "film";
  world.cut(o.from);
  let page = o.from, goal = o.to, shot = 0;
  const pace = new Spring();
  const stage: number[] = stops.map((_, i) => i === o.from ? 1 : 0), k = Math.min(o.from, o.to), marks: string[] = [];
  for (let i = 0; i < 90; i++) world.update(view({ page, goal: page, stage, ink: o.ink }));
  const was = new T.Vector3(), step = new T.Vector3(), last = new T.Vector3(), face = new T.Quaternion(), turn: number[] = [], jolt: number[] = [];
  was.copy(world.camera.position); face.copy(world.camera.quaternion);
  const end = Math.max(...o.at);
  for (let f = 1; f / 60 <= end + 1e-6; f++) {
    if (o.turnAt && f === Math.round(o.turnAt * 60)) goal = o.from;
    if (page !== goal) {
      const before = page;
      pace.step(Math.sign(goal - page), launch, 1 / 60);
      page += pace.x / 60 / world.seconds(k);
      if (Math.sign(goal - before) === Math.sign(pace.x) && (goal - before) * (goal - page) <= 0) { page = goal; pace.set(0); }
      page = Math.min(k + 1, Math.max(k, page));
    }
    const act = world.act(Math.round(page));
    if (act !== undefined) stage[Math.round(page)] = act; else if (page === goal) stage[page] = Math.min(1, stage[page] + 1 / 300);
    const v = view({ page, goal, stage, ink: o.ink });
    world.update(v);
    const p = world.camera.position, q = world.camera.quaternion;
    step.subVectors(p, was).multiplyScalar(60);
    if (f > 2) { jolt.push(step.distanceTo(last) * 60); turn.push(face.angleTo(q) * 60 * 57.3); }
    last.copy(step); was.copy(p); face.copy(q);
    if (Math.abs(f / 60 - o.at[shot]) < 1 / 119) {
      world.draw(v);
      const x = shot % cols * tw, y = Math.floor(shot / cols) * th;
      g.drawImage(canvas, x, y, tw, th);
      g.fillStyle = "#fff"; g.font = "13px sans-serif"; g.fillText(`${o.at[shot]}s  p${page.toFixed(2)}`, x + 8, y + 18);
      marks.push(`${o.at[shot]}:${step.length().toFixed(0)}m/s`);
      shot++;
    }
  }
  document.querySelector("#sheet")?.remove();
  sheet.id = "sheet"; sheet.style.cssText = "position:absolute;left:0;top:0";
  document.body.append(sheet);
  const top = (a: number[]) => { const i = a.indexOf(Math.max(...a)); return `${a[i].toFixed(0)} at ${((i + 3) / 60).toFixed(1)}s`; };
  const every = (a: number[]) => Array.from({ length: Math.floor(a.length / 30) }, (_, i) => Math.round(Math.max(...a.slice(i * 30, i * 30 + 30)))).join(" ");
  return { turns: every(turn), turnDegPerSec: top(turn), accel: top(jolt), marks: marks.join(" "), w: sheet.width, h: sheet.height };
}
/** The same ride in numbers, twice a second: how fast everything moves and where the guide sits in the picture. */
function plot(o: { from: number; to: number; seconds?: number; turnAt?: number }) {
  world.resize(1440, 900, 1); size = "plot";
  world.cut(o.from);
  let page = o.from, goal = o.to; const pace = new Spring(), k = Math.min(o.from, o.to), stage: number[] = stops.map((_, i) => i === o.from ? 1 : 0), rows: string[] = [];
  for (let i = 0; i < 120; i++) world.update(view({ page, goal: page, stage }));
  const was = world.camera.position.clone(), v = new T.Vector3(), last = new T.Vector3(), q = world.camera.quaternion.clone(), g = new T.Vector3(), gv = new T.Vector3(), dir = new T.Vector3();
  let top = { turn: 0, accel: 0, speed: 0 }, peak = { turn: 0, accel: 0, speed: 0 };
  const guide = (world as unknown as { guides: { at: T.Vector3; bank: { x: number }; speed: number }[] }).guides[k];
  g.copy(guide.at);
  const sites = [...(world as unknown as { sites: Map<number, { blocks: [number, number, number][] }> }).sites.values()].flatMap(s => s.blocks);
  let near = 99, when = 0, jolt = 0, gap = 99, highest = -99, bottom = 99;
  for (let f = 1; f <= (o.seconds ?? 17) * 60; f++) {
    if (o.turnAt && f === Math.round(o.turnAt * 60)) goal = o.from;
    if (page !== goal) {
      const before = page;
      pace.step(Math.sign(goal - page), launch, 1 / 60);
      page += pace.x / 60 / world.seconds(k);
      if (Math.sign(goal - before) === Math.sign(pace.x) && (goal - before) * (goal - page) <= 0) { page = goal; pace.set(0); }
      page = Math.min(k + 1, Math.max(k, page));
    }
    world.update(view({ page, goal, stage }));
    const p = world.camera.position;
    v.subVectors(p, was).multiplyScalar(60);
    highest = Math.max(highest, p.y); bottom = Math.min(bottom, p.y);
    if (f > 1) {
      const turn = q.angleTo(world.camera.quaternion) * 60 * 57.3, accel = v.distanceTo(last) * 60, speed = v.length();
      top = { turn: Math.max(top.turn, turn), accel: Math.max(top.accel, accel), speed: Math.max(top.speed, speed) };
      peak = { turn: Math.max(peak.turn, turn), accel: Math.max(peak.accel, accel), speed: Math.max(peak.speed, speed) };
      if (accel === peak.accel) jolt = f / 60;
    }
    for (const [x, z, r] of sites) { const d = Math.hypot(p.x - x, p.z - z) - r; if (d < near) { near = d; when = f / 60; } }
    gap = Math.min(gap, p.y - Math.max(0, (world as unknown as { land: { at(x: number, z: number): number } }).land.at(p.x, p.z)));
    last.copy(v); was.copy(p); q.copy(world.camera.quaternion);
    gv.subVectors(guide.at, g).multiplyScalar(60); g.copy(guide.at);
    if (f % 30 === 0) {
      const n = guide.at.clone().project(world.camera), ahead = world.camera.getWorldDirection(dir).dot(guide.at.clone().sub(p));
      rows.push(`${(f / 60).toFixed(1)}s p${page.toFixed(2)} cam ${top.speed.toFixed(1)}m/s turn ${top.turn.toFixed(0)} acc ${top.accel.toFixed(1)} h${gap.toFixed(1)} | guide ${ahead > 0 ? `x${n.x.toFixed(2)} y${n.y.toFixed(2)}` : "behind"} d${guide.at.distanceTo(p).toFixed(0)} ${gv.length().toFixed(1)}m/s bank ${(guide.bank.x * 57.3).toFixed(0)} fov ${world.camera.fov.toFixed(0)}`);
      top = { turn: 0, accel: 0, speed: 0 }; gap = 99;
    }
  }
  return `peak ${peak.speed.toFixed(1)} m/s, ${peak.turn.toFixed(0)} deg/s, ${peak.accel.toFixed(1)} m/s2 at ${jolt.toFixed(1)}s, climb ${(highest - bottom).toFixed(1)} m, nearest obstacle ${near.toFixed(1)} at ${when.toFixed(1)}s\n` + rows.join("\n");
}
Object.assign(window, { look, film, plot, world, T, ready: true });

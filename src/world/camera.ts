import * as T from "three";
import { last } from "../route";
import { mix, smooth } from "./shared";
import type { Frame } from "./stage";
import { clamp } from "./voyage";

export const lakeLevel = -10.8;
export const stride = 46;
export const island = (last - 1) * stride + 61;

// Each key contains time, eye position, yaw, pitch and vertical FOV.
// Non-uniform Hermite tangents carry the camera through each mark without
// slowing to a stop at every change of direction.
type Key = [number, number, number, number, number, number, number];
function track(keys: Key[], t: number) {
  let i = 0;
  while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[i], c = keys[i + 1], d = keys[Math.min(keys.length - 1, i + 2)];
  const span = c[0] - b[0];
  const u = clamp((t - b[0]) / span);
  const v = 1 - u;
  return b.map((start, j) => {
    const before = i === 0 ? 0 : (c[j] - a[j]) * span / (c[0] - a[0]);
    const after = c === d ? 0 : (d[j] - b[j]) * span / (d[0] - b[0]);
    return mix(start, c[j], u*u*(1 + 2*v)) + u*v*(v*before - u*after);
  });
}

function opening(aspect: number, fov: number): Key[] {
  const portrait = aspect <= 1;
  const h = portrait ? Math.max(28, 19.4 / aspect) : Math.max(18.25, 33.9 / aspect);
  const x = portrait ? -(aspect < .69 ? .052 : .073) * h * aspect - .63 : -.204 * h * aspect - .65;
  const wide = portrait ? Math.max(67, fov*.89) : Math.max(49, fov);
  const distance = h / .674;
  const extra = Math.max(0, distance - 30);
  const deck = lakeLevel + 6.57;
  return [
    [0,    x, h * (portrait ? .177 : .161), distance, 0, 0, 37.25],
    [.16, mix(x, -6.2, .16), 1.99+extra*.083, distance*.796, .027, -.025, mix(37.25,wide,.16)],
    [.30, portrait ? -3.66 : -6.62, .52+extra*.019, 16.7+extra*.288, .098, -.008, mix(37.25,wide,.46)],
    [.42, portrait ? -4.4 : -5.34, .85, 10.24+extra*.078, .152, .024, mix(37.25,wide,.77)],
    [.515, -4.12, 1.57, 6.13, .15, .026, wide],
    [.595, -3.59, 1.76, 2.98, .098, -.012, wide],
    [.665, -3.28, 1.35, -.13, .067, -.048, wide],
    [.75, -2.94, -.12, -4.03, .064, -.064, mix(wide,fov,.28)],
    [.84, -2.04, deck+1.88, -8.33, .046, -.046, mix(wide,fov,.63)],
    [.93, -.68, deck+.39, -11.18, .016, -.014, mix(wide,fov,.92)],
    [1, 0, deck, -12, 0, 0, fov],
  ];
}

// Round off the ends of the channel without easing at every project.
function channel(page: number) {
  const end = last - 1;
  const s = Math.max(0, Math.min(end, page - 1));
  const d = Math.min(s, end - s);
  if (d >= .18) return s;
  const t = d / .18;
  const eased = d*t*(2-t);
  return s < end/2 ? eased : end - eased;
}

// A slightly meandering course makes the boat turn into and out of each reach.
export function sailPath(page: number) {
  const s = channel(page);
  const departure = smooth(.56, 1, page);
  const land = smooth(last, last + 1, page);
  const x = stride*s - 2.2 + departure*(1.25+2.42*departure) + 47.4*land;
  const bend = 1.87*Math.sin(s*1.87) - .77*Math.sin(3.91*s);
  const z = mix(-38.5+11*(1-departure)**2+bend,-51.4,land);
  const dz = (3.497*Math.cos(s*1.87) - 3.011*Math.cos(s*3.91)) / stride;
  const castOff = Math.atan2(22*(1-departure),1.25+4.84*departure);
  const heading = mix(castOff-Math.atan(dz)*departure,.24,smooth(0,.28,land));
  return { x, z, heading };
}

export function cinematography(camera: T.PerspectiveCamera) {
  let aspect = 0, entry: Key[] = [], scale = 1, fov = 0;
  return (f: Frame) => {
    const portrait = camera.aspect <= 1;
    if (aspect !== camera.aspect) {
      aspect = camera.aspect;
      scale = portrait ? Math.min(.54, aspect * .97) : Math.min(1, aspect * .825);
      fov = T.MathUtils.radToDeg(2 * Math.atan(.428 / scale));
      entry = opening(aspect, fov);
    }
    const { page, time } = f;
    const s = channel(page);
    const land = smooth(last, last + 1, page);
    const enter = smooth(.695, .978, page);
    const pan = f.x - .5, tilt = f.y - .5;
    const swing = Math.sin(1.68*s);
    const swell = Math.sin(time*.74 + s*2);
    const centre = portrait ? .618 : .733;
    const aim = centre - 15 * scale / (58 * .856 * aspect);
    // Leave a full berth between the last line of copy and the island even on
    // near-square landscape screens.
    const endFov = Math.max(portrait ? 73 : 40, T.MathUtils.radToDeg(2*Math.atan((portrait ? .377 : .56)/aspect)));
    const berth = (portrait ? .61 : .756) - 11/(42*2*Math.tan(T.MathUtils.degToRad(endFov/2))*aspect);
    const harbour = mix(mix(.5, aim, enter),berth,land);
    let x, y, z, yaw, pitch, lens;
    if (page < 1) {
      [,x,y,z,yaw,pitch,lens] = track(entry,page);
    } else {
      x = stride*s - .74*swing;
      y = lakeLevel + 6.57 + .49*Math.sin(1.69*s);
      z = -12 + .87*swing;
      yaw = .023*swing;
      pitch = 0;
      lens = fov - 1.4*swing;
      if (land > 0) {
        const arc = Math.sin(Math.PI*land);
        x = mix(x,island-11,land) - 2.7*arc;
        y = mix(y,lakeLevel+5.87,land) - 1.28*arc;
        z = mix(z,-15,land) - 3.6*arc;
        yaw = mix(yaw,0,land) + .052*arc;
        lens = mix(lens,endFov,land);
      }
    }
    const amplitude = 1 - .72*smooth(.17,.37,page) + .76*enter;
    camera.position.set(x+pan*.82*amplitude, y+tilt*.4*amplitude+.058*swell*enter, z);
    camera.rotation.set(pitch - tilt*.018*amplitude, -yaw + pan*.039*amplitude, 0, "YXZ");
    camera.fov = lens;
    camera.updateProjectionMatrix();
    const horizon = mix(mix(.5, portrait ? .235 : .471, enter), portrait ? .26 : .531, land);
    // Shift the principal point instead of pitching down to make room for copy.
    // Vertical pillars and the mast stay upright even on a tall phone.
    camera.projectionMatrix.elements[8] = 1 - 2*harbour;
    camera.projectionMatrix.elements[9] = 2*horizon - 1;
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    camera.updateMatrixWorld();
    const bankAngle = Math.atan2(camera.position.y-lakeLevel, camera.position.z+70);
    const shore = horizon + Math.tan(camera.rotation.x+bankAngle)/(2*Math.tan(lens*Math.PI/360));
    return { s, land, scale, yaw, horizon: mix(horizon,shore-.13*scale,smooth(.28,.73,page)), shore };
  };
}

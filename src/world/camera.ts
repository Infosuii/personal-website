import * as T from "three";
import { last } from "../route";
import { mix, smooth } from "./shared";
import type { Frame } from "./stage";
import { clamp } from "./voyage";

export const lakeLevel = -2.35;
export const stride = 46;
export const island = (last - 1) * stride + 61;

// Each key contains time, eye position, yaw, pitch, roll and vertical FOV.
// Non-uniform Hermite tangents carry the camera through each mark without
// slowing to a stop at every change of direction.
type Key = [number, number, number, number, number, number, number, number];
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
  const wide = portrait ? 78 : 57;
  return [
    [0,    x,        h * (portrait ? .177 : .161), h / .674, 0, 0, 0, 37.25],
    [.155, x - 1.15, 1.61, h * 1.114,  .082, -.068, -.027, 44],
    [.30, -6.34, .64,  16.3, .169, -.014, -.052, wide - 6],
    [.425,-4.22, .94,   8.6, .181,  .064, -.027, wide],
    [.54, -2.97, 1.34,  3.1, .092,  .078,  .035, wide + 4],
    [.63, -2.83, 1.33,  -.6, .022, -.028,  .061, wide + 5],
    [.72, -3.73,  .54, -5.8, .154, -.094,  .032, wide + 1],
    [.81, -4.1,   .32,-10.4, .308,  .022, -.041, wide - 4],
    [.90, -2.25, 2.02,-12.7, .157,  .029, -.028, mix(fov, wide, .29)],
    [1,    0,    4.22,-12.0, 0, 0, 0, fov],
  ];
}

// A slightly meandering course makes the boat turn into and out of each reach.
export function sailPath(page: number) {
  const s = Math.max(0, Math.min(last - 1, page - 1));
  const departure = smooth(.59, 1, page);
  const land = smooth(last, last + 1, page);
  const x = stride*s + mix(-1.55, 1.47, departure) + 66.2*land;
  const bend = 2.34*Math.sin(s*2.14) - 1.36*Math.sin(4.33*s);
  const z = mix(mix(-20, -38.5, departure) + bend,-52,land);
  const dz = (5.01*Math.cos(s*2.14) - 5.89*Math.cos(s*4.33)) / stride;
  const heading = mix(mix(1.02, -Math.atan(dz), smooth(.64,.958,page)),.29,land);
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
    const s = Math.min(last - 1, Math.max(0, page - 1));
    const land = smooth(last, last + 1, page);
    const enter = smooth(.78, 1, page);
    const pan = f.x - .5, tilt = f.y - .5;
    const swing = Math.sin(2.48*s);
    const turn = Math.sin(2*Math.PI*s);
    const swell = Math.sin(time*.74 + s*2);
    const azimuth = enter * (1-land) * (.047*swing + .046*turn);
    const centre = portrait ? .618 : .733;
    const aim = centre - 15 * scale / (58 * .856 * aspect);
    const harbour = mix(.5, aim, enter);
    const travel = Math.min(1, Math.abs(f.velocity) * 1.4);
    let x, y, z, yaw, pitch, roll, lens;
    if (page < 1) {
      [,x,y,z,yaw,pitch,roll,lens] = track(entry,page);
    } else {
      x = stride*s - 1.1*swing + 1.56*turn - 1.15*f.velocity;
      y = 4.22 + 1.18*Math.sin(2.13*s) + .64*turn + .072*swell*enter;
      z = -12 + .92*swing - 1.25*turn;
      yaw = azimuth;
      pitch = -.009*turn;
      roll = -.021*turn*travel - .005*swing;
      lens = fov - 2.5*swing + 2.3*turn;
      if (land > 0) {
        const arc = Math.sin(Math.PI*land);
        x = mix(x,island-11.2,land) - arc*8;
        y = mix(y,portrait ? 4.1 : 3.25,land) - 2.3*arc;
        z = mix(z,-19,land) - 4*arc;
        yaw = mix(yaw,.282,land) + .205*arc;
        pitch = mix(pitch,0,land);
        roll = mix(roll,0,land) - .033*arc;
        lens = mix(lens,portrait ? 77 : 40,land);
      }
    }
    const amplitude = 1 - .74*smooth(.17,.37,page) + enter;
    camera.position.set(x+pan*.82*amplitude, y+tilt*.4*amplitude, z);
    camera.rotation.set(pitch - tilt*.018*amplitude, -yaw + pan*.039*amplitude, roll, "YXZ");
    camera.fov = lens;
    camera.updateProjectionMatrix();
    const horizon = mix(mix(.5, portrait ? .235 : .471, enter), portrait ? .26 : .531, land);
    // Shift the principal point instead of pitching down to make room for copy.
    // Vertical pillars and the mast stay upright even on a tall phone.
    camera.projectionMatrix.elements[8] = 1 - 2*mix(harbour,portrait ? .555 : .714,land);
    camera.projectionMatrix.elements[9] = 2*horizon - 1;
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    camera.updateMatrixWorld();
    return { s, land, scale, yaw, horizon: horizon + Math.tan(pitch)/(2*Math.tan(lens*Math.PI/360)) };
  };
}

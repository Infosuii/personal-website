import * as T from "three";
import { mix, shared, smooth } from "./globals";
import { skyUniforms } from "./sky";
import { grade } from "./post";

/** One hour of one day. Colours are display hex, converted to linear light when parsed. */
export type Hour = {
  /** Degrees. Azimuth is relative to where the camera looks: 0 is straight ahead. */
  sun: [azimuth: number, elevation: number];
  light: string; power: number;
  zenith: string; horizon: string; glow: string;
  sky: [curve: number, glowWidth: number, glowStrength: number];
  night?: number;
  ambient: string; bounce: string; fill?: number;
  fog: string; mist: [density: number, falloff: number, base: number, haze: number];
  cloud: [cover: number, softness: number, amount: number]; cloudLit: string; cloudDark: string;
  disc: [radius: number, edge: number, strength: number, halo: number]; discColor: string;
  exposure?: number;
  /** Shadow tint, highlight tint, contrast, saturation. */
  lift?: string; gain?: string; contrast?: number; saturation?: number;
  bloom?: number; rays?: number; wind?: number;
  /** Which ink the interface uses on top of this sky. */
  ink: "light" | "dark";
};

/** The same place on paper: a blank sky, neutral light, and mist that lets the distance go. */
export function inkHour(h: Hour): Hour {
  const dark = h.ink === "light", red = h.disc[0] > .06;
  return {
    ...h, light: "#ffffff", power: dark ? .95 : 1.05, zenith: "#e9e7df", horizon: "#fbf9f1", glow: "#fffdf6", sky: [1.5, 3, .5], night: 0,
    ambient: "#f4f4f0", bounce: "#6f6f6a", fill: dark ? .3 : .34, fog: "#fbf9f1", mist: [h.mist[0] * .8, h.mist[1] * 1.5, h.mist[2], .00052],
    cloud: [h.cloud[0], h.cloud[1], h.cloud[2] * .4], cloudLit: "#fdfbf4", cloudDark: dark ? "#a3a39b" : "#c9c9c1",
    disc: red ? [h.disc[0], h.disc[1], .8, 0] : [h.disc[0], h.disc[1], 0, 0], discColor: "#e02a12",
    exposure: 1.1, contrast: 1, saturation: 1, bloom: .1, rays: 0, ink: "dark",
  };
}

type Light = { v: Float64Array; sun: T.Vector3 };
const c = new T.Color();
const rgb = (hex: string, k = 1) => c.set(hex).multiplyScalar(k).toArray();

export function parse(h: Hour, heading: number): Light {
  const a = heading + h.sun[0] * Math.PI / 180, e = h.sun[1] * Math.PI / 180;
  const fill = h.fill ?? 1;
  return {
    sun: new T.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)),
    v: Float64Array.from([
      ...rgb(h.light, h.power), ...rgb(h.zenith), ...rgb(h.horizon), ...rgb(h.glow), // 0
      ...h.sky, h.night ?? 0, // 12
      ...rgb(h.ambient, fill), ...rgb(h.bounce, fill), ...rgb(h.fog), ...h.mist, // 16
      ...h.cloud, 0, ...rgb(h.cloudLit), ...rgb(h.cloudDark), // 29
      ...h.disc, ...rgb(h.discColor), // 39
      h.exposure ?? 1, ...rgb(h.lift ?? "#000"), ...rgb(h.gain ?? "#fff"), h.contrast ?? 1, h.saturation ?? 1, // 46
      h.bloom ?? .5, h.rays ?? .5, h.wind ?? .6, // 55
    ]),
  };
}

export const blank = (): Light => ({ v: new Float64Array(58), sun: new T.Vector3(0, 1, 0) });

export function blend(out: Light, a: Light, b: Light, t: number) {
  for (let i = 0; i < out.v.length; i++) out.v[i] = mix(a.v[i], b.v[i], t);
  // Swing the sun around the horizon, never through the ground.
  const ea = Math.asin(a.sun.y), eb = Math.asin(b.sun.y), aa = Math.atan2(a.sun.x, a.sun.z);
  let turn = Math.atan2(b.sun.x, b.sun.z) - aa;
  turn -= Math.round(turn / (Math.PI * 2)) * Math.PI * 2;
  const e = mix(ea, eb, t), az = aa + turn * t;
  out.sun.set(Math.sin(az) * Math.cos(e), Math.sin(e), Math.cos(az) * Math.cos(e));
}

/** Sunset into moonlight. One sinks and fades before the other brightens, so the sun never climbs back up as a moon. */
export function nightfall(out: Light, a: Light, b: Light, t: number) {
  const ea = Math.asin(a.sun.y), eb = Math.asin(b.sun.y), low = 2.2 * Math.PI / 180, down = smooth(0, .42, t), up = smooth(.5, .92, t);
  blend(out, a, b, smooth(.06, .82, t));
  const aa = Math.atan2(a.sun.x, a.sun.z), turn = Math.atan2(b.sun.x, b.sun.z) - aa, az = aa + Math.atan2(Math.sin(turn), Math.cos(turn)) * smooth(.3, .66, t);
  const e = t < .5 ? mix(ea, low, down) : mix(low, eb, up);
  out.sun.set(Math.sin(az) * Math.cos(e), Math.sin(e), Math.cos(az) * Math.cos(e));
  const light = 1 - .86 * smooth(.16, .44, t) * (1 - smooth(.58, .95, t)), disc = 1 - smooth(.24, .42, t) * (1 - smooth(.86, 1, t));
  for (let i = 0; i < 3; i++) out.v[i] *= light;
  out.v[41] *= disc; out.v[42] *= disc;
}

export function apply({ v, sun }: Light, drift: number) {
  shared.uSunDir.value.copy(sun);
  shared.uSunColor.value.fromArray(v, 0);
  shared.uZenith.value.fromArray(v, 3);
  shared.uHorizon.value.fromArray(v, 6);
  shared.uGlow.value.fromArray(v, 9);
  shared.uSkyShape.value.fromArray(v, 12);
  shared.uSkyAmb.value.fromArray(v, 16);
  shared.uGroundAmb.value.fromArray(v, 19);
  shared.uFogTint.value.fromArray(v, 22);
  shared.uFog.value.fromArray(v, 25);
  skyUniforms.uCloud.value.fromArray(v, 29).setW(drift);
  skyUniforms.uCloudLit.value.fromArray(v, 33);
  skyUniforms.uCloudDark.value.fromArray(v, 36);
  skyUniforms.uDisc.value.fromArray(v, 39);
  skyUniforms.uDiscColor.value.fromArray(v, 43);
  grade.uExposure.value = v[46];
  grade.uLift.value.fromArray(v, 47);
  grade.uGain.value.fromArray(v, 50);
  grade.uTone.value.set(v[53], v[54], v[55], v[56]);
  return v[57];
}

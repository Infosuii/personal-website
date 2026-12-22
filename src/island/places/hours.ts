import type { Hour } from "../palette";

/** Each place keeps its own hour. Neighbours are chosen to contrast. */
export const hours = {
  field: {
    sun: [-1.2, 11], light: "#ffc587", power: 3, zenith: "#2a6f9c", horizon: "#d3e0d8", glow: "#ffcb8c", sky: [1.9, 6, .9],
    ambient: "#a3aab6", bounce: "#544a38", fill: .6, fog: "#b4c0c0", mist: [.0058, .1, 3, .0004],
    cloud: [.52, .24, .8], cloudLit: "#fff3dc", cloudDark: "#8fa9ba", disc: [.021, .003, 12, .75], discColor: "#ffd090",
    exposure: .84, contrast: 1.3, saturation: 1.12, bloom: .5, rays: .55, wind: .66, ink: "dark",
  },
  redDusk: {
    sun: [3, 8.5], light: "#ff8352", power: 1.7, zenith: "#0b0e1a", horizon: "#7a2c26", glow: "#ff5c26", sky: [1.9, 7, .7],
    ambient: "#56608a", bounce: "#221c26", fill: .56, fog: "#432a33", mist: [.0075, .085, 3, .0005],
    cloud: [.42, .34, .92], cloudLit: "#b8432c", cloudDark: "#1c1522", disc: [.105, .002, 1.7, .3], discColor: "#ff4a18",
    exposure: .95, contrast: 1.2, saturation: 1.08, bloom: .5, rays: .32, wind: .82, ink: "light",
  },
  blueHour: {
    sun: [38, 10], light: "#8fb0e8", power: .62, zenith: "#0c1a38", horizon: "#4d6d92", glow: "#e39a6c", sky: [1.9, 5, .62], night: .55,
    ambient: "#4a6596", bounce: "#1f2434", fill: .5, fog: "#2f4566", mist: [.0095, .09, 3, .0006],
    cloud: [.5, .3, .6], cloudLit: "#7a86ab", cloudDark: "#1c2a48", disc: [.02, .003, 0, .2], discColor: "#ffb98a",
    exposure: 1.18, contrast: 1.14, saturation: 1.12, bloom: .85, rays: .15, wind: .42, ink: "light",
  },
  goldNoon: {
    sun: [-58, 19], light: "#ffd08a", power: 3.3, zenith: "#2f7cae", horizon: "#d8e3da", glow: "#ffe0a0", sky: [2, 2.4, .75],
    ambient: "#87a9c8", bounce: "#6a5122", fill: .6, fog: "#d9dcc9", mist: [.0046, .08, 4, .00036],
    cloud: [.54, .22, .9], cloudLit: "#fffaf0", cloudDark: "#9fb6c8", disc: [.02, .003, 9, .4], discColor: "#fff0cc",
    exposure: .84, contrast: 1.24, saturation: 1.14, bloom: .42, rays: .3, wind: .58, ink: "dark",
  },
  rain: {
    sun: [24, 34], light: "#a9bfc4", power: .55, zenith: "#2b3a40", horizon: "#6f8586", glow: "#8fa5a2", sky: [2.2, 2, .4],
    ambient: "#5f7a80", bounce: "#1f2a26", fill: .62, fog: "#5b7072", mist: [.018, .07, 3, .0011],
    cloud: [.3, .5, 1], cloudLit: "#8da0a2", cloudDark: "#3c4b50", disc: [.02, .02, 0, .1], discColor: "#c4d4d4",
    exposure: 1.24, contrast: 1.12, saturation: .96, bloom: .8, rays: .1, wind: .9, ink: "light",
  },
  starry: {
    sun: [-32, 22], light: "#8ea6dc", power: .42, zenith: "#040914", horizon: "#152a46", glow: "#1e3a58", sky: [1.5, 3, .5], night: 1,
    ambient: "#2d4470", bounce: "#120f14", fill: .42, fog: "#12233a", mist: [.0065, .1, 1, .0006],
    cloud: [.62, .3, .35], cloudLit: "#2f4566", cloudDark: "#0a1424", disc: [.017, .0015, 2.6, .22], discColor: "#dfe8ff",
    exposure: 1.3, contrast: 1.14, saturation: 1.1, bloom: .62, rays: .1, wind: .26, ink: "light",
  },
  paleMorning: {
    sun: [-58, 24], light: "#fff0d8", power: 2.2, zenith: "#8fb4c4", horizon: "#e8ebe4", glow: "#fff2da", sky: [2.4, 2.4, .6],
    ambient: "#a5bccb", bounce: "#7a7a6a", fill: .85, fog: "#e2e6e0", mist: [.012, .09, 3, .0008],
    cloud: [.56, .3, .6], cloudLit: "#ffffff", cloudDark: "#c2cdd2", disc: [.02, .003, 5, .3], discColor: "#fff6e2",
    exposure: .84, contrast: 1.12, saturation: 1.02, bloom: .4, rays: .3, wind: .3, ink: "dark",
  },
  alpine: {
    sun: [28, 14], light: "#ffe9d0", power: 2.3, zenith: "#2f6896", horizon: "#c6dcea", glow: "#fff0dc", sky: [2, 3, .75],
    ambient: "#86aed6", bounce: "#8fa3b8", fill: .8, fog: "#cfe0ec", mist: [.009, .06, 5, .0005],
    cloud: [.55, .26, .7], cloudLit: "#ffffff", cloudDark: "#a7bfd2", disc: [.02, .002, 11, .6], discColor: "#fff4e0",
    exposure: .8, contrast: 1.18, saturation: 1.06, bloom: .55, rays: .5, wind: .85, ink: "dark",
  },
  seaSunset: {
    sun: [7, 5.5], light: "#ff9a6a", power: 2.2, zenith: "#41557e", horizon: "#f2a486", glow: "#ff8a52", sky: [1.8, 2.6, .9],
    ambient: "#8c84ac", bounce: "#5a3f44", fill: .62, fog: "#d29a92", mist: [.006, .1, 0, .00048],
    cloud: [.47, .3, .85], cloudLit: "#ffb08c", cloudDark: "#6a5f86", disc: [.042, .002, 5, .5], discColor: "#ff9c66",
    exposure: .98, contrast: 1.18, saturation: 1.14, bloom: .6, rays: .32, wind: .34, ink: "light",
  },
  riverSunset: {
    sun: [9, 6.4], light: "#ff9c62", power: 2.9, zenith: "#2f5796", horizon: "#f0b594", glow: "#ff8a4a", sky: [2.3, 4.6, .85],
    ambient: "#7f8fbe", bounce: "#5a4646", fill: .7, fog: "#c9a3a6", mist: [.0058, .13, 0, .00046],
    cloud: [.43, .28, .95], cloudLit: "#ffb48e", cloudDark: "#6b6796", disc: [.04, .002, 6, .5], discColor: "#ffb074",
    exposure: .92, contrast: 1.22, saturation: 1.12, bloom: .55, rays: .5, wind: .4, ink: "dark",
  },
  autumnMist: {
    sun: [-27, 19], light: "#ffd9a0", power: 2.5, zenith: "#8aa0a0", horizon: "#e2d6b4", glow: "#ffd592", sky: [2.2, 2.4, .8],
    ambient: "#93a3a0", bounce: "#6a4a1c", fill: .66, fog: "#dccda2", mist: [.02, .075, 4, .0009],
    cloud: [.5, .34, .6], cloudLit: "#fff2d2", cloudDark: "#b3b5a4", disc: [.022, .003, 7, .5], discColor: "#ffe6b4",
    exposure: .88, contrast: 1.18, saturation: 1.16, bloom: .55, rays: .75, wind: .5, ink: "dark",
  },
  violetDusk: {
    sun: [-24, 7], light: "#c493c4", power: .8, zenith: "#1a1a3e", horizon: "#8a5f8c", glow: "#f29a86", sky: [1.7, 3.4, .8], night: .3,
    ambient: "#6a5f98", bounce: "#2a2030", fill: .5, fog: "#4d3f66", mist: [.013, .1, 3, .0007],
    cloud: [.46, .32, .8], cloudLit: "#d98a98", cloudDark: "#33305a", disc: [.02, .003, 0, .3], discColor: "#ffb49a",
    exposure: 1.14, contrast: 1.14, saturation: 1.1, bloom: .85, rays: .2, wind: .34, ink: "light",
  },
  goldLeaf: {
    sun: [-20, 16], light: "#ffdf9c", power: 2.4, zenith: "#c99a3e", horizon: "#f3d58c", glow: "#ffe6a4", sky: [1.6, 1.8, .7],
    ambient: "#c4ac78", bounce: "#6a5a2e", fill: .72, fog: "#ecd08a", mist: [.013, .08, 1, .0009],
    cloud: [.46, .4, .8], cloudLit: "#fff0bc", cloudDark: "#cf9f45", disc: [.03, .004, 5, .4], discColor: "#fff2c4",
    exposure: .84, contrast: 1.2, saturation: 1.14, bloom: .45, rays: .4, wind: .36, ink: "dark",
  },
  storm: {
    sun: [34, 21], light: "#f2ead2", power: 1.9, zenith: "#4c5a62", horizon: "#b4bcb6", glow: "#f0e9d4", sky: [2.2, 2.4, .8],
    ambient: "#8698a0", bounce: "#4a4c40", fill: .62, fog: "#a2adaa", mist: [.006, .1, 3, .0006],
    cloud: [.34, .3, 1], cloudLit: "#e6e6dc", cloudDark: "#4f5a62", disc: [.02, .01, 3, .5], discColor: "#fff4da",
    exposure: .92, contrast: 1.24, saturation: .92, bloom: .45, rays: .8, wind: 1.12, ink: "light",
  },
  greenShade: {
    sun: [12, 31], light: "#fbf0c0", power: 2.7, zenith: "#a3c2a4", horizon: "#e3ebd0", glow: "#fbf4d2", sky: [2, 2, .7],
    ambient: "#8bab9a", bounce: "#4c5838", fill: .72, fog: "#c8d8b8", mist: [.017, .055, 5, .0012],
    cloud: [.5, .4, .4], cloudLit: "#fbffe6", cloudDark: "#b9cda0", disc: [.02, .003, 5, .6], discColor: "#fbffd8",
    exposure: .88, contrast: 1.24, saturation: .98, bloom: .5, rays: .9, wind: .34, ink: "dark",
  },
  moonWater: {
    sun: [12, 15], light: "#a9c6d8", power: .72, zenith: "#0c2230", horizon: "#3f6a78", glow: "#a4c8c8", sky: [1.8, 3, .7], night: .55,
    ambient: "#3f6878", bounce: "#142226", fill: .5, fog: "#2f5562", mist: [.017, .1, 0, .0009],
    cloud: [.48, .34, .7], cloudLit: "#86a8b0", cloudDark: "#16303c", disc: [.036, .0015, 2.4, .35], discColor: "#eaf4e6",
    exposure: 1.2, contrast: 1.14, saturation: 1.06, bloom: .9, rays: .2, wind: .28, ink: "light",
  },
  pinkDawn: {
    sun: [4, 8.5], light: "#ffc4a8", power: 2.1, zenith: "#8fb0cf", horizon: "#f8d3cc", glow: "#ffcba4", sky: [2, 2.8, .9],
    ambient: "#a5aece", bounce: "#6a5a5c", fill: .78, fog: "#eccfcc", mist: [.011, .09, 1, .0006],
    cloud: [.49, .32, .75], cloudLit: "#fff0ea", cloudDark: "#b9aec6", disc: [.028, .003, 7, .5], discColor: "#ffe0c4",
    exposure: .9, contrast: 1.12, saturation: 1.12, bloom: .5, rays: .4, wind: .4, ink: "dark",
  },
} satisfies Record<string, Hour>;

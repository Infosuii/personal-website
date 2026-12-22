import type { Route } from "./guide";

export const flights: Record<string, Route> = {
  "home>beacons": {
    guide: "eagle", seconds: 11.5, dusk: [.34, .6], floor: 2,
    there: {
      // Low over the plumes, up across the shoulder of the hill, then one long bank over the lilies.
      via: [[0, 0, 2.1, -4], [0, -3, 2.6, -19], [1, 84, 7, -15], [1, 66, 10, -21], [1, 44, 9, -12], [1, 25, 3.4, 6], [1, 9, 2.4, 18]],
      enter: [[0, 0, -4, 14.5, -34], [.09, 0, -2.5, 8.6, -22]],
      lead: { from: .18, to: .72, out: [-1, .8, 14], at: [-.6, -.7, 8] },
      // Each fire takes as the wings pass over it.
      coda: [[-2.2, 1, 0, 2.8, 8], [-.9, 1, -2.8, 5.3, -7], [.8, 1, -4.4, 10, -28], [2.3, 1, -1, 14, -45], [4.2, 1, 10.5, 12.4, -61], [5.7, 1, 22, 12.4, -64], [7.1, 1, 31.5, 12.6, -67], [8.8, 1, 42, 13.4, -74], [12, 1, 40, 20, -96], [16, 1, 18, 26, -106], [20, 1, -3, 27, -94]],
    },
    back: {
      // Up past the burning towers and home over the hill, into the sun.
      via: [[1, -2, 2.4, -3], [1, 7, 8, -17], [1, 26, 12, -22], [1, 47, 11, -13], [0, -25, 5, 4], [0, -11, 2.4, 18]],
      enter: [[0, 1, -8, 22, -60], [.08, 1, -1, 12, -34]],
      lead: { from: .18, to: .72, out: [1, 1, 15], at: [.6, -.6, 8] },
      coda: [[-1.8, 0, -3, 2.8, 9], [.2, 0, 2, 4.4, -6], [3, 0, 3, 11, -26], [6, 0, -2, 16.5, -44]],
    },
  },
  "beacons>scaffold": {
    guide: "ember", seconds: 11.5, dusk: [.3, .56], floor: 1.9, clearance: 1.1,
    there: {
      // An ember lifts out of the camp fire, crosses the hill and circles the unbuilt tower.
      via: [[0, -5, 1.9, -2], [0, -9, 3, -17], [1, 80, 9, -28], [1, 61, 12, -29], [1, 42, 11, -15], [1, 28, 7, 6], [1, 11, 3.6, 24]],
      gaze: [{ at: [1, 9, 7, -20], from: .42, to: .86, pull: .5 }],
      enter: [[0, 0, -1.6, 1.4, -6], [.08, 0, -2.6, 3.2, -8]],
      lead: { from: .17, to: .72, out: [-.6, .8, 12], at: [-.4, -.5, 7] },
      coda: [[-1.9, 1, -1, 2.8, 13], [.2, 1, -3, 2.2, 3], [2.2, 1, -2.5, 1.5, -7]],
    },
    back: {
      // A spark from the lanterns goes back to the fire it came from.
      via: [[1, -5, 2.6, 10], [1, 3, 6, 3], [1, 20, 11, 4], [1, 41, 13, 3], [0, -29, 6, 4], [0, -13, 2.4, 17]],
      enter: [[0, 1, -2.5, 1.5, -7], [.08, 1, 0, 5, -4]],
      lead: { from: .17, to: .72, out: [.6, .6, 12], at: [.4, -.5, 7] },
      coda: [[-1.8, 0, -4, 2.2, 6], [1.2, 0, -1.6, 1.4, -6]],
    },
  },
  "scaffold>capital": {
    guide: "letter", seconds: 12, dusk: [.28, .56], floor: 2, clearance: 1.3,
    there: {
      // A letter slips from the balcony, climbs past the roofs and comes down across the grass to the council.
      via: [[0, -5, 2.6, 6], [0, -5.6, 7, -11], [1, -78, 13, 8], [1, -61, 14, 9], [1, -39, 10, 18], [1, -18, 4.5, 26], [1, -5, 2.5, 22]],
      enter: [[0, 0, 5, 8.6, -12.6], [.09, 0, 0, 9, -15]],
      lead: { from: .19, to: .74, out: [.4, .8, 11], at: [-.3, -.5, 5.6] },
      coda: [[-1.7, 1, -5, 2.6, 13], [.5, 1, -2, 2.4, 0], [2.6, 1, 2, 1.1, -12]],
    },
    back: {
      // The reply goes home by the other side of the hill.
      via: [[1, -6, 2.6, 2], [1, -17, 7, -3], [1, -35, 13, -11], [1, -55, 14, -25], [0, -19, 5, 28], [0, -9, 2.6, 29]],
      enter: [[0, 1, 2, 1.1, -12], [.09, 1, -6, 4, -9]],
      lead: { from: .19, to: .74, out: [-.4, .8, 11], at: [.3, -.5, 5.6] },
      coda: [[-1.6, 0, -6, 2.8, 17], [.6, 0, -3, 3.4, 4], [3, 0, 4, 7.4, -11]],
    },
  },
  "capital>terraces": {
    guide: "koi", seconds: 12, dusk: [.44, .76], through: { hour: "riverSunset", turn: -64, span: [.12, .33, .45, .77] }, level: 0, floor: 2.3,
    there: {
      // Down the river behind a koi, low and quick, then up over the bank to see where it went.
      via: [[0, 6, 2.4, 6], [0, 21, 2.4, 3], [1, 56, 2.4, -1], [1, 38, 2.6, 6], [1, 23, 5.4, 17], [1, 7, 8.4, 20]],
      gaze: [{ at: [1, 8, 1, -20], from: .32, to: .96, pull: .72 }],
      enter: [[0, 0, 12, 0, 4]],
      lead: { from: .12, to: .46, out: [0, 0, 13], at: [0, 0, 11] },
      coda: [[-5.2, 1, 19, 0, -2], [-4.2, 1, 12.6, 0, -9], [-2.8, 1, 8, 0, -16], [-.8, 1, 7, 0, -22], [2, 1, 7, 0, -31], [6, 1, 6, 0, -43], [11, 1, 1, 0, -57]],
    },
    back: {
      // Out over the lanterns, down to the water and up the river again.
      via: [[1, -3, 5, -2], [1, 6, 6, -17], [1, 23, 4, -22], [1, 42, 2.6, -11], [1, 58, 2.6, -3], [0, 21, 3.2, 12], [0, 6, 2.8, 20]],
      gaze: [{ at: [0, 11, .5, 3], from: .46, to: .88, pull: .62 }],
      enter: [[0, 1, 7, 0, -20], [.1, 1, 12, 0, -23]],
      rise: .46,
      lead: { from: .2, to: .74, out: [0, 0, 13], at: [-.5, .3, 10] },
      coda: [[-1.8, 0, -2, 3.9, 4], [.3, 0, 1, 5.6, -6], [2.8, 0, 6, 8.4, -22]],
    },
  },
  "terraces>riders": {
    guide: "swallow", seconds: 11.5, dusk: [.32, .58], floor: 1.5, clearance: .6,
    there: {
      // Dive to the water with a swallow, skim it, then up the shore and round into the rain.
      via: [[0, -1.4, 1.9, -6], [0, -2.6, 1.5, -20], [1, 80, 1.6, -24], [1, 64, 3, -14], [1, 47, 6, 6], [1, 27, 6, 21], [1, 9, 4, 20]],
      enter: [[0, 0, 9, 4.4, -30], [.08, 0, 2, 1.4, -21]],
      lead: { from: .18, to: .72, out: [-.6, .1, 12], at: [-.4, -.4, 5.8] },
      coda: [[-1.8, 1, 0, 3, 7], [-.3, 1, 2, 2.6, -4], [1.6, 1, 4.6, 3, -17], [4, 1, 7.4, 7, -36], [7.6, 1, 5, 17, -62]],
    },
    back: {
      // Out of the trees, and the stars come out over the river.
      via: [[1, -1.4, 3, 1], [1, 9, 6, 1], [1, 29, 9, 4], [1, 48, 9, 4], [0, -25, 7, 13], [0, -12, 6.6, 20]],
      enter: [[0, 1, 6, 9, -34], [.08, 1, 3, 4, -15]],
      lead: { from: .18, to: .72, out: [.6, .6, 12], at: [.4, -.4, 5.8] },
      coda: [[-1.7, 0, -4, 5.6, 3], [.4, 0, 3, 2.6, -12], [3, 0, 10, 2, -28], [6, 0, 16, 6, -44]],
    },
  },
  "riders>college": {
    guide: "slip", seconds: 11, dusk: [.32, .6], floor: 1.9, clearance: 1,
    there: {
      // A strip of paper blows along the edge of the forest and in among the bamboo.
      via: [[0, -2.6, 2.6, -1], [0, -10, 3, -5], [0, -25, 7, -3], [1, 46, 9, 18], [1, 27, 5, 23], [1, 10, 2.6, 21]],
      enter: [[0, 0, 5, 3.2, -11], [.08, 0, -2, 3.4, -10]],
      lead: { from: .17, to: .72, out: [.2, .5, 11], at: [-.3, -.4, 5.6] },
      coda: [[-1.8, 1, 0, 3, 11], [.2, 1, 2, 3.2, 1], [2.4, 1, 4, 4.8, -7]],
    },
    back: {
      via: [[1, -1, 2.6, 4], [1, 10, 4.4, 3], [1, 27, 9, 8], [1, 46, 11, 17], [0, -27, 6, 13], [0, -13, 4, 16]],
      enter: [[0, 1, 4, 4.8, -7], [.08, 1, 3, 4, -3]],
      lead: { from: .17, to: .72, out: [.4, .5, 11], at: [.3, -.4, 5.6] },
      coda: [[-1.7, 0, -4, 3, 3], [.6, 0, 1, 3, -6], [2.8, 0, 5, 3.2, -11]],
    },
  },
  "college>about": {
    guide: "crane", seconds: 11.5, dusk: [.32, .6], floor: 1.8, clearance: 1,
    there: {
      // One of the strips has folded itself into a crane. Up over the bamboo, and the lake opens.
      via: [[0, -3.6, 2.4, 1], [0, -11, 8, -7], [0, -24, 18, -16], [1, 46, 16, -4], [1, 28, 8, 13], [1, 11, 3, 21]],
      enter: [[0, 0, 4.4, 3.8, -8.2], [.08, 0, -2, 5, -10]],
      lead: { from: .17, to: .72, out: [.2, .8, 12], at: [-.4, -.5, 6.2] },
      coda: [[-1.9, 1, -1, 3, 11], [.2, 1, 1, 3.2, -1], [3, 1, 4, 4, -16], [7, 1, 9, 7, -38], [13, 1, -6, 13, -74]],
    },
    back: {
      via: [[1, 0, 3, 3], [1, 11, 7, -4], [1, 29, 13, 1], [1, 47, 14, 6], [0, -27, 6, 11], [0, -13, 2.6, 18]],
      enter: [[0, 1, 2, 5, -14], [.08, 1, 3, 5, -9]],
      lead: { from: .17, to: .72, out: [.4, .6, 12], at: [.4, -.5, 6.2] },
      coda: [[-1.8, 0, -4, 3.2, 7], [.6, 0, 0, 5.7, -2], [2.8, 0, 4.4, 6.5, -8.2], [4, 0, 6, 7.1, -13]],
    },
  },
};

/** Any other two stops can be neighbours too: an eagle takes you up and across. */
export const anywhere: Route = {
  guide: "eagle", seconds: 11.5, dusk: [.34, .62], floor: 2,
  there: { enter: [[0, 0, -4, 15, -36], [.09, 0, 0, 8, -24]], lead: { from: .18, to: .74, out: [-.8, 1, 14], at: [-.5, -.6, 8] }, coda: [[1.6, 1, 0, 6, -8], [4.6, 1, 4, 12, -30], [9, 1, -6, 18, -60]] },
  back: { enter: [[0, 1, -4, 15, -36], [.09, 1, 0, 8, -24]], lead: { from: .18, to: .74, out: [-.8, 1, 14], at: [-.5, -.6, 8] }, coda: [[1.6, 0, 0, 6, -8], [4.6, 0, 4, 12, -30], [9, 0, -6, 18, -60]] },
};

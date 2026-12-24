type Colour = readonly [r: number, g: number, b: number];

/** What the name of a place is made of, and what comes off it as it appears and goes. */
export type Matter = {
  /** The metal of the letters, where it takes the light and where it doesn't. */
  metal: [Colour, Colour];
  /** The light they come up in, from the last of it to the first. */
  light: [Colour, Colour, Colour];
  /** The shade around them, and how firm an edge they need against a bright picture. */
  dusk: Colour; firm?: number;
  /** The edge they come and go with: how soft it is, how its grain is stretched along and up, and how much of it is crystal. */
  edge?: [soft: number, along: number, up: number, crystal: number];
  /** How far it runs down the letters rather than along the name. */
  runs?: number;
  motes: {
    kind: "sparks" | "drops" | "snow" | "wisps" | "maple" | "petals" | "bamboo"; count: number; size: [number, number]; life: [number, number];
    /** The wind and the pull up or down, how much they eddy, how far they are thrown, and how fast they rise at first. */
    pull: [along: number, up: number, eddy: number, thrown: number, rise: number];
    tint?: [Colour, Colour];
  };
};

const gold: Matter["metal"] = [[1, .97, .86], [.76, .53, .22]];
const embers: Omit<Matter, "dusk"> = {
  metal: gold, light: [[.93, .2, .035], [1, .53, .14], [1, .95, .78]],
  motes: { kind: "sparks", count: 900, size: [1.3, 4.4], life: [.7, 1.9], pull: [.5, .26, .055, 1, .2] },
};

/** Keyed by shore. */
export const matters: Record<string, Matter> = {
  beacons: { ...embers, dusk: [.09, .012, .016], firm: .35 },
  scaffold: { ...embers, dusk: [.02, .034, .067] },
  // Cloud that draws together into letters, and blows out of them again.
  capital: {
    metal: gold, light: [[.72, .68, .92], [.92, .89, 1], [1, 1, 1]], dusk: [.075, .05, .13], firm: .5, edge: [.8, .45, 1.25, 0],
    motes: { kind: "wisps", count: 260, size: [26, 74], life: [1, 2.4], pull: [.62, .05, .03, .35, .03] },
  },
  // A gust with maple leaves in it.
  terraces: {
    metal: gold, light: [[.8, .1, .16], [1, .4, .24], [1, .92, .74]], dusk: [.05, .016, .075], edge: [.25, .8, 1.1, 0],
    motes: { kind: "maple", count: 260, size: [13, 38], life: [1.3, 2.9], pull: [1, -.12, .13, .9, .3], tint: [[.93, .1, .07], [1, .42, .1]] },
  },
  // Rain that runs down the letters and leaves them wet.
  riders: {
    metal: [[.95, 1, .985], [.3, .5, .53]], light: [[.08, .5, .56], [.42, .88, .9], [.94, 1, 1]], dusk: [.008, .022, .027], edge: [.3, 2.3, .34, 0], runs: 1,
    motes: { kind: "drops", count: 900, size: [1.4, 4.2], life: [.45, 1.15], pull: [-.08, -1.7, .012, .4, .05] },
  },
  // Frost that grows in crystals and is blown off as snow.
  peaks: {
    metal: [[.97, .995, 1], [.4, .53, .82]], light: [[.28, .42, 1], [.55, .84, 1], [1, 1, 1]], dusk: [.012, .02, .07], edge: [.12, 1.1, 1.1, 1],
    motes: { kind: "snow", count: 900, size: [1.2, 4.6], life: [.9, 2.3], pull: [.72, -.08, .08, .7, .1] },
  },
  college: {
    metal: gold, light: [[.4, .5, .1], [.96, .87, .45], [1, .99, .88]], dusk: [.02, .055, .025], firm: .55, edge: [.25, .8, 1.1, 0],
    motes: { kind: "bamboo", count: 300, size: [20, 50], life: [1.3, 2.9], pull: [.95, -.18, .12, .9, .3], tint: [[.55, .78, .22], [.98, .9, .4]] },
  },
  about: {
    metal: [[1, .975, .93], [.78, .47, .36]], light: [[.95, .36, .5], [1, .68, .76], [1, .97, .95]], dusk: [.12, .035, .075], firm: .55, edge: [.35, .8, 1.1, 0],
    motes: { kind: "petals", count: 420, size: [9, 25], life: [1.4, 3], pull: [.85, -.12, .12, .9, .26], tint: [[1, .7, .78], [1, .93, .94]] },
  },
};

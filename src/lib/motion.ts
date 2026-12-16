// Motion tokens shared by CSS (styles/globals.css) and Motion for React (motion/react).
// Durations are in seconds for Motion; CSS uses --duration-* in ms.
export const duration = { instant: 0.09, fast: 0.15, base: 0.22, slow: 0.36, deliberate: 0.52 } as const;

export const ease = {
  standard: [0.2, 0, 0, 1],
  emphasized: [0.22, 1, 0.36, 1],
  exit: [0.4, 0, 1, 1],
} as const;

/** Springs. Always pass visualDuration together with bounce (Motion 14). */
export const spring = {
  snappy: { type: "spring", visualDuration: 0.2, bounce: 0 },
  smooth: { type: "spring", visualDuration: 0.35, bounce: 0.1 },
  gentle: { type: "spring", visualDuration: 0.5, bounce: 0.15 },
  playful: { type: "spring", visualDuration: 0.45, bounce: 0.35 },
} as const;

/** Distance presets in px for entrance offsets. Keep entrances short: 4 to 16px. */
export const distance = { nudge: 4, small: 8, medium: 16 } as const;

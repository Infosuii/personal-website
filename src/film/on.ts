/** `npm run dev:film` opens the version whose world is filmed in Blender instead of drawn live. It only has the stops filmed so far. */
export const film = import.meta.env?.MODE === "film";
export const filmed: readonly string[] = ["home", "beacons", "scaffold", "capital", "terraces", "riders", "peaks", "college", "about"];

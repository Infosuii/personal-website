/** The world is filmed in Blender. `npm run dev:island` opens the one before it, which is drawn live. */
export const film = import.meta.env?.MODE !== "island";
export const filmed: readonly string[] = ["home", "beacons", "scaffold", "capital", "terraces", "riders", "peaks", "college", "about"];

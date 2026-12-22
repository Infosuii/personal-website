/** What the filmed world is showing right now, for the signs that lie on its picture. */
export const seen = {
  /** The part of the picture in the window: its width and height, then how much is cut off at the left and the bottom. All from 0 to 1. */
  fit: { x: 1, y: 1, z: 0, w: 0 },
  /** How far the closest things in a still picture slide as it leans with the pointer. Everything else slides less, by how far away it is. */
  lean: { x: 0, y: 0 },
  /** The paper strip someone is pointing at in the list, or -1. */
  strip: -1,
};

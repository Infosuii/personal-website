import type { Seat } from "./layout";
import type { Land } from "./land";
import * as T from "three";

/** Everything the camera does, as ten numbers: eye, look, field of view, roll and lens shift. */
export type Framing = Float64Array;
export const framing = () => new Float64Array(10);

/** Heights are above the ground under each point, unless `flat` pins them to the seat's own level. */
export type Key = {
  eye: [number, number, number]; look: [number, number, number];
  fov: number; roll?: number; shift?: [number, number]; flat?: boolean;
};

export function place(key: Key, seat: Seat, land: Land): Framing {
  const [ex, ey, ez] = key.eye, [lx, ly, lz] = key.look;
  const [a, b] = seat.world(ex, ez), [c, d] = seat.world(lx, lz), base = Math.max(0, land.at(seat.origin.x, seat.origin.z));
  const ground = Math.max(0, land.at(a, b));
  return Float64Array.of(a, (key.flat ? base : ground) + ey, b, c, base + ly, d, key.fov, key.roll ?? 0, ...(key.shift ?? [0, 0]));
}


const eye = new T.Vector3(), look = new T.Vector3();

export function aim(camera: T.PerspectiveCamera, f: Framing, aspect: number) {
  eye.set(f[0], f[1], f[2]);
  look.set(f[3], f[4], f[5]);
  camera.position.copy(eye);
  camera.up.set(0, 1, 0);
  camera.lookAt(look);
  camera.rotateZ(f[7]);
  camera.fov = f[6];
  camera.aspect = aspect;
  camera.updateProjectionMatrix();
  // Slide the picture on the film instead of turning the camera, so verticals stay upright.
  camera.projectionMatrix.elements[8] = -f[8] * 2;
  camera.projectionMatrix.elements[9] = -f[9] * 2;
  camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
  camera.updateMatrixWorld();
}

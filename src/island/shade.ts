import * as T from "three";
import { shared } from "./globals";

/** One sun, one map. It follows whatever the camera is looking at. */
export function shade(renderer: T.WebGLRenderer, size: number) {
  const depthTexture = new T.DepthTexture(size, size, T.UnsignedIntType);
  depthTexture.compareFunction = T.LessEqualCompare;
  depthTexture.minFilter = depthTexture.magFilter = T.LinearFilter;
  const target = new T.WebGLRenderTarget(size, size, { depthTexture });
  const casters = new T.Scene();
  const light = new T.OrthographicCamera(-1, 1, 1, -1, 1, 400);
  const bias = new T.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5 - .0016, 0, 0, 0, 1);
  const right = new T.Vector3(), up = new T.Vector3(), at = new T.Vector3();
  let turn = 0;
  shared.uShadow.value = depthTexture;
  return {
    casters,
    /** Slower machines redraw it every other frame. */
    every: 1,
    render(focus: T.Vector3, radius: number) {
      if (turn++ % this.every) return;
      const sun = shared.uSunDir.value;
      light.left = light.bottom = -radius;
      light.right = light.top = radius;
      light.position.copy(focus).addScaledVector(sun, 180);
      light.up.set(0, 1, .001);
      light.lookAt(focus);
      light.updateMatrixWorld();
      // Step in whole texels so edges don't crawl as the camera moves.
      const texel = radius * 2 / size;
      right.setFromMatrixColumn(light.matrixWorld, 0);
      up.setFromMatrixColumn(light.matrixWorld, 1);
      at.copy(light.position);
      const x = at.dot(right), y = at.dot(up);
      light.position.addScaledVector(right, Math.round(x / texel) * texel - x).addScaledVector(up, Math.round(y / texel) * texel - y);
      light.updateMatrixWorld();
      light.updateProjectionMatrix();
      shared.uShadowInfo.value.x = 1 / size;
      shared.uShadowMatrix.value.copy(bias).multiply(light.projectionMatrix).multiply(light.matrixWorldInverse);
      renderer.setRenderTarget(target);
      renderer.clear();
      renderer.render(casters, light);
      renderer.setRenderTarget(null);
    },
    dispose() { target.dispose(); },
  };
}

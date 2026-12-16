// Displace the two banks of reeds independently. Calculating the wind on a
// coarse grid instead of per pixel keeps the cost down on integrated graphics.
const vertex = `#version 300 es
uniform float time;
uniform float nearBank;
uniform vec3 gust;
out vec2 uv;
out float light;

void main() {
  const vec2 corner[6] = vec2[6](
    vec2(0,0), vec2(0,1), vec2(1,0), vec2(0,1), vec2(1,1), vec2(1,0)
  );
  int cell = gl_VertexID / 6;
  vec2 grid = vec2(cell % 96, cell / 96) + corner[gl_VertexID % 6];
  uv = grid / vec2(96.0, 32.0);
  float x = uv.x * 14.0;
  float y = uv.y * 9.0 + nearBank * 1.8;
  float phase = x + .92*y + 1.72*time;
  float breeze = .48*sin(phase) + .3*sin(x*1.7 - y*2.5 + 2.4*time)
               + .12*sin(x*4.0 + y*3.1 + time*3.4) + .1*sin(x*1.7 - y*5.1 + time*4.2);
  vec2 delta = (uv - gust.xy) * vec2(6.7, 3.6);
  float push = gust.z * exp(-dot(delta,delta));
  float bend = (breeze + 1.4*push) * (.64 + .7*nearBank);
  float sway = bend * (1.0 - .8*smoothstep(.73,1.,uv.y));
  vec2 pos = uv + vec2(-.012, .021) * sway;
  light = 1.0 + .066*breeze + .08*push;
  gl_Position = vec4(pos.x*2.-1., 1.-pos.y*2., 0., 1.);
}`;

const fragment = `#version 300 es
precision mediump float;
uniform sampler2D plate;
in vec2 uv;
in float light;
out vec4 color;
void main() {
  color = texture(plate, uv);
  color.rgb *= light;
}`;

export function prepareField(canvas: HTMLCanvasElement, images: HTMLImageElement[]) {
  const gl = canvas.getContext("webgl2", { antialias: false, depth: false, powerPreference: "low-power" });
  if (!gl || gl.isContextLost()) return;

  const program = gl.createProgram()!;
  for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    gl.deleteProgram(program);
    return;
  }
  gl.useProgram(program);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  const textures = images.map(image => {
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.generateMipmap(gl.TEXTURE_2D);
    return texture;
  });
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const time = gl.getUniformLocation(program, "time");
  const near = gl.getUniformLocation(program, "nearBank");
  const gust = gl.getUniformLocation(program, "gust");

  const resize = new ResizeObserver(([{ contentRect }]) => {
    const dpr = Math.min(window.devicePixelRatio, 2880 / contentRect.width, 1080 / contentRect.height);
    canvas.width = Math.round(contentRect.width * dpr);
    canvas.height = Math.round(contentRect.height * dpr);
    gl.viewport(0, 0, canvas.width, canvas.height);
  });
  resize.observe(canvas);

  return {
    draw(t: number, x: number, y: number, amount: number) {
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform1f(time, t);
      gl.uniform3f(gust, x, y, amount);
      textures.forEach((texture, i) => {
        gl.bindTexture(gl.TEXTURE_2D, texture);
        gl.uniform1f(near, i);
        gl.drawArrays(gl.TRIANGLES, 0, 96 * 32 * 6);
      });
    },
    dispose() {
      resize.disconnect();
      textures.forEach(tex => gl.deleteTexture(tex));
      gl.useProgram(null);
      gl.deleteProgram(program);
    },
  };
}

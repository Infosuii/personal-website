import * as T from "three";
import { common, lamps } from "./glsl";
import { shared } from "./globals";

/** Paper and flame. `round` is a hanging chochin, otherwise a square lantern that floats. */
function body(round: boolean) {
  const position: number[] = [], uv: number[] = [], index: number[] = [];
  const profile = round ? [[.1, 0], [.17, .02], [.25, .1], [.285, .22], [.25, .34], [.17, .42], [.1, .44]] : [[.2, 0], [.2, .06], [.17, .07], [.185, .46], [.185, .47]];
  const sides = round ? 14 : 4;
  profile.forEach(([r, y], i) => {
    for (let j = 0; j <= sides; j++) {
      const a = (j + (round ? 0 : .5)) / sides * Math.PI * 2, k = round ? r : r * Math.SQRT2;
      position.push(Math.cos(a) * k, y, Math.sin(a) * k);
      uv.push(j / sides, y / .47);
      if (i && j) { const b = i * (sides + 1) + j, c = b - sides - 1; index.push(c - 1, b - 1, b, b, c, c - 1); }
    }
  });
  const g = new T.InstancedBufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(position, 3));
  g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  g.setIndex(index);
  g.computeVertexNormals();
  return g;
}

const fragment = (round: boolean) => /* glsl */`
${common}${lamps}
varying vec2 vUv;
varying vec3 vN,vWorld;
varying vec4 vLight;
void main(){
  vec3 n=normalize(vN),to=normalize(cameraPosition-vWorld);
  float rib=${round ? "smoothstep(.0,.35,abs(fract(vUv.y*9.)-.5))" : "step(.06,vUv.y)*(1.-smoothstep(.43,.47,abs(fract(vUv.x*4.)-.5)))"};
  float cap=${round ? "step(.05,vUv.y)*step(vUv.y,.95)" : "step(.14,vUv.y)"};
  float fibre=.75+.5*texture2D(uNoise,vUv*vec2(1.3,.7)+vLight.w).g;
  // Brightest near the flame, cooler and redder towards the paper's edge.
  float core=exp(-sq((vUv.y-${round ? ".38" : ".3"})*2.1))*(.55+.6*sat(dot(n,to)));
  float flick=.9+.1*sin(uTime*(5.+fract(vLight.w*7.)*4.)+vLight.w*60.)*sin(uTime*2.3+vLight.w*20.);
  vec3 paper=vLight.rgb*fibre*(.35+1.5*core)*mix(.62,1.,rib)*flick;
  vec3 wood=vec3(.03,.022,.018)*(uSunColor*.5+uSkyAmb)+vLight.rgb*.03;
  vec3 c=mix(wood,paper,cap);
  c+=vec3(.2,.17,.13)*cap*(uSunColor*sat(dot(n,uSunDir))*.4+uSkyAmb*.4)*step(length(vLight.rgb),.4);
  if(uInked>.5){
    // On paper every flame is a touch of vermilion, stronger where it burns brighter.
    float lit=smoothstep(.04,.5,max(vLight.r,vLight.g));
    c=mix(vec3(.32),mix(vec3(.86,.2,.1),vec3(.5,.035,.02),.75*core*rib),lit*cap);
    gl_FragColor=vec4(mix(c,vec3(1.),airDepth(vWorld)*.35),1.);
    return;
  }
  gl_FragColor=vec4(air(c,vWorld),1.);
}`;

/** Lanterns the scene moves by hand. */
export function lanterns(count: number, round = true, size = 1) {
  const g = body(round), at = new T.InstancedBufferAttribute(new Float32Array(count * 4), 4).setUsage(T.DynamicDrawUsage), light = new T.InstancedBufferAttribute(new Float32Array(count * 4), 4).setUsage(T.DynamicDrawUsage);
  g.setAttribute("at", at);
  g.setAttribute("light", light);
  g.instanceCount = count;
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms: { ...shared, uSize: { value: size } }, side: T.DoubleSide,
    vertexShader: `
      ${common}
      attribute vec4 at,light;
      uniform float uSize;
      varying vec2 vUv;
      varying vec3 vN,vWorld;
      varying vec4 vLight;
      void main(){
        float a=at.w,s=uSize*step(.001,length(light.rgb));
        vec2 w=windAt(at.xz);
        vec3 p=position*s;
        float swing=.12*w.x*sin(uTime*2.1+at.x*3.+at.z)+.1*w.x;
        p.xy+=vec2(swing,0.)*(p.y-.44*s);
        mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));
        p.xz=r*p.xz;
        vec3 n=normal;n.xz=r*n.xz;
        vWorld=at.xyz+p;vN=n;vUv=uv;vLight=light;
        gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);
      }`,
    fragmentShader: fragment(round),
  }));
  mesh.frustumCulled = false;
  const c = new T.Color();
  return {
    mesh,
    set(i: number, p: T.Vector3, yaw: number, color: string | T.Color, power: number) {
      at.setXYZW(i, p.x, p.y, p.z, yaw);
      c.set(color);
      light.setXYZW(i, c.r * power, c.g * power, c.b * power, (i * .618) % 1);
      at.needsUpdate = light.needsUpdate = true;
    },
  };
}

/** A river's worth of square lanterns, moved entirely on the graphics card. Each one is a possible future. */
export function river(count: number, frame: T.Matrix4, seed: () => number) {
  const g = body(false), walk = new Float32Array(count * 4), way = new Float32Array(count * 2);
  for (let i = 0; i < count; i++) {
    // Box-Muller, so the crowd thins towards the edges the way the forecasts do.
    const n = Math.sqrt(-2 * Math.log(1 - seed() * .9999)) * Math.cos(6.2832 * seed());
    walk.set([Math.max(-2.7, Math.min(2.7, n)), seed(), seed(), seed()], i * 4);
    way.set([(i + seed()) / count, seed()], i * 2);
  }
  g.setAttribute("walk", new T.InstancedBufferAttribute(walk, 4));
  g.setAttribute("way", new T.InstancedBufferAttribute(way, 2));
  g.instanceCount = count;
  const uniforms = { ...shared, uFrame: { value: frame }, uSpread: { value: 0 }, uFlow: { value: 0 }, uLength: { value: 128 } };
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms, side: T.DoubleSide,
    vertexShader: `
      ${common}
      attribute vec4 walk;
      attribute vec2 way;
      uniform mat4 uFrame;
      uniform float uSpread,uFlow,uLength;
      varying vec2 vUv;
      varying vec3 vN,vWorld;
      varying vec4 vLight;
      void main(){
        float s=fract(way.x*uSpread+uFlow),e=pow(s,.86);
        // Every path wanders on its own, and the longer it runs the further apart they get.
        float drift=walk.x*(.55+21.*pow(s,1.15))+(sin(s*9.+walk.y*30.)+.6*sin(s*21.+walk.z*30.))*(.3+2.2*s);
        float bend=9.*sin(s*2.1)-3.*s;
        vec3 at=vec3(bend+drift,0.,-e*uLength);
        at.y=.03*sin(uTime*1.7+walk.w*40.)-.02;
        float a=walk.y*6.28+uTime*.12*(walk.z-.5),k=(.8+.5*walk.w)*smoothstep(0.,.012,s)*smoothstep(1.,.96,s);
        k*=1.+.9*s;
        mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));
        vec3 p=position*k,n=normal;
        p.xz=r*p.xz;n.xz=r*n.xz;
        vWorld=(uFrame*vec4(at+p,1.)).xyz;vN=mat3(uFrame)*n;vUv=uv;
        // The likeliest futures burn gold. The rare ones are dimmer and redder.
        float far=abs(walk.x);
        vec3 c=mix(vec3(1.,.5,.13),vec3(1.,.2,.06),smoothstep(.4,2.,far))*mix(1.15,.6,smoothstep(.3,2.2,far));
        vLight=vec4(c*(.8+.4*walk.w),walk.z);
        gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);
      }`,
    fragmentShader: fragment(false),
  }));
  mesh.frustumCulled = false;
  return { mesh, uniforms };
}

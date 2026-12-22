import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { approach, clamp, mix, shared } from "./globals";
import type { Lamp } from "./places";
import type { Guide } from "./guide";

// The wings hinge at the shoulder and the wrist. Everything follows from how far out a feather sits.
const rig = /* glsl */`
uniform vec4 uWing; // shoulder beat, wrist beat, sweep, flex of the long feathers
uniform vec4 uTail; // pitch, twist, spread, neck
uniform float uBroad; // how far a small wing opens and tips its back towards whoever follows
mat2 turn(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
void pose(inout vec3 p,inout vec3 n){
  float s=p.x<0.?-1.:1.,x=abs(p.x);
  if(p.z<-.27&&x<.32){
    float k=smoothstep(-.27,-.36,p.z),d=-.3-p.z;
    p.x*=1.+uTail.z*k*d*1.6;
    p.y+=sin(uTail.x)*d*k+p.x*sin(uTail.y)*k*1.3;
    return;
  }
  p.x=x;n.x*=s;
  float arm=smoothstep(.06,.24,x),hand=smoothstep(.48,.76,x),tip=smoothstep(.78,1.4,x);
  p.y+=uWing.w*tip*tip*.34;
  p.z=.12+(p.z-.12)*(1.+.5*uBroad*arm);
  p.y+=(p.z-.1)*.42*uBroad*arm;
  n.z-=.42*uBroad*arm*n.y;
  vec3 w=vec3(.62,.1,.27);
  mat2 fold=turn(uWing.z*hand);
  p-=w;p.xz=fold*p.xz;n.xz=fold*n.xz;
  mat2 beat=turn(uWing.y*hand);
  p.xy=beat*p.xy;n.xy=beat*n.xy;p+=w;
  vec3 j=vec3(.07,.05,.12);
  mat2 back=turn(-uWing.z*.36*arm);
  p-=j;p.xz=back*p.xz;n.xz=back*n.xz;
  mat2 lift=turn(uWing.x*arm);
  p.xy=lift*p.xy;n.xy=lift*n.xy;p+=j;
  p.x*=s;n.x*=s;
}`;

const vertex = /* glsl */`
${common}${rig}
attribute vec4 tone;
varying vec3 vN,vWorld;
varying vec4 vTone;
varying float vOut;
void main(){
  vec3 p=position,n=normal;
  vOut=abs(p.x);
  pose(p,n);
  vec4 w=modelMatrix*vec4(p,1.);
  vWorld=w.xyz;vN=mat3(modelMatrix)*n;vTone=tone;
  gl_Position=projectionMatrix*viewMatrix*w;
}`;

const fragment = /* glsl */`
${common}${shadowed}${lamps}
uniform float uDark,uGild;
varying vec3 vN,vWorld;
varying vec4 vTone;
varying float vOut;
void main(){
  vec3 n=normalize(vN),to=normalize(cameraPosition-vWorld);
  if(dot(n,to)<0.)n=-n;
  vec3 c=vTone.rgb*vTone.rgb*vec3(1.08,1.12,1.22);
  float ao=vTone.a,shade=shadowAt(vWorld+n*.12,1.),thin=smoothstep(.25,.7,vOut);
  float d=sat(dot(n,uSunDir)*.8+.2),toward=sat(dot(-to,uSunDir)*.5+.5);
  // Low sun glows through the long feathers and along every edge.
  float through=pow(toward,4.)*mix(.25,1.5,thin),rim=pow(1.-sat(dot(n,to)),3.)*pow(toward,2.);
  vec3 light=uSunColor*shade*(d+rim*2.2);
  vec3 col=c*(light+mix(uGroundAmb,uSkyAmb,n.y*.5+.5)*mix(.6,1.7,ao)+lampLight(vWorld,n));
  col+=mix(c,vec3(.75,.4,.14),.4)*uSunColor*shade*through*mix(.35,1.,ao)*.62;
  col+=uSunColor*shade*pow(sat(dot(n,normalize(uSunDir+to))),22.)*.05;
  // A thread of light along the edges keeps the bird apart from a dark sky.
  col+=(uGlow*.5+uSkyAmb*.7)*pow(1.-sat(dot(n,to)),3.5)*.34*ao;
  // After sunset the bird carries a little of its own gold.
  col+=(c*.6+vec3(.035,.018,.006))*vec3(1.9,1.05,.5)*uDark*mix(.35,1.,ao)*(.55+.45*n.y);
  // Keep a dark shoulder in the glare and a pale feather edge over the maple.
  float edge=smoothstep(.82,1.26,vOut);
  col=mix(col,min(col,vec3(.24,.14,.065)),pow(toward,6.)*(1.-edge)*.82);
  col+=vec3(.64,.43,.17)*edge*uGild*mix(.85,.28,toward);
  gl_FragColor=vec4(mix(col,air(col,vWorld),.6),1.);
}`;

const strands = 2, links = 24;

/** Any bird built on the same hinges. */
export function bird(geometry: T.BufferGeometry, { size = 1, beats = 1, gold = 1, trail = 1, broad = 0 } = {}) {
  const uniforms = { ...shared, uWing: { value: new T.Vector4() }, uTail: { value: new T.Vector4() }, uDark: { value: 0 }, uBroad: { value: broad }, uGild: { value: broad ? .16 : 1 } };
  const lamp: Lamp = { at: new T.Vector3(), color: new T.Color("#ffac5e"), reach: 8, power: 0, flicker: 0 };
  const mesh = new T.Mesh(geometry, new T.ShaderMaterial({ uniforms, vertexShader: vertex, fragmentShader: fragment, side: T.DoubleSide }));
  const low = new T.Mesh(geometry, new T.ShaderMaterial({ uniforms, vertexShader: vertex, fragmentShader: "void main(){gl_FragColor=vec4(1.);}", side: T.DoubleSide }));
  mesh.frustumCulled = low.frustumCulled = false;
  low.matrixAutoUpdate = low.matrixWorldAutoUpdate = false;
  low.matrixWorld = mesh.matrixWorld;

  // Air curling off the wingtips, drawn as two long brush strokes.
  const points = new Float32Array(strands * links * 2 * 3), ahead = new Float32Array(points.length), side = new Float32Array(strands * links * 2 * 2), index: number[] = [];
  for (let s = 0; s < strands; s++) for (let i = 0; i < links; i++) {
    const k = (s * links + i) * 2;
    side.set([-1, i / (links - 1), 1, i / (links - 1)], k * 2);
    if (i) index.push(k - 2, k - 1, k, k - 1, k + 1, k);
  }
  const ribbon = new T.BufferGeometry();
  ribbon.setAttribute("position", new T.BufferAttribute(points, 3).setUsage(T.DynamicDrawUsage));
  ribbon.setAttribute("ahead", new T.BufferAttribute(ahead, 3).setUsage(T.DynamicDrawUsage));
  ribbon.setAttribute("side", new T.BufferAttribute(side, 2));
  ribbon.setIndex(index);
  const show = { value: 0 };
  const trails = new T.Mesh(ribbon, new T.ShaderMaterial({
    uniforms: { ...shared, uShow: show }, transparent: true, depthWrite: false, side: T.DoubleSide,
    blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
    vertexShader: `
      ${common}
      attribute vec3 ahead;
      attribute vec2 side;
      uniform float uShow;
      varying float vA;
      varying vec2 vS;
      void main(){
        vec3 to=normalize(cameraPosition-position),along=ahead-position;
        vec3 across=normalize(cross(length(along)>1e-4?normalize(along):vec3(0.,0.,1.),to)+1e-5);
        float t=side.y,d=distance(position,cameraPosition);
        float w=(.003+.012*sin(PI*pow(t,.5)))*(1.+d*.02);
        vA=uShow*pow(1.-t,1.25)*smoothstep(0.,.05,t)*smoothstep(1.1,3.2,d);vS=side;
        gl_Position=projectionMatrix*viewMatrix*vec4(position+across*side.x*w,1.);
      }`,
    fragmentShader: `
      ${common}
      varying float vA;
      varying vec2 vS;
      void main(){
        float a=vA*(1.-vS.x*vS.x)*(.55+.6*texture2D(uNoise,vec2(vS.y*1.7,vS.x*.06+.4)).g);
        vec3 c=mix(uSkyAmb*1.6+uSunColor*.6,vec3(1.),.4);
        gl_FragColor=vec4(c*a,a*.4);
      }`,
  }));
  trails.frustumCulled = false;
  trails.renderOrder = 955;

  const tip = new T.Vector3(), line = Array.from({ length: strands * links }, () => new T.Vector3());
  let beat = 0, effort = .2, tuck = 0, wake = 0, first = true, wasSpeed = 0;

  const fold = (s: number, out: T.Vector3) => {
    // The same two hinges as the shader, for the wingtip only.
    const { x: a, y: b, z: c } = uniforms.uWing.value;
    let x = 1.3 - .62, y = .15 - .1, z = -.02 - .27;
    [x, z] = [x * Math.cos(c) - z * Math.sin(c), x * Math.sin(c) + z * Math.cos(c)];
    [x, y] = [x * Math.cos(b) - y * Math.sin(b), x * Math.sin(b) + y * Math.cos(b)];
    x += .55; y += .05; z += .15;
    const k = -c * .36;
    [x, z] = [x * Math.cos(k) - z * Math.sin(k), x * Math.sin(k) + z * Math.cos(k)];
    [x, y] = [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
    return out.set(s * (x + .07), y + .05, z + .12).applyMatrix4(mesh.matrixWorld);
  };

  return {
    meshes: [mesh, trails], shade: [low], lamp,
    update(g: Guide, dt: number, time: number, dark: number) {
      uniforms.uDark.value = dark * gold;
      lamp.at.copy(g.at);
      lamp.power = dark * gold * 2.6 * clamp(g.lead * 2);
      const climb = Math.sin(g.pitch.x), push = clamp((g.speed - wasSpeed) / Math.max(dt, .004) * .04, -.4, .8);
      wasSpeed = g.speed;
      const breath = Math.max(0, Math.sin(time * .62) - .35) * 1.2;
      const work = clamp((g.lead < .5 ? .05 : .1) + climb * 1.3 + push * .5 + .3 * breath, 0, .8);
      effort = mix(effort, work, approach(1.5, dt));
      tuck = mix(tuck, clamp(-climb * 1.75 - .12, 0, .95) * clamp((g.speed - 10) / 8) * .7, approach(1.6, dt));
      beat += dt * beats * mix(2.6, 9.5, effort) * (1 - tuck * .8);
      const a = effort * (1 - tuck) * .74, down = Math.sin(beat), after = Math.sin(beat - .95), open = Math.max(0, Math.cos(beat));
      const load = clamp(Math.abs(g.bank.x) * .5 + .35);
      uniforms.uWing.value.set(.1 + a * down - tuck * .12 + .015 * Math.sin(time * 1.3), .02 + a * .8 * after + tuck * .1, tuck * 1.05 + a * open * .5, load * (.7 - a * after * 1.2));
      uniforms.uTail.value.set(clamp(-climb * .5 + push * .3, -.5, .5), -g.bank.x * .35 + .03 * Math.sin(time * 2.1), clamp(Math.abs(g.bank.x) * .5 + effort * .3 - tuck * .5, -.4, .8), 0);
      mesh.position.copy(g.at);
      mesh.scale.setScalar(size);
      mesh.position.y -= a * down * .085 * size;
      mesh.rotation.set(-g.pitch.x, g.yaw.x, g.bank.x + .02 * Math.sin(time * 1.7), "YXZ");
      mesh.updateMatrixWorld();
      // Lay the strokes: the newest link sits on the wingtip and the rest hang in the air.
      wake += dt;
      const lay = wake >= 1 / 60 || first;
      if (lay) wake %= 1 / 60;
      for (let s = 0; s < strands; s++) {
        fold(s ? 1 : -1, tip);
        if (first) for (let i = 0; i < links; i++) line[s * links + i].copy(tip);
        if (lay) for (let i = links - 1; i > 0; i--) line[s * links + i].copy(line[s * links + i - 1]);
        line[s * links].copy(tip);
        for (let i = 0; i < links; i++) {
          const p = line[s * links + i], q = line[s * links + Math.max(0, i - 1)], r = line[s * links + Math.min(links - 1, i + 1)], k = (s * links + i) * 6;
          points.set([p.x, p.y, p.z, p.x, p.y, p.z], k);
          const x = p.x + q.x - r.x, y = p.y + q.y - r.y, z = p.z + q.z - r.z;
          ahead.set([x, y, z, x, y, z], k);
        }
      }
      first = false;
      ribbon.attributes.position.needsUpdate = ribbon.attributes.ahead.needsUpdate = true;
      show.value = mix(show.value, g.lead > .3 ? clamp((g.speed - 6) / 9) * .2 * trail : 0, approach(2.2, dt));
    },
    cut() { first = true; wake = wasSpeed = tuck = beat = 0; effort = .2; show.value = 0; },
  };
}

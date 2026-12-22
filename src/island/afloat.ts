import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { shared } from "./globals";
import { bitKinds } from "./foliage";
import type { Site } from "./places";

const bob = "float swell=.018*sin(uTime*1.1+at.x*1.7+at.z*.9)+.012*sin(uTime*1.9+at.z*2.3);";

/** Round leaves with one notch, crowded together the way they grow. */
export function pads(site: Site, beds: [x: number, z: number, radius: number, count: number][], flowers = .11) {
  const spots: number[] = [], blooms: number[] = [];
  for (const [bx, bz, radius, count] of beds) {
    const laid: [number, number, number][] = [];
    for (let i = 0; i < count * 5 && laid.length < count; i++) {
      const a = site.rand() * 6.2832, r = Math.sqrt(site.rand()) * radius, x = bx + Math.cos(a) * r, z = bz + Math.sin(a) * r * .7, size = (.24 + .34 * site.rand() ** 1.6) * (1.15 - .4 * r / radius);
      if (site.y(x, z) > -.25 || laid.some(([u, v, s]) => Math.hypot(u - x, v - z) < (s + size) * .82)) continue;
      laid.push([x, z, size]);
      const p = site.point(x, .012 + .012 * site.rand(), z);
      spots.push(p.x, p.y, p.z, size);
      if (site.rand() < flowers) { const q = site.point(x + size * .9, .05, z + size * .5); blooms.push(q.x, q.y, q.z, .2 + .1 * site.rand()); }
    }
  }
  const make = (position: number[], index: number[], extra: number[], at: number[], vertex: string, fragment: string) => {
    const g = new T.InstancedBufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(position, 3));
    g.setAttribute("extra", new T.Float32BufferAttribute(extra, 2));
    g.setIndex(index);
    g.setAttribute("at", new T.InstancedBufferAttribute(new Float32Array(at), 4));
    g.instanceCount = at.length / 4;
    const box = new T.Box3(), p = new T.Vector3();
    for (let i = 0; i < at.length; i += 4) box.expandByPoint(p.fromArray(at, i));
    g.boundingSphere = box.expandByScalar(1).getBoundingSphere(new T.Sphere());
    const mesh = new T.Mesh(g, new T.ShaderMaterial({
      uniforms: { ...shared }, side: T.DoubleSide,
      vertexShader: `${common}attribute vec4 at;attribute vec2 extra;varying vec3 vWorld,vN;varying vec2 vE;varying vec3 vH;void main(){${bob}vec3 h=hash32(at.xz*3.1);float a=h.x*6.2832;mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));vH=h;vE=extra;${vertex}gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);}`,
      fragmentShader: `${common}${shadowed}${lamps}varying vec3 vWorld,vN;varying vec2 vE;varying vec3 vH;void main(){vec3 to=normalize(cameraPosition-vWorld),n=normalize(vN);if(dot(n,to)<0.)n=-n;float shade=shadowAt(vWorld,1.);${fragment}gl_FragColor=vec4(air(c,vWorld),1.);}`,
    }));
    mesh.renderOrder = 22;
    site.own(mesh);
  };
  if (spots.length) {
    const position = [0, 0, 0], extra = [0, 0], index: number[] = [], n = 26;
    for (const r of [.55, .93, 1]) for (let i = 0; i <= n; i++) {
      const a = .13 + i / n * (Math.PI * 2 - .26), w = r * (1 + .025 * Math.sin(a * 5));
      position.push(Math.cos(a) * w, r === 1 ? .05 : 0, Math.sin(a) * w);
      extra.push(r, a);
    }
    for (let i = 0; i < n; i++) { index.push(0, 1 + i, 2 + i); for (const k of [0, 1]) { const b = 1 + k * (n + 1) + i, t = b + n + 1; index.push(b, t, t + 1, b, t + 1, b + 1); } }
    make(position, index, extra, spots,
      "vec3 p=position;p.xz=r*p.xz;vWorld=at.xyz+p*at.w+vec3(0.,swell+.01+.05*at.w*p.x*sin(uTime*1.3+at.x),0.);vN=normalize(vec3(p.x*.08*step(.95,vE.x),1.,p.z*.08*step(.95,vE.x)));", `
      float vein=smoothstep(.1,.0,abs(fract(vE.y*2.86)-.5)*vE.x)*.35*vE.x;
      vec3 leaf=mix(vec3(.028,.075,.028),vec3(.075,.13,.034),vH.y);
      leaf=mix(leaf,vec3(.16,.06,.03),step(.86,vH.z)*.75);
      leaf*=.72+.5*texture2D(uNoise,vWorld.xz*.8).g+vein;
      leaf=mix(leaf,vec3(.13,.045,.035),smoothstep(.94,1.,vE.x)*.7);
      vec3 b=reflect(-to,n);b.y=abs(b.y);
      vec3 c=leaf*(uSunColor*shade*(sat(dot(n,uSunDir))*.85+.12)+uSkyAmb+lampLight(vWorld,n));
      c=mix(c,skyBase(b),(.04+.55*pow(1.-sat(dot(n,to)),4.))*.8);
      c+=uSunColor*shade*pow(sat(dot(b,uSunDir)),40.)*.25;`);
  }
  if (blooms.length) {
    const position: number[] = [], extra: number[] = [], index: number[] = [];
    // Three rings of petals, the outer ones lying nearly flat.
    [[9, 1, .3, .3], [8, .84, .75, .26], [6, .62, 1.2, .2]].forEach(([count, length, lift, wide], ring) => {
      for (let p = 0; p < count; p++) {
        const a = (p + ring * .5) / count * Math.PI * 2, first = position.length / 3, rows = 5;
        for (let i = 0; i <= rows; i++) for (const s of [-1, 0, 1]) {
          const t = i / rows, w = wide * Math.sin(Math.PI * Math.min(.985, t * .82 + .14)) ** .8 * (i === rows ? .04 : 1), out = Math.cos(lift * (.4 + .75 * t)) * length * t, up = Math.sin(lift * (.5 + .7 * t)) * length * t + (s ? .07 * length : 0);
          position.push(Math.cos(a) * out - Math.sin(a) * s * w, up, Math.sin(a) * out + Math.cos(a) * s * w);
          extra.push(t, ring);
        }
        for (let i = 0; i < rows; i++) for (const k of [0, 1]) { const b = first + i * 3 + k; index.push(b, b + 1, b + 4, b, b + 4, b + 3); }
      }
    });
    make(position, index, extra, blooms,
      "vec3 p=position;p.xz=r*p.xz;vWorld=at.xyz+p*at.w+vec3(0.,swell,0.);vN=normalize(vec3(p.x,.6+p.y,p.z));", `
      vec3 petal=mix(vec3(.92,.82,.72),mix(vec3(.88,.5,.58),vec3(.78,.16,.3),vH.y),smoothstep(.15,1.,vE.x));
      petal=mix(vec3(.9,.62,.12),petal,smoothstep(.0,.16,vE.x));
      float through=pow(sat(dot(-to,uSunDir)*.5+.5),3.);
      vec3 c=petal*(uSunColor*shade*(sat(dot(n,uSunDir))*.6+.25+through*.6)+mix(uGroundAmb,uSkyAmb,.8)*1.15+lampLight(vWorld,n));`);
  }
}

/** Fallen leaves riding the river, nudged along by the same wind that dropped them. */
export function flotsam(site: Site, kind: typeof bitKinds[number], x: number, z: number, wide: number, deep: number, count: number, tint: string) {
  const g = new T.InstancedBufferGeometry(), seed = new Float32Array(count * 4);
  g.setAttribute("position", new T.Float32BufferAttribute([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  for (let i = 0; i < seed.length; i++) seed[i] = site.rand();
  g.setAttribute("seed", new T.InstancedBufferAttribute(seed, 4));
  g.instanceCount = count;
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms: { ...shared, uBits: { value: site.sheets.bits.texture }, uTint: { value: new T.Color(tint) }, uSeat: { value: site.seat.matrix }, uBox: { value: new T.Vector4(x, z, wide, deep) } },
    side: T.DoubleSide, alphaToCoverage: true,
    vertexShader: `
      ${common}
      attribute vec4 seed;
      uniform mat4 uSeat;
      uniform vec4 uBox;
      varying vec2 vUv;
      varying vec3 vWorld;
      varying float vTone;
      void main(){
        // They gather in lines where the current folds.
        float t=uTime*.0035*(.7+.6*seed.w),u=fract(seed.x-t),lane=(floor(seed.y*7.)+.5+(fract(seed.y*7.)-.5)*(.25+.8*seed.z))/7.;
        vec2 p=uBox.xy+(vec2(u,lane)-.5)*uBox.zw;
        p.y+=sin(p.x*.13+lane*20.)*2.2+.25*sin(uTime*.3+seed.z*20.);
        vec4 w=uSeat*vec4(p.x,0.,p.y,1.);
        float bed=landAt(w.xz).x,a=seed.z*6.2832+uTime*.12*(seed.w-.5)+.3*sin(uTime*.4+seed.x*30.);
        float s=(.08+.055*seed.w)*smoothstep(-.05,-.35,bed)*smoothstep(0.,.05,u)*(1.-smoothstep(.95,1.,u));
        s*=1.-smoothstep(45.,70.,distance(w.xyz,cameraPosition));
        vec2 q=mat2(cos(a),sin(a),-sin(a),cos(a))*position.xz*s;
        vWorld=vec3(w.x+q.x,.02+.012*sin(uTime*1.3+seed.x*40.)+position.x*s*.16*sin(uTime*.8+seed.y*30.),w.z+q.y);
        vUv=vec2((floor(seed.z*3.99)+position.x*.5+.5)*.25,position.z*.5+.5);
        vTone=.6+.55*seed.w;
        gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);
      }`,
    fragmentShader: `
      ${common}${lamps}
      uniform sampler2DArray uBits;
      uniform vec3 uTint;
      varying vec2 vUv;
      varying vec3 vWorld;
      varying float vTone;
      void main(){
        vec4 t=texture(uBits,vec3(vUv,${bitKinds.indexOf(kind)}.));
        if(t.a<.3)discard;
        vec3 c=uTint*vTone*t.rgb*t.rgb*(uSunColor*(.25+.6*sat(uSunDir.y*2.))+uSkyAmb+lampLight(vWorld,vec3(0.,1.,0.)));
        gl_FragColor=vec4(air(c,vWorld),smoothstep(.3,.6,t.a));
      }`,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = 22;
  site.own(mesh);
}

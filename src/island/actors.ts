import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { approach, clamp, dice, mix, shared, smooth } from "./globals";
import { Spring } from "./guide";
import type { Lamp } from "./places";
import type { Actor } from "./world";

const glow = { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor } as const;

/** One spark that made it out of the fire, with a tail of smaller ones. */
export function ember(): Actor {
  const n = 90, rand = dice(9), g = new T.InstancedBufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const at = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage), trait = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) trait.set([rand(), rand()], i * 2);
  g.setAttribute("at", at);
  g.setAttribute("trait", new T.InstancedBufferAttribute(trait, 2));
  g.instanceCount = n;
  const uniforms = { ...shared, uShow: { value: 0 } };
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms, ...glow,
    vertexShader: `
      ${common}
      attribute vec4 at;
      attribute vec2 trait;
      uniform float uShow;
      varying vec2 vQ;
      varying vec3 vC;
      void main(){
        float age=at.w,lead=step(age,-.5);
        float s=lead>.5?.46*max(1.,distance(at.xyz,cameraPosition)*.075)*(.92+.08*sin(uTime*17.)*sin(uTime*7.3)):.05*(1.-age)*(.5+trait.x);
        float a=lead>.5?1.:pow(1.-age,1.6)*(.5+.5*sin(uTime*24.+trait.y*60.));
        vec4 v=viewMatrix*vec4(at.xyz,1.);
        v.xy+=position.xy*s;
        vQ=position.xy;
        vC=mix(vec3(6.,1.5,.25),vec3(9.,3.6,.9),lead)*a*uShow;
        gl_Position=projectionMatrix*v;
      }`,
    fragmentShader: `
      uniform float uInked;
      varying vec2 vQ;
      varying vec3 vC;
      void main(){
        float d=length(vQ);
        if(d>1.)discard;
        float core=exp(-d*d*90.)*1.6+exp(-d*d*18.)*.34+exp(-d*4.2)*.05*(1.-d);
        if(uInked>.5){float a=smoothstep(.02,.3,core)*min(1.,vC.r);gl_FragColor=vec4(vec3(.8,.07,.03)*a,a);return;}
        gl_FragColor=vec4(vC*core,0.);
      }`,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = 958;
  const lamp: Lamp = { at: new T.Vector3(), color: new T.Color("#ff9a4a"), reach: 9, power: 0, flicker: .25 };
  const life = new Float32Array(n).fill(2), drift = Array.from({ length: n }, () => new T.Vector3());
  let next = 1, due = 0;
  return {
    meshes: [mesh], shade: [], lamp,
    update(guide, dt, time) {
      // It bobs like something nearly weightless.
      lamp.at.copy(guide.at).add(new T.Vector3(Math.sin(time * 2.3) * .16, Math.sin(time * 3.1) * .14, Math.cos(time * 2.7) * .16));
      at.setXYZW(0, lamp.at.x, lamp.at.y, lamp.at.z, -1);
      due += dt * mix(8, 46, clamp(guide.speed / 14));
      while (due > 1) {
        due--;
        life[next] = 0;
        at.setXYZ(next, lamp.at.x, lamp.at.y, lamp.at.z);
        drift[next].set((rand() - .5) * 1.5, rand() * 1.1 - .2, (rand() - .5) * 1.5).addScaledVector(guide.velocity, .12);
        next = next % (n - 1) + 1;
      }
      for (let i = 1; i < n; i++) {
        life[i] += dt * .75;
        at.setXYZW(i, at.getX(i) + drift[i].x * dt, at.getY(i) + drift[i].y * dt, at.getZ(i) + drift[i].z * dt, Math.min(1, life[i]));
      }
      at.needsUpdate = true;
      uniforms.uShow.value = mix(uniforms.uShow.value, clamp(guide.lead * 1.6), approach(4, dt));
      lamp.power = uniforms.uShow.value * 3.4;
    },
    cut() { life.fill(2); uniforms.uShow.value = 0; },
  };
}

/** A folded letter with a red seal, tumbling along on the wind. Cut narrow, it is a strip from the grove. */
export function letter(wide = 1): Actor {
  const g = new T.PlaneGeometry(1, 1, 24, 4), uniforms = { ...shared, uBeat: { value: 0 }, uFold: { value: 0 }, uDark: { value: 0 } };
  const vertexShader = `
    ${common}
    uniform float uBeat,uFold;
    varying vec2 vUv;
    varying vec3 vN,vWorld;
    vec3 sheet(vec2 q){
      float x=q.x,w=sin(x*7.-uBeat)*.07+sin(x*13.-uBeat*1.6)*.022;
      vec3 p=vec3(q.y*.19,w*(.4+abs(x)),x*.8);
      p.x+=sin(x*5.-uBeat*.8)*.03;
      p.y+=q.y*q.y*.22*(.6+.4*sin(uBeat*.7+x*3.));
      return p;
    }
    void main(){
      vec2 q=position.xy;
      vec3 p=sheet(q),a=sheet(q+vec2(.02,0.))-p,b=sheet(q+vec2(0.,.05))-p;
      vec4 w=modelMatrix*vec4(p,1.);
      vWorld=w.xyz;vN=mat3(modelMatrix)*normalize(cross(a,b));vUv=q+.5;
      gl_Position=projectionMatrix*viewMatrix*w;
    }`;
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms, side: T.DoubleSide, vertexShader,
    fragmentShader: `
      ${common}${shadowed}${lamps}
      uniform float uDark;
      varying vec2 vUv;
      varying vec3 vN,vWorld;
      void main(){
        vec3 n=normalize(vN),to=normalize(cameraPosition-vWorld);
        if(dot(n,to)<0.)n=-n;
        // Columns of handwriting, a fold every fifth, and the seal.
        vec2 q=vUv;
        float col=fract(q.x*15.),row=texture2D(uNoise,vec2(floor(q.x*15.)*.13,q.y*1.4)).g;
        float ink=smoothstep(.3,.36,col)*smoothstep(.68,.6,col)*smoothstep(.46,.56,row)*step(.12,q.y)*step(q.y,.88)*step(.08,q.x)*step(q.x,.86);
        float fold=smoothstep(.02,0.,abs(fract(q.x*5.)-.5)-.0)*.0+smoothstep(.0,.05,abs(fract(q.x*5.+.5)-.5));
        vec3 c=mix(vec3(.05,.045,.05),vec3(.87,.82,.7)*(.84+.16*fold),1.-ink*.85);
        vec2 s=(q-vec2(.92,.3))*vec2(4.2,1.);
        c=mix(c,vec3(.62,.05,.03),step(max(abs(s.x),abs(s.y)),.13));
        float shade=shadowAt(vWorld,1.),back=pow(sat(dot(-to,uSunDir)*.5+.5),3.);
        vec3 col3=c*(uSunColor*shade*(sat(dot(n,uSunDir))*.8+.2+back*.8)+mix(uGroundAmb,uSkyAmb,.75)*1.25+lampLight(vWorld,n));
        col3+=c*vec3(.3,.27,.22)*uDark;
        gl_FragColor=vec4(air(col3,vWorld),1.);
      }` }));
  const low = new T.Mesh(g, new T.ShaderMaterial({ uniforms, side: T.DoubleSide, vertexShader, fragmentShader: "void main(){gl_FragColor=vec4(1.);}" }));
  mesh.frustumCulled = low.frustumCulled = low.matrixAutoUpdate = low.matrixWorldAutoUpdate = false;
  low.matrixWorld = mesh.matrixWorld;
  let spin = 0;
  return {
    meshes: [mesh], shade: [low],
    update(guide, dt, time, dark) {
      uniforms.uDark.value = dark;
      uniforms.uBeat.value += dt * (3 + guide.speed * .42);
      spin = mix(spin, Math.sin(time * .9) * .5 + guide.bank.x * .9, approach(3, dt));
      mesh.position.copy(guide.at);
      mesh.position.y += Math.sin(time * 1.9) * .22;
      mesh.rotation.set(-guide.pitch.x + Math.sin(time * 1.3) * .22, guide.yaw.x + Math.sin(time * .8) * .25, spin, "YXZ");
      mesh.scale.setScalar(2 * clamp(guide.lead * 3 + .001));
      mesh.scale.x *= wide;
      mesh.updateMatrixWorld();
    },
    cut() {},
  };
}

/** Koi and its shoal. The red and white one leads; the rest follow the water it has just been through. */
export function fish(geometry: T.BufferGeometry, rings: { value: T.Vector4[] }): Actor {
  // How far behind, how far to the side, how big, and what it wears.
  const shoal = [
    { late: 0, side: 0, size: 2.15, dye: "#ffffff", ink: 0 }, { late: .42, side: 1.25, size: 1.5, dye: "#ffb03a", ink: .85 }, { late: .66, side: -1.5, size: 1.65, dye: "#f6efe2", ink: .55 },
    { late: 1.02, side: .5, size: 1.25, dye: "#2c2a30", ink: .8 }, { late: 1.3, side: -.75, size: 1.4, dye: "#ff7a2c", ink: .7 }, { late: 1.62, side: 1.7, size: 1.15, dye: "#ffd9a8", ink: .75 },
  ].map(one => {
    const uniforms = { ...shared, uSwim: { value: one.late * 7 }, uTurn: { value: 0 }, uShow: { value: 0 }, uAir: { value: 0 }, uDye: { value: new T.Color(one.dye) }, uPlain: { value: one.ink } };
    const mesh = new T.Mesh(geometry, new T.ShaderMaterial({
      uniforms, transparent: true, side: T.DoubleSide,
      vertexShader: `
        ${common}
        attribute vec4 tone;
        uniform float uSwim,uTurn,uAir;
        varying vec4 vTone;
        varying vec3 vN,vWorld;
        varying float vUp;
        void main(){
          vec3 p=position;
          // The wave starts behind the gills and grows towards the tail.
          float t=sat((.55-p.z)/1.5),a=t*t*.62*sin(uSwim-t*3.6)+uTurn*t*.55;
          p.x+=a*.62;
          p.z-=uAir*t*t*.36;
          // Seen from above, the tail lies over on its side instead of standing up as a line.
          float lay=smoothstep(.5,.85,t)*(1.-uAir)*(1.15+.25*sin(uSwim-3.));
          p.xy=mat2(cos(lay),sin(lay),-sin(lay),cos(lay))*p.xy;
          vUp=p.y;
          vec4 w=modelMatrix*vec4(p,1.);
          w.y=mix(.035+p.y*.1,w.y,uAir);
          vWorld=w.xyz;vN=normalize(mat3(modelMatrix)*normal);vTone=tone;
          gl_Position=projectionMatrix*viewMatrix*w;
        }`,
      fragmentShader: `
        ${common}${lamps}
        uniform float uShow,uAir,uPlain;
        uniform vec3 uDye;
        varying vec4 vTone;
        varying vec3 vN,vWorld;
        varying float vUp;
        void main(){
          vec3 n=normalize(vN),to=normalize(cameraPosition-vWorld);
          vec3 dye=mix(vTone.rgb*vTone.rgb,uDye*(.7+.3*vTone.a),uPlain),up=vec3(0.,1.,0.);
          vec3 light=uSunColor*(.35+.65*sat(dot(n,uSunDir)))+mix(uGroundAmb,uSkyAmb,n.y*.5+.5)*1.2+lampLight(vWorld,up);
          // Ripples overhead throw moving bands of light on its back.
          float net=texture2D(uNoise,vWorld.xz*.35+uTime*.05).b*texture2D(uNoise,vWorld.xz*.5-uTime*.04).b;
          vec3 c=dye*light*(.8+1.5*net)*mix(.5,1.,vTone.a);
          float deep=sat(.12-vUp*.55);
          c=mix(c,vec3(.02,.07,.075)*light,deep);
          float mirror=pow(1.-sat(dot(to,up)),4.);
          c=mix(c,dye*(.1+light*.52)*(.7+.3*vTone.a),uAir);
          c+=uSunColor*uAir*pow(sat(dot(reflect(-to,n),uSunDir)),18.)*.3;
          gl_FragColor=vec4(air(c,vWorld),uShow*mix((1.-.56*mirror)*mix(.96,.6,deep),1.,uAir));
        }`,
    }));
    mesh.frustumCulled = false;
    mesh.renderOrder = one.late ? 21 : 21.5;
    return { ...one, mesh, uniforms, yaw: new Spring() };
  });
  const lead = shoal[0], span = 1.25, drops = splash();
  // Where the leader has been, a sample every thirtieth of a second.
  const trail: { x: number; z: number; yaw: number }[] = [];
  let due = 0, slot = 0, sampled = 0, led = 0, leap = -1;
  const ring = (rings: T.Vector4[], x: number, z: number, power: number) => { slot = (slot + 1) % rings.length; rings[slot].set(x, z, 0, power); };
  return {
    meshes: [...shoal.map(f => f.mesh), drops.mesh], shade: [],
    update(guide, dt, time) {
      const flying = smooth(.02, .68, guide.at.y);
      led = guide.lead === 1 && guide.coda === -1 && guide.outward ? led + dt : guide.coda === -1 && guide.outward && guide.lead > .1 ? led : 0;
      // Once on the way down the river it can't help itself.
      if (leap < 0 && led > 2.3 && led - dt <= 2.3) { leap = 0; drops.burst(guide.at, guide.velocity, time, 1); ring(rings.value, guide.at.x, guide.at.z, 1.9); }
      let up = 0, tilt = 0;
      if (leap >= 0) {
        leap += dt / span;
        if (leap >= 1) { leap = -1; drops.burst(guide.at, guide.velocity, time, 1.5); ring(rings.value, guide.at.x, guide.at.z, 2.4); due = .4; }
        else { up = 1.9 * 4 * leap * (1 - leap); tilt = Math.atan2(1.9 * 4 * (1 - 2 * leap) / span, Math.max(3, guide.speed)); }
      }
      const air = Math.max(flying, smooth(.05, .5, up)), show = smooth(0, .5, guide.lead) * (guide.outward || guide.coda === -1 ? 1 : 1 - smooth(.48, 1, guide.closing));
      if ((sampled += dt) > 1 / 30) { sampled = 0; trail.unshift({ x: guide.at.x, z: guide.at.z, yaw: guide.yaw.x }); if (trail.length > 70) trail.pop(); }
      for (const f of shoal) {
        const u = f.uniforms;
        u.uAir.value = f.late ? 0 : air;
        u.uSwim.value += dt * (3.4 + guide.speed * .62) * (1 - .34 * u.uAir.value) * (1 + f.late * .16);
        if (!f.late) {
          u.uTurn.value = mix(u.uTurn.value, clamp(guide.yaw.v * .8, -1, 1), approach(4, dt));
          u.uShow.value = show;
          f.mesh.position.copy(guide.at);
          f.mesh.position.y += up;
          f.mesh.rotation.set(-guide.pitch.x * flying - tilt, guide.yaw.x, guide.bank.x * flying + .5 * Math.sin(Math.PI * Math.max(0, leap)), "YXZ");
        } else {
          const p = trail[Math.min(trail.length - 1, Math.round(f.late * 30))];
          if (!p) { u.uShow.value = 0; continue; }
          const wide = f.side * (1 + .28 * Math.sin(time * .7 + f.late * 9)), x = p.x + Math.cos(p.yaw) * wide, z = p.z - Math.sin(p.yaw) * wide;
          f.yaw.turn(p.yaw + .16 * Math.cos(time * .7 + f.late * 9), 5, dt);
          u.uTurn.value = mix(u.uTurn.value, clamp(f.yaw.v * .8, -1, 1), approach(4, dt));
          // They stay in the river. When the leader takes to the air they fall away.
          u.uShow.value = mix(u.uShow.value, .88 * show * smooth(f.late, f.late + .8, trail.length / 30) * (1 - flying), approach(3, dt));
          f.mesh.position.set(x, -.02 * f.late, z);
          f.mesh.rotation.set(0, f.yaw.x, 0, "YXZ");
        }
        f.mesh.scale.setScalar(f.size);
        f.mesh.updateMatrixWorld();
      }
      due -= dt;
      for (const r of rings.value) r.z += dt;
      if (due <= 0 && guide.lead > .1 && air < .1) { due = .3; ring(rings.value, guide.at.x, guide.at.z, .8 * lead.uniforms.uShow.value); }
    },
    cut() { shoal.forEach(f => { f.uniforms.uShow.value = 0; }); trail.length = 0; led = 0; leap = -1; due = 0; drops.clear(); rings.value.forEach(r => { r.w = 0; }); },
  };
}

/** Two crowns of water: one thrown up as it leaves, one as it lands. */
function splash() {
  const n = 90, g = new T.InstancedBufferGeometry(), seed = new Float32Array(n * 4), rand = dice(91);
  g.setAttribute("position", new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  for (let i = 0; i < seed.length; i++) seed[i] = rand();
  g.setAttribute("seed", new T.InstancedBufferAttribute(seed, 4));
  g.instanceCount = n;
  const uniforms = { ...shared, uFrom: { value: [new T.Vector4(0, -99, 0, 0), new T.Vector4(0, -99, 0, 0)] }, uCarry: { value: [new T.Vector4(), new T.Vector4()] } };
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
    vertexShader: `
      ${common}
      attribute vec4 seed;
      uniform vec4 uFrom[2],uCarry[2]; // xz, started, power; carried velocity
      varying vec2 vQ;
      varying float vA;
      varying vec3 vWorld;
      void main(){
        int k=seed.w<.5?0:1;
        vec4 f=uFrom[k];
        float t=uTime-f.y-seed.z*.07,a=seed.x*6.2832,r=.2+.8*seed.y,vy=(2.2+3.4*fract(seed.w*2.))*sqrt(f.w);
        vec3 p=vec3(f.x,.03,f.z)+vec3(cos(a),0.,sin(a))*(.12+r*1.5*t*sqrt(f.w+.001))+vec3(uCarry[k].x,0.,uCarry[k].z)*.22*t;
        p.y+=vy*t-4.9*t*t;
        vWorld=p;vQ=position.xy;
        float on=step(0.,t)*step(-.02,p.y)*step(t,1.4);
        vA=on*.8;
        vec4 v=viewMatrix*vec4(p,1.);
        vec2 run=(viewMatrix*vec4(cos(a)*r,vy-9.8*t,sin(a)*r,0.)).xy;
        float l=length(run);
        run=l>.01?run/l:vec2(0.,1.);
        float s=(.018+.03*seed.z)*on;
        v.xy+=(vec2(-run.y,run.x)*position.x+run*position.y*(1.+l*.22))*s;
        gl_Position=projectionMatrix*v;
      }`,
    fragmentShader: `${common}varying vec2 vQ;varying float vA;varying vec3 vWorld;void main(){float d=dot(vQ,vQ);if(d>1.||vA<=0.)discard;vec3 to=normalize(vWorld-cameraPosition);vec3 c=uSkyAmb*1.3+uSunColor*(.25+1.4*pow(sat(dot(to,uSunDir)),6.));float a=(1.-d)*vA;gl_FragColor=vec4(air(c,vWorld)*a,a);}`,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = 951;
  return {
    mesh,
    burst(at: T.Vector3, going: T.Vector3, time: number, power: number) { const k = power > 1 ? 1 : 0; uniforms.uFrom.value[k].set(at.x, time, at.z, power); uniforms.uCarry.value[k].set(going.x, 0, going.z, 0); },
    clear() { uniforms.uFrom.value.forEach(v => v.set(0, -99, 0, 0)); },
  };
}

/** Folded from one sheet. It flies the way a hand would fly it: a few beats, then a long glide. */
export function crane(geometry: T.BufferGeometry): Actor {
  const uniforms = { ...shared, uFlap: { value: new T.Vector2() } };
  const vertexShader = `
    ${common}
    attribute vec4 tone;
    attribute vec2 part;
    uniform vec2 uFlap;
      varying vec3 vN,vWorld;
      varying vec4 vTone;
      varying float vTip;
      void main(){
        vec3 p=position,n=normal;
        vTip=abs(p.x)*part.y;
      if(part.y>.5){
        // Paper creases. It does not bend.
        float s=p.x<0.?-1.:1.;
        p.x*=s;n.x*=s;
        if(p.x>.605){vec2 j=vec2(.605,.14);float b=uFlap.y;mat2 r=mat2(cos(b),sin(b),-sin(b),cos(b));p.xy=r*(p.xy-j)+j;n.xy=r*n.xy;}
        vec2 j=vec2(.02,.13);float a=uFlap.x;mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));
        p.xy=r*(p.xy-j)+j;n.xy=r*n.xy;
        p.x*=s;n.x*=s;
      }
      vec4 w=modelMatrix*vec4(p,1.);
      vWorld=w.xyz;vN=mat3(modelMatrix)*n;vTone=tone;
      gl_Position=projectionMatrix*viewMatrix*w;
    }`;
  const mesh = new T.Mesh(geometry, new T.ShaderMaterial({
    uniforms, side: T.DoubleSide, vertexShader, fragmentShader: `
      ${common}${shadowed}${lamps}
      varying vec3 vN,vWorld;
      varying vec4 vTone;
      varying float vTip;
      void main(){
        vec3 n=normalize(cross(dFdx(vWorld),dFdy(vWorld))),to=normalize(cameraPosition-vWorld);
        if(dot(n,to)<0.)n=-n;
        vec3 c=mix(vTone.rgb*vTone.rgb,vec3(.68,.032,.012),smoothstep(.78,.81,vTip));
        c*=.92+.16*texture2D(uNoise,vWorld.xz*.7+vWorld.y).g;
        float shade=shadowAt(vWorld+n*.08,1.),through=pow(sat(dot(-to,uSunDir)*.5+.5),3.);
        vec3 col=c*(uSunColor*shade*(sat(dot(n,uSunDir))*.85+.12+through*.45)+mix(uGroundAmb,uSkyAmb,n.y*.5+.5)*1.1+lampLight(vWorld,n));
        gl_FragColor=vec4(air(col,vWorld),1.);
      }` }));
  const low = new T.Mesh(geometry, new T.ShaderMaterial({ uniforms, side: T.DoubleSide, vertexShader, fragmentShader: "void main(){gl_FragColor=vec4(1.);}" }));
  mesh.frustumCulled = low.frustumCulled = low.matrixAutoUpdate = low.matrixWorldAutoUpdate = false;
  low.matrixWorld = mesh.matrixWorld;
  let beat = 0, effort = .4;
  return {
    meshes: [mesh], shade: [low],
    update(guide, dt, time) {
      effort = mix(effort, clamp(.25 + Math.sin(guide.pitch.x) * 1.6 + .55 * Math.max(0, Math.sin(time * .8))), approach(1.6, dt));
      beat += dt * mix(3, 8.5, effort);
      const a = Math.sin(beat) * .6 * effort;
      uniforms.uFlap.value.set(.2 + a, .12 + Math.sin(beat - .8) * .4 * effort);
      mesh.position.copy(guide.at);
      mesh.position.y += Math.sin(time * 1.1) * .08 - a * .07;
      mesh.rotation.set(-guide.pitch.x * .7, guide.yaw.x, guide.bank.x, "YXZ");
      mesh.scale.setScalar(1.25 * clamp(guide.lead * 3 + .001));
      mesh.updateMatrixWorld();
    },
    cut() {},
  };
}

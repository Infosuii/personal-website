import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { shared } from "./globals";
import type { Site } from "./places";

export type Way = { at(t: number): [number, number]; length: number };

export function way(points: [number, number][]): Way {
  const c = new T.CatmullRomCurve3(points.map(([x, z]) => new T.Vector3(x, 0, z)), false, "centripetal"), length = c.getLength();
  return { length, at: t => { const p = c.getPointAt(Math.min(1, Math.max(0, t))); return [p.x, p.z]; } };
}

/** Old paving, worn round and sunk into the moss. Standing water fills the hollows, holds the sky and rings with every drop. */
export function road(site: Site, line: Way, width: number) {
  const n = Math.ceil(line.length / .7), across = 8, position: number[] = [], uv: number[] = [], index: number[] = [];
  for (let i = 0; i <= n; i++) {
    const [x, z] = line.at(i / n), [a, b] = line.at((i + .5) / n), [c, d] = line.at((i - .5) / n), l = Math.hypot(a - c, b - d) || 1, nx = -(b - d) / l, nz = (a - c) / l;
    for (let j = 0; j <= across; j++) {
      const s = j / across * 2 - 1, px = x + nx * s * width, pz = z + nz * s * width, p = site.point(px, site.y(px, pz) + .05 - .03 * s * s, pz);
      position.push(p.x, p.y, p.z);
      uv.push(s, i / n * line.length);
      if (i && j) { const q = i * (across + 1) + j, r = q - across - 1; index.push(r - 1, r, q, q, q - 1, r - 1); }
    }
  }
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(position, 3));
  g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  g.setIndex(index);
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms: { ...shared, uWide: { value: width } }, side: T.DoubleSide, alphaToCoverage: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    vertexShader: "varying vec2 vUv;varying vec3 vWorld;void main(){vUv=uv;vWorld=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);}",
    fragmentShader: `
      ${common}${shadowed}${lamps}
      varying vec2 vUv;
      varying vec3 vWorld;
      uniform float uWide;
      vec2 ripple(vec2 p,float seed){
        vec2 i=floor(p),f=fract(p)-.5;
        vec3 h=hash32(i+seed);
        float t=fract(uTime*(.9+.5*h.z)+h.x),d=length(f-(h.xy-.5)*.5),e=d-t*.42;
        return (f/max(d,.03))*sin(e*34.)*exp(-e*e*190.)*(1.-t)*(1.-t)*step(.3,h.z);
      }
      void main(){
        vec2 p=vWorld.xz;
        vec4 g=texture2D(uNoise,p*.13),f=texture2D(uNoise,p*.61),b=texture2D(uNoise,p*.047+.2),s=texture2D(uNoise,p*2.3);
        // Stones first: the nearest two in a loose grid, and how far this point is from the joint between them.
        vec2 cell=vec2(vUv.x*uWide*1.5,vUv.y*1.72);
        cell+=(vec2(g.r,g.g)-.5)*.16;
        vec2 home=floor(cell),in_=fract(cell),near=vec2(0.),mine=vec2(0.);
        float best=9.,joint=9.;
        for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(i,j),v=o+.5+(hash22(home+o)-.5)*.78-in_;float d=dot(v,v);if(d<best){best=d;near=v;mine=home+o;}}
        for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(i,j),v=o+.5+(hash22(home+o)-.5)*.78-in_,w=v-near;float d=dot(w,w);if(d>.0001)joint=min(joint,dot(.5*(near+v),w*inversesqrt(d)));}
        vec3 own=hash32(mine+3.);
        float wide=abs(vUv.x)+.34*(g.r-.5)+.2*(f.r-.5)+.24*(own.x-.5),edge=1.-smoothstep(.72,1.04,wide);
        if(edge<.04)discard;
        float dist=distance(vWorld,cameraPosition),fine=1.-smoothstep(12.,42.,dist),slab=smoothstep(.025,.075+.04*own.y,joint+.03*(f.r-.5))*step(own.z,.96);
        slab=mix(.86,slab,1.-smoothstep(26.,60.,dist));
        vec3 to=normalize(cameraPosition-vWorld);
        float rut=1.-smoothstep(.0,.16,abs(abs(vUv.x)-.36));
        float pool=smoothstep(.56,.62,b.g*.75+g.r*.25+.05*rut+.06*(f.g-.5)-.05*slab+.09*(own.y-.5));
        vec2 r=(ripple(p*1.7,1.)+ripple(p*2.3+.4,7.))*.55;
        // Each slab settled at its own angle and rolls off into the joint.
        vec2 fall=near*inversesqrt(best+.001)*(1.-smoothstep(.03,.13,joint))*-.5*fine,tip=(own.xy-.5)*.16;
        vec3 n=normalize(mix(vec3((f.r-.5)*.34+fall.x+tip.x,1.,(f.g-.5)*.34+fall.y+tip.y),vec3(r.x*.7,1.,r.y*.7),pool));
        vec3 bounce=reflect(-to,n);bounce.y=abs(bounce.y);
        // Granite in three greys, with moss and black earth between.
        vec3 stone=mix(vec3(.034,.037,.041),vec3(.092,.094,.092),own.x)*mix(vec3(1.),vec3(1.12,1.,.86),own.y*own.z)*(.62+.5*f.g+.35*s.g);
        vec3 gap=mix(vec3(.013,.013,.01),vec3(.026,.046,.016),smoothstep(.38,.6,g.g+.3*(f.r-.5)));
        stone=mix(stone,vec3(.032,.055,.02)*(.7+.7*s.g),smoothstep(.62,.95,wide+.4*(g.g-.5))*.85);
        vec3 mud=mix(gap,stone,slab);
        vec3 light=uSunColor*shadowAt(vWorld,2.)*sat(dot(n,uSunDir))+mix(uGroundAmb,uSkyAmb,.8);
        vec3 lamp=lampLight(vWorld,n);
        // Wet stone keeps its own colour and gives the light back as a shine.
        lamp=mix(vec3(dot(lamp,vec3(.3,.5,.2))),lamp,.2);
        vec3 c=mud*(light+lamp*.55);
        float shine=mix(.03+.12*slab,.6,pool)*(.08+.92*pow(1.-sat(dot(to,n)),3.));
        c=mix(c,skyBase(bounce)*.8,sat(shine*1.7));
        // Lanterns stretch across the wet ground towards you.
        for(int i=0;i<8;i++){
          if(i>=uLampCount)break;
          vec3 v=uLamps[i].xyz-vWorld;
          float d=length(v),s=pow(sat(dot(bounce,v/d)),mix(16.,90.,pool));
          c+=uLampColor[i]*s*mix(.02+.13*slab*(.5+own.y),.6,pool)/(1.+d*d*.035);
        }
        // Leave the wet track as exposed paper against the fallen cedar.
        if(uInked>.5)c=mix(c,vec3(.2+.34*slab+.12*pool+.1*(own.x-.5)),.8*edge);
        gl_FragColor=vec4(air(c,vWorld),smoothstep(.04,.45,edge));
      }`,
  }));
  mesh.renderOrder = 8;
  return mesh;
}

/** Dresses a plain shape in the kit's own surface. */
export function plainKit(g: T.BufferGeometry, color: string, kind = 3) {
  const n = g.getAttribute("position").count, c = new T.Color(color), tone = new Uint8Array(n * 4), part = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) { tone.set([Math.sqrt(c.r) * 255, Math.sqrt(c.g) * 255, Math.sqrt(c.b) * 255, 255], i * 4); part.set([kind, 0], i * 2); }
  g.setAttribute("tone", new T.BufferAttribute(tone, 4, true));
  g.setAttribute("part", new T.BufferAttribute(part, 2));
  return g;
}

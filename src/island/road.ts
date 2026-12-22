import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { shared } from "./globals";
import type { Site } from "./places";

export type Way = { at(t: number): [number, number]; length: number };

export function way(points: [number, number][]): Way {
  const c = new T.CatmullRomCurve3(points.map(([x, z]) => new T.Vector3(x, 0, z)), false, "centripetal"), length = c.getLength();
  return { length, at: t => { const p = c.getPointAt(Math.min(1, Math.max(0, t))); return [p.x, p.z]; } };
}

/** Wet earth and standing water, laid over the ground. Puddles hold the sky and every ripple the rain makes. */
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
    uniforms: { ...shared }, side: T.DoubleSide, alphaToCoverage: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    vertexShader: "varying vec2 vUv;varying vec3 vWorld;void main(){vUv=uv;vWorld=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);}",
    fragmentShader: `
      ${common}${shadowed}${lamps}
      varying vec2 vUv;
      varying vec3 vWorld;
      vec2 ripple(vec2 p,float seed){
        vec2 i=floor(p),f=fract(p)-.5;
        vec3 h=hash32(i+seed);
        float t=fract(uTime*(.9+.5*h.z)+h.x),d=length(f-(h.xy-.5)*.5),e=d-t*.42;
        return (f/max(d,.03))*sin(e*52.)*exp(-e*e*420.)*(1.-t)*step(.3,h.z);
      }
      void main(){
        vec2 p=vWorld.xz;
        vec4 g=texture2D(uNoise,p*.13),f=texture2D(uNoise,p*.61),b=texture2D(uNoise,p*.047+.2),s=texture2D(uNoise,p*2.3);
        float edge=1.-smoothstep(.6,1.,abs(vUv.x)+.5*(g.r-.5)+.35*(f.r-.5));
        if(edge<.04)discard;
        vec3 to=normalize(cameraPosition-vWorld);
        float rut=1.-smoothstep(.0,.16,abs(abs(vUv.x)-.36));
        float pool=smoothstep(.53,.6,b.g*.75+g.r*.25+.13*rut+.05*(f.g-.5));
        vec2 r=(ripple(p*1.7,1.)+ripple(p*2.3+.4,7.))*.55;
        vec3 n=normalize(mix(vec3((f.r-.5)*.7,1.,(f.g-.5)*.7),vec3(r.x,1.,r.y),pool));
        vec3 bounce=reflect(-to,n);bounce.y=abs(bounce.y);
        // Trodden gravel, darkest where the water has just left it.
        vec3 mud=mix(vec3(.03,.027,.022),vec3(.088,.078,.062),f.g*.45+.25*f.b+.5*(s.g-.2))*(1.-.35*rut)*(1.-.45*smoothstep(.42,.55,b.g*.75+g.r*.25+.13*rut));
        vec3 light=uSunColor*shadowAt(vWorld,2.)*sat(dot(n,uSunDir))+mix(uGroundAmb,uSkyAmb,.8);
        vec3 c=mud*(light+lampLight(vWorld,n)*.95);
        float shine=mix(.035,.55,pool)*(.1+.9*pow(1.-sat(dot(to,n)),3.));
        c=mix(c,skyBase(bounce)*.8,sat(shine*1.7));
        // Lanterns stretch across the wet ground towards you.
        for(int i=0;i<8;i++){
          if(i>=uLampCount)break;
          vec3 v=uLamps[i].xyz-vWorld;
          float d=length(v),s=pow(sat(dot(bounce,v/d)),mix(9.,70.,pool));
          c+=uLampColor[i]*s*mix(.1,.62,pool)/(1.+d*d*.035);
        }
        // Leave the wet track as exposed paper against the fallen cedar.
        if(uInked>.5)c=mix(c,vec3(.39+.15*pool+.08*f.g-.13*rut),.76*edge);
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

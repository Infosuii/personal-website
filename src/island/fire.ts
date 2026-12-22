import * as T from "three";
import { common } from "./glsl";
import { dice, shared } from "./globals";

export type Blaze = { at: T.Vector3; size: number; smoke: number };

/** Signal fires: a flame, its sparks and a column of smoke that leans with the wind. */
export function fires(blazes: Blaze[]) {
  const group = new T.Group(), n = blazes.length, rand = dice(12);
  const lit = Array.from({ length: Math.max(1, n) }, () => 0);
  const uniforms = { ...shared, uLit: { value: lit } };
  const blend = { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor } as const;
  const quad = () => {
    const g = new T.InstancedBufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3));
    g.setIndex([0, 1, 2, 0, 2, 3]);
    return g;
  };
  const add = (g: T.InstancedBufferGeometry, attributes: Record<string, [number, number[]]>, vertexShader: string, fragmentShader: string, order: number) => {
    for (const [name, [size, data]] of Object.entries(attributes)) g.setAttribute(name, new T.InstancedBufferAttribute(new Float32Array(data), size));
    g.instanceCount = Object.values(attributes)[0][1].length / Object.values(attributes)[0][0];
    const mesh = new T.Mesh(g, new T.ShaderMaterial({ uniforms, ...blend, vertexShader, fragmentShader }));
    mesh.frustumCulled = false;
    mesh.renderOrder = order;
    group.add(mesh);
  };

  const at: number[] = [], own: number[] = [];
  blazes.forEach((b, i) => { for (const k of [0, 1]) { at.push(b.at.x, b.at.y, b.at.z, b.size * (k ? .72 : 1)); own.push(i, k); } });
  add(quad(), { at: [4, at], own: [2, own] }, `
    ${common}
    attribute vec4 at;
    attribute vec2 own;
    uniform float uLit[${Math.max(1, n)}];
    varying vec2 vUv;
    varying vec3 vWorld;
    varying vec3 vOwn;
    void main(){
      float lit=uLit[int(own.x+.5)];
      vec3 to=normalize(vec3(cameraPosition.x-at.x,0.,cameraPosition.z-at.z));
      vec3 side=vec3(to.z,0.,-to.x);
      float h=at.w*(lit*(1.25-.25*lit)+.35*sin(lit*PI));
      vec3 p=at.xyz+side*position.x*at.w*.62*sqrt(max(lit,0.))+vec3(0.,position.y*h*1.7-.12*at.w,0.)+to*(own.y*.1);
      p.xz+=uWind.xy*position.y*position.y*h*.34*uWind.z;
      vWorld=p;vUv=vec2(position.x,position.y);vOwn=vec3(own,lit);
      gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
    }`, `
    ${common}
    varying vec2 vUv;
    varying vec3 vWorld;
    varying vec3 vOwn;
    void main(){
      if(vOwn.z<.01)discard;
      float t=uTime*1.15+vOwn.x*3.7+vOwn.y*1.9,y=vUv.y;
      vec2 q=vec2(vUv.x*.36+vOwn.x*.37,y*.4-t*.62);
      float a=texture2D(uNoise,q).r,b=texture2D(uNoise,q*2.3+vec2(.2,-t*.35)).g;
      float x=vUv.x+(a-.5)*1.15*y+(b-.5)*.5*y;
      float w=mix(.62,.06,pow(y,.75))*(.72+.5*smoothstep(0.,.13,y));
      float body=1.-smoothstep(w*.35,w,abs(x));
      float tongue=smoothstep(.28,.62,a*.62+b*.52+.34-y*.62);
      float f=body*tongue*(1.-smoothstep(.72,1.,y));
      if(f<.01)discard;
      if(uInked>.5){float a=smoothstep(.04,.34,f);gl_FragColor=vec4(mix(vec3(.62,.035,.02),vec3(.95,.16,.05),smoothstep(.5,1.1,f*(1.3-y)))*a,a);return;}
      float heat=f*(1.25-y*.9);
      vec3 c=mix(vec3(1.7,.12,.012),vec3(3.6,1.05,.12),smoothstep(.12,.5,heat));
      c=mix(c,vec3(5.6,3.5,1.35),smoothstep(.55,1.05,heat));
      gl_FragColor=vec4(c*f*1.35*(1.-airDepth(vWorld)*.65),f*.35);
    }`, 940);

  const spark: number[] = [], seed: number[] = [];
  blazes.forEach((b, i) => { for (let k = 0; k < 34; k++) { spark.push(b.at.x, b.at.y, b.at.z, i); seed.push(rand(), rand(), rand(), b.size); } });
  add(quad(), { at: [4, spark], seed: [4, seed] }, `
    ${common}
    attribute vec4 at,seed;
    uniform float uLit[${Math.max(1, n)}];
    varying vec2 vUv;
    varying float vA;
    void main(){
      float lit=uLit[int(at.w+.5)],life=fract(uTime*(.2+.24*seed.x)+seed.y);
      vec3 p=at.xyz;
      p.y+=seed.w*(.5+life*(3.2+3.8*seed.z));
      p.xz+=uWind.xy*uWind.z*life*life*seed.w*4.6;
      p+=vec3(sin(life*9.+seed.x*20.),0.,cos(life*8.+seed.y*20.))*(.16+.55*life)*seed.w*.55;
      vec4 v=viewMatrix*vec4(p,1.);
      float d=-v.z;
      v.xy+=(position.xy*vec2(1.,2.)-vec2(0.,1.))*(.018+.022*seed.z)*(1.+d*.024);
      vUv=position.xy*vec2(1.,2.)-vec2(0.,1.);
      vA=lit*smoothstep(0.,.06,life)*(1.-life)*(.45+.55*sin(uTime*21.+seed.x*60.));
      gl_Position=projectionMatrix*v;
    }`, `
    varying vec2 vUv;
    varying float vA;
    void main(){
      float d=dot(vUv,vUv);
      if(d>1.||vA<.01)discard;
      gl_FragColor=vec4(vec3(7.,2.1,.42)*exp(-d*3.4)*vA,0.);
    }`, 945);

  const puff: number[] = [], trait: number[] = [];
  blazes.forEach((b, i) => { if (b.smoke) for (let k = 0; k < 30; k++) { puff.push(b.at.x, b.at.y + b.size * .8, b.at.z, i); trait.push((k + rand() * .6) / 30, rand(), rand(), b.smoke); } });
  if (puff.length) add(quad(), { at: [4, puff], seed: [4, trait] }, `
    ${common}
    attribute vec4 at,seed;
    uniform float uLit[${Math.max(1, n)}];
    varying vec2 vUv;
    varying vec4 vS;
    varying vec3 vWorld;
    void main(){
      float lit=uLit[int(at.w+.5)],life=fract(uTime*.034+seed.x);
      float h=seed.w*pow(life,.82);
      vec3 p=at.xyz;
      p.y+=h;
      p.xz+=uWind.xy*uWind.z*(pow(life,1.7)*seed.w*1.05);
      p.xz+=(seed.yz-.5)*(.7+life*seed.w*.16)+vec2(sin(life*7.+at.w),cos(life*6.+at.w))*life*1.1;
      float size=mix(1.,seed.w*.3,pow(life,.7))*(.8+.5*seed.y);
      vec4 v=viewMatrix*vec4(p,1.);
      float a=seed.y*6.28+uTime*.09*(seed.z-.5);
      vec2 q=position.xy*vec2(1.,2.)-vec2(0.,1.);
      v.xy+=mat2(cos(a),sin(a),-sin(a),cos(a))*q*size;
      vUv=q;vWorld=p;
      vS=vec4(life,seed.y,lit*smoothstep(0.,.05,life)*(1.-smoothstep(.5,1.,life)),h);
      gl_Position=projectionMatrix*v;
    }`, `
    ${common}
    varying vec2 vUv;
    varying vec4 vS;
    varying vec3 vWorld;
    void main(){
      float r=length(vUv);
      if(r>1.||vS.z<.01)discard;
      vec2 q=vUv*.17+vec2(vS.y*3.,vS.y*7.);
      float n=texture2D(uNoise,q).r*.7+texture2D(uNoise,q*2.7+uTime*.01).g*.35;
      float a=smoothstep(1.,.15,r+(n-.52)*1.5)*vS.z*.62;
      if(a<.004)discard;
      vec3 eye=normalize(cameraPosition-vWorld);
      float back=pow(sat(dot(-eye,uSunDir)*.5+.5),5.);
      vec3 amb=mix(uGroundAmb,uSkyAmb,.6);
      vec3 c=vec3(.05,.045,.052)*(amb*1.5+uSunColor*(.3+back*.8*(1.-a)*n));
      c+=vec3(1.5,.36,.07)*exp(-vS.w*.6)*.4*n;
      c=mix(c,airTint(-eye),airDepth(vWorld)*.8);
      gl_FragColor=vec4(c*a,a);
    }`, 930);
  return { group, lit };
}

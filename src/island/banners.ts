import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { shared } from "./globals";

export type Banner = { at: T.Matrix4; dye: string; mark: number };

/** Nobori: tall cloth on a pole, held along the top. Each one catches the gusts as they cross the field. */
export function banners(list: Banner[], size: [width: number, height: number], torn = 0) {
  const [w, h] = size, n = list.length;
  const sheet = new T.PlaneGeometry(1, 1, 12, 28).translate(.5, -.5, 0);
  const pole = new T.CylinderGeometry(.026, .036, h * 1.13, 7).translate(0, h * .565, 0);
  const arm = new T.CylinderGeometry(.019, .019, w + .12, 6).rotateZ(Math.PI / 2).translate(w * .5, h * 1.08, 0);
  const uniforms = { ...shared, uSize: { value: new T.Vector3(w, h, torn) } };
  const vertex = `
    ${common}
    uniform vec3 uSize;
    attribute vec4 dye;
    varying vec2 vUv;
    varying vec3 vN,vWorld;
    varying vec4 vDye;
    vec3 clothPoint(vec2 q,float phase,vec2 wind,float pressure){
      // Sewn to the pole and crossbar. The free corner catches up last.
      float x=q.x,y=q.y,slack=x*(2.-x)*smoothstep(0.,.24,y)*(.47+.53*y);
      float fold=x*4.5*wind.x+y*5.4-phase;
      float ripple=.115*sin(fold)+.044*sin(x*8.1*wind.x+y*9.6-1.52*phase);
      float bow=slack*(wind.y*pressure*.34+ripple*(.38+pressure));
      float takeup=slack*(.032+.061*pressure*(1.-wind.x))+.24*bow*bow;
      return vec3((x-takeup)*uSize.x,-y*uSize.y+uSize.x*(.095*bow*bow+.026*slack*sin(fold)),bow*uSize.x);
    }
    void main(){
      mat4 m=modelMatrix*instanceMatrix;
      vec2 wind=vec2(dot(normalize(m[0].xz),uWind.xy),dot(normalize(m[2].xz),uWind.xy));
      float pressure=min(1.3,windAt(m[3].xz).x);
      // uWind.w is accumulated travel, not elapsed time times the latest gust.
      float phase=uTime*2.15+uWind.w*.37-dot(m[3].xz,vec2(.7,.9));
      vec2 q=vec2(position.x,-position.y);
      vec3 p=clothPoint(q,phase,wind,pressure);
      vec3 a=clothPoint(q+vec2(.01,0.),phase,wind,pressure)-p,b=clothPoint(q+vec2(0.,.01),phase,wind,pressure)-p;
      p.y+=uSize.y*1.08;
      vec4 world=m*vec4(p,1.);
      vWorld=world.xyz;vN=normalize(mat3(m)*cross(b,a));vUv=q;vDye=dye;
      gl_Position=projectionMatrix*viewMatrix*world;
    }`;
  const weave = `
      uniform vec3 uSize;
      varying vec2 vUv;
      varying vec4 vDye;
      float weave(){
        float rag=texture2D(uNoise,vec2(vUv.x*.31+vDye.a*.17,vUv.y*.6)).g;
        if(uSize.z>0.){
          float hole=texture2D(uNoise,vUv*vec2(.5,1.6)+vDye.a).r;
          if(vUv.y>1.-uSize.z*(.06+.5*sq(rag))||hole>1.02-uSize.z*.24*vUv.y)discard;
        }
        return rag;
      }`;
  const cloth = new T.ShaderMaterial({
    uniforms, side: T.DoubleSide, vertexShader: vertex, fragmentShader: `
      ${common}${shadowed}${lamps}${weave}
      varying vec3 vN,vWorld;
      float printEdge(float d){
        float aa=max(.004,.55*fwidth(d));
        return 1.-smoothstep(-aa,aa,d);
      }
      void main(){
        float rag=weave();
        vec3 n=normalize(vN),eye=normalize(cameraPosition-vWorld);
        if(!gl_FrontFacing)n=-n;
        vec2 q=(vUv-vec2(.5,.17))*vec2(uSize.x,uSize.y)/uSize.x;
        float r=length(q),mark;
        if(vDye.a<.5)mark=min(abs(r-.2725)-.0525,r-.095);
        else if(vDye.a<1.5)mark=abs(abs(q.x)+abs(q.y)-.2475)-.0875;
        else if(vDye.a<2.5)mark=max(abs(q.x)-.295,abs(abs(q.y)-.17)-.055);
        else if(vDye.a<3.5)mark=max(r-.325,-r*(cos(atan(q.y,q.x)*3.)+.25));
        else mark=max(r-.335,.055-min(abs(q.x),abs(q.y)));
        float bands=min(abs(vUv.y-.745)-.02,abs(vUv.y-.8)-.0075);
        float ink=max(printEdge(mark),printEdge(bands));
        float light=dot(vDye.rgb,vec3(.3,.6,.1));
        vec3 dye=mix(vDye.rgb,light>.35?vec3(.03,.028,.03):vec3(.78,.73,.62),ink*.92)*(.78+.4*rag);
        float shade=shadowAt(vWorld+uSunDir*.08,2.),through=pow(sat(dot(-eye,uSunDir)*.5+.5),3.)*.78;
        float diffuse=sat(dot(n,uSunDir)*.68+.32)+through;
        // The lighter council silks transmit light from the back of each fold.
        float silk=1.-uSize.z;
        vec3 fill=mix(uGroundAmb,uSkyAmb,.54+.4*n.y)*(1.1+silk*.65);
        vec3 sun=uSunColor*(shade*diffuse+silk*(.12+.18*abs(dot(n,uSunDir)))*(1.-.55*shade));
        vec3 c=dye*(sun+fill+lampLight(vWorld,n));
        gl_FragColor=vec4(air(c,vWorld),1.);
      }` });
  const flat = `${common}${weave}void main(){weave();gl_FragColor=vec4(1.);}`;
  const stick = new T.ShaderMaterial({
    uniforms, vertexShader: `${common}varying vec3 vWorld,vN;void main(){vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vWorld=w.xyz;vN=normalize(mat3(instanceMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `${common}${lamps}varying vec3 vWorld,vN;void main(){vec3 c=vec3(.05,.036,.026)*(uSunColor*sat(dot(vN,uSunDir)*.8+.2)+uSkyAmb*.8+lampLight(vWorld,vN));gl_FragColor=vec4(air(c,vWorld),1.);}` });
  const dye = new Float32Array(n * 4), c = new T.Color();
  list.forEach((b, i) => dye.set([...c.set(b.dye).toArray(), b.mark], i * 4));
  sheet.setAttribute("dye", new T.InstancedBufferAttribute(dye, 4));
  const make = (g: T.BufferGeometry, m: T.Material) => {
    const mesh = new T.InstancedMesh(g, m, n);
    list.forEach((b, i) => mesh.setMatrixAt(i, b.at));
    mesh.frustumCulled = false;
    return mesh;
  };
  const group = new T.Group(), shade = new T.Group();
  group.add(make(sheet, cloth), make(pole, stick), make(arm, stick));
  shade.add(make(sheet, new T.ShaderMaterial({ uniforms, side: T.DoubleSide, vertexShader: vertex, fragmentShader: flat })));
  const all = [...group.children, ...shade.children] as T.InstancedMesh[];
  return { group, shade, uniforms, set(i: number, at: T.Matrix4) { for (const m of all) { m.setMatrixAt(i, at); m.instanceMatrix.needsUpdate = true; } } };
}

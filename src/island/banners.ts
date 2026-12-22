import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { shared } from "./globals";

export type Banner = { at: T.Matrix4; dye: string; mark: number };

/** Nobori: tall cloth on a pole, held along the top. Each one catches the gusts as they cross the field. */
export function banners(list: Banner[], size: [width: number, height: number], torn = 0) {
  const [w, h] = size, n = list.length;
  const sheet = new T.PlaneGeometry(1, 1, 8, 22).translate(.5, -.5, 0), pole = new T.CylinderGeometry(.026, .036, 1, 7).translate(0, .5, 0);
  const uniforms = { ...shared, uSize: { value: new T.Vector3(w, h, torn) }, uTurn: { value: 0 } };
  const vertex = `
    ${common}
    uniform vec3 uSize;
    attribute vec4 dye;
    varying vec2 vUv;
    varying vec3 vN,vWorld;
    varying vec4 vDye;
    vec3 sheet(vec2 q,float seed,float blow){
      float x=q.x,y=q.y,t=uTime*(5.2+2.*blow);
      float free_=x*(.35+.65*y);
      float a=sin(x*4.6+y*3.1-t+seed)*.13+sin(x*9.-y*5.-t*1.7+seed*2.)*.045;
      vec3 p=vec3(x*uSize.x,-y*uSize.y,a*free_*uSize.x*(1.+1.5*blow));
      p.x-=free_*free_*uSize.x*.06*(1.-blow);
      p.y+=sin(x*5.-t*.8+seed)*.03*free_*uSize.x;
      return p;
    }
    void main(){
      mat4 m=modelMatrix*instanceMatrix;
      float seed=dot(m[3].xz,vec2(.7,.9)),blow=windAt(m[3].xz).x*.7;
      vec2 q=vec2(position.x,-position.y);
      vec3 p=sheet(q,seed,blow),a=sheet(q+vec2(.04,0.),seed,blow)-p,b=sheet(q+vec2(0.,.03),seed,blow)-p;
      p.y+=uSize.y*1.08;
      vec4 world=m*vec4(p,1.);
      vWorld=world.xyz;vN=normalize(mat3(m)*cross(b,a));vUv=q;vDye=dye;
      gl_Position=projectionMatrix*viewMatrix*world;
    }`;
  const cloth = new T.ShaderMaterial({
    uniforms, side: T.DoubleSide, vertexShader: vertex, fragmentShader: `
      ${common}${shadowed}${lamps}
      uniform vec3 uSize;
      varying vec2 vUv;
      varying vec3 vN,vWorld;
      varying vec4 vDye;
      void main(){
        float rag=texture2D(uNoise,vec2(vUv.x*.31+vDye.a*.17,vUv.y*.6)).g,hole=texture2D(uNoise,vUv*vec2(.5,1.6)+vDye.a).r;
        if(uSize.z>0.&&(vUv.y>1.-uSize.z*(.06+.5*sq(rag))||hole>1.02-uSize.z*.24*vUv.y))discard;
        vec3 n=normalize(vN),eye=normalize(cameraPosition-vWorld);
        if(!gl_FrontFacing)n=-n;
        vec2 q=(vUv-vec2(.5,.17))*vec2(uSize.x,uSize.y)/uSize.x;
        float r=length(q),ink=0.;
        if(vDye.a<.5)ink=smoothstep(.33,.32,r)*smoothstep(.215,.225,r)+smoothstep(.1,.09,r);
        else if(vDye.a<1.5)ink=smoothstep(.34,.33,abs(q.x)+abs(q.y))*step(.16,abs(q.x)+abs(q.y));
        else if(vDye.a<2.5)ink=smoothstep(.3,.29,abs(q.x))*smoothstep(.06,.05,abs(abs(q.y)-.17));
        else if(vDye.a<3.5)ink=smoothstep(.33,.32,r)*step(.0,sin(atan(q.y,q.x)*3.+1.57)+.25);
        else ink=smoothstep(.34,.33,r)*smoothstep(.05,.06,abs(q.x))*smoothstep(.05,.06,abs(q.y));
        ink=max(ink,step(.93,vUv.y)*0.+smoothstep(.72,.73,vUv.y)*smoothstep(.77,.76,vUv.y)+smoothstep(.79,.795,vUv.y)*smoothstep(.81,.805,vUv.y));
        float light=dot(vDye.rgb,vec3(.3,.6,.1));
        vec3 dye=mix(vDye.rgb,light>.35?vec3(.03,.028,.03):vec3(.78,.73,.62),ink*.92)*(.78+.4*rag);
        float shade=shadowAt(vWorld+n*.05,2.),through=pow(sat(dot(-eye,uSunDir)*.5+.5),3.)*.9;
        vec3 c=dye*(uSunColor*shade*(sat(dot(n,uSunDir)*.75+.25)+through)+mix(uGroundAmb,uSkyAmb,n.y*.5+.5)*1.05+lampLight(vWorld,n));
        gl_FragColor=vec4(air(c,vWorld),1.);
      }` });
  const flat = "void main(){gl_FragColor=vec4(1.);}";
  const stick = new T.ShaderMaterial({
    uniforms, vertexShader: `${common}uniform vec3 uSize;varying vec3 vWorld,vN;void main(){vec4 w=modelMatrix*instanceMatrix*vec4(position.x,position.y*uSize.y*1.13,position.z,1.);vWorld=w.xyz;vN=normalize(mat3(instanceMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`,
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
  group.add(make(sheet, cloth), make(pole, stick));
  shade.add(make(sheet, new T.ShaderMaterial({ uniforms, side: T.DoubleSide, vertexShader: vertex, fragmentShader: flat })));
  const all = [...group.children, ...shade.children] as T.InstancedMesh[];
  return { group, shade, uniforms, set(i: number, at: T.Matrix4) { for (const m of all) { m.setMatrixAt(i, at); m.instanceMatrix.needsUpdate = true; } } };
}

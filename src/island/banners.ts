import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { weave } from "./cloth";
import { shared } from "./globals";
import { Spring } from "./guide";

export type Banner = { at: T.Matrix4; dye: string; mark: number };

/** Nobori: tall cloth on a pole, held along the top. Each one catches the gusts as they cross the field. */
export function banners(list: Banner[], size: [width: number, height: number], { torn = 0, swings = false } = {}) {
  const [w, h] = size, n = list.length;
  const net = weave(list.map(b => b.at), w, h);
  const sheet = new T.PlaneGeometry(1, 1, (net.across - 1) * 2, (net.down - 1) * 2).translate(.5, -.5, 0);
  const pole = new T.CylinderGeometry(.026, .036, h * 1.13, 7).translate(0, h * .565, 0);
  const arm = new T.CylinderGeometry(.019, .019, w + .12, 6).rotateZ(Math.PI / 2).translate(w * .5, h * 1.08, 0);
  const uniforms = { ...shared, uSize: { value: new T.Vector3(w, h, torn) }, uNet: { value: net.texture } };
  const vertex = `
    ${common}
    uniform vec3 uSize;
    uniform sampler2D uNet;
    attribute vec4 dye;
    varying vec2 vUv;
    varying vec3 vN,vWorld;
    varying vec4 vDye;
    vec3 knot(int x,int y){return texelFetch(uNet,ivec2(clamp(x,0,${net.across - 1}),clamp(y,0,${net.down - 1})+gl_InstanceID*${net.down}),0).xyz;}
    // A smooth sheet through the knots of the net, with its slope each way.
    vec4 weigh(float t){float s=t*t,c=s*t;return vec4(-c+2.*s-t,3.*c-5.*s+2.,-3.*c+4.*s+t,c-s)*.5;}
    vec4 slope(float t){float s=t*t;return vec4(-3.*s+4.*t-1.,9.*s-10.*t,-9.*s+8.*t+1.,3.*s-2.*t)*.5;}
    void main(){
      vec2 q=vec2(position.x,-position.y),g=q*vec2(${net.across - 1}.,${net.down - 1}.);
      ivec2 k=ivec2(min(floor(g),vec2(${net.across - 2}.,${net.down - 2}.)));
      vec2 f=g-vec2(k);
      vec4 wx=weigh(f.x),wy=weigh(f.y),sx=slope(f.x),sy=slope(f.y);
      vec3 p=vec3(0.),a=vec3(0.),b=vec3(0.);
      for(int j=0;j<4;j++){
        vec3 r=vec3(0.),d=vec3(0.);
        for(int i=0;i<4;i++){vec3 c=knot(k.x+i-1,k.y+j-1);r+=c*wx[i];d+=c*sx[i];}
        p+=r*wy[j];a+=d*wy[j];b+=r*sy[j];
      }
      vWorld=p;vN=normalize(cross(b,a));vUv=q;vDye=dye;
      gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
    }`;
  const ragged = `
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
      ${common}${shadowed}${lamps}${ragged}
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
  const flat = `${common}${ragged}void main(){weave();gl_FragColor=vec4(1.);}`;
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
  const swivel = list.map(b => new Spring(trail(b.at))), turned = new T.Matrix4(), spun = new T.Matrix4();
  const set = (i: number, at: T.Matrix4) => { net.move(i, at); for (const m of all) { m.setMatrixAt(i, at); m.instanceMatrix.needsUpdate = true; } };
  return {
    group, shade, uniforms, dispose: net.dispose, set,
    update(dt: number, time: number) {
      // Left alone, each arm swings round its pole until the cloth streams downwind.
      if (swings) list.forEach((b, i) => {
        const a = swivel[i].turn(trail(b.at) + .16 * Math.sin(time * .7 + i * 2.1), .9 + .5 * shared.uWind.value.z, dt);
        set(i, turned.copy(b.at).multiply(spun.makeRotationY(a)));
      });
      net.update(dt, time);
    },
  };
}

/** How far to turn a pole's arm for its cloth to trail downwind. */
export function trail(at: T.Matrix4) {
  const e = at.elements, w = shared.uWind.value;
  return Math.atan2(-(e[8] * w.x + e[10] * w.y), e[0] * w.x + e[2] * w.y);
}

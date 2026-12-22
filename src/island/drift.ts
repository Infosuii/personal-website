import * as T from "three";
import { common, lamps } from "./glsl";
import { dice, shared } from "./globals";

/** What the air carries. The first four are drawn from the atlas; the rest are points of light or weather. */
export const airborne = { maple: 0, ginkgo: 1, petal: 2, paper: 3, snow: 4, ember: 5, firefly: 6, rain: 7, seed: 8 } as const;
export type Airborne = keyof typeof airborne;
export type Drift = { kind: Airborne; amount: number; tint?: string; size?: number };

const box = new T.Vector3(30, 13, 30);

/** One cloud of quads wrapped around the camera. During a ride it is part one place, part the next. */
export function drift(atlas: T.Texture, count: number) {
  const quad = new T.InstancedBufferGeometry();
  quad.setAttribute("position", new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  quad.setIndex([0, 1, 2, 0, 2, 3]);
  const rand = dice(77), seed = new Float32Array(count * 4), more = new Float32Array(count * 2);
  for (let i = 0; i < count; i++) { seed.set([rand(), rand(), rand(), rand()], i * 4); more.set([rand(), i / count], i * 2); }
  quad.setAttribute("seed", new T.InstancedBufferAttribute(seed, 4));
  quad.setAttribute("more", new T.InstancedBufferAttribute(more, 2));
  quad.instanceCount = count;
  const slot = () => ({ kind: new T.Vector4(0, 0, 1, 0), tint: new T.Color(1, 1, 1) });
  const a = slot(), b = slot();
  const uniforms = {
    ...shared, uBits: { value: atlas }, uKindA: { value: a.kind }, uKindB: { value: b.kind }, uTintA: { value: a.tint }, uTintB: { value: b.tint },
    uBlend: { value: 0 }, uSurge: { value: 0 },
  };
  const mesh = new T.Mesh(quad, new T.ShaderMaterial({
    uniforms, transparent: true, depthWrite: false, side: T.DoubleSide,
    blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
    vertexShader: `
      ${common}
      attribute vec4 seed;
      attribute vec2 more;
      uniform vec4 uKindA,uKindB;
      uniform vec3 uTintA,uTintB;
      uniform float uBlend,uSurge;
      varying vec2 vUv,vQuad;
      varying vec4 vTint;
      varying vec3 vWorld;
      varying float vKind;
      void main(){
        vec4 k=more.x<uBlend?uKindB:uKindA;
        vec3 tint=more.x<uBlend?uTintB:uTintA;
        float kind=k.x;
        vKind=kind;
        float wanted=min(1.,k.y*(1.+uSurge*2.));
        if(more.y>wanted||k.z<=0.){gl_Position=vec4(2.,2.,2.,1.);return;}
        vec3 size=vec3(${box.x}.,${box.y}.,${box.z}.);
        vec3 flow=vec3(uWindOffset.x,0.,uWindOffset.y)*(.36+.31*seed.w);
        float fall=kind<3.5?.75+.5*seed.z:kind<4.5?1.15+.5*seed.z:kind<5.5?-1.2-1.6*seed.z:kind<6.5?.0:kind<7.5?19.:.16;
        if(kind>5.5&&kind<6.5)flow*=.08;
        if(kind>7.5)flow*=.75;
        vec3 p=seed.xyz*size+flow+vec3(0.,-fall*uTime,0.);
        float t=uTime*(.7+seed.w)+seed.x*40.;
        if(kind<6.9||kind>7.5)p+=vec3(sin(t*.9),sin(t*1.3+2.)*.5,cos(t*.7))*(kind<3.5?.55:.4);
        vec3 center=cameraPosition+vec3(0.,1.5,0.);
        p=mod(p-center+size*.5,size)-size*.5+center;
        float ground=textureLod(uLand,landUv(p.xz),0.).x*8.+textureLod(uLand,landUv(p.xz),0.).y;
        if(kind>5.5&&kind<6.5)p.y=max(ground,0.)+.4+2.2*fract(seed.y*7.)+.5*sin(t*.6);
        vec3 edge=abs(p-center)/(size*.5);
        float fade=(1.-smoothstep(.72,1.,max(edge.x,max(edge.y,edge.z))))*smoothstep(-.15,.3,p.y-max(ground,-.05));
        float dist=distance(p,cameraPosition);
        fade*=smoothstep(1.2,3.5,dist)*smoothstep(0.,.06,wanted-more.y)*smoothstep(0.,.06,abs(more.x-uBlend));
        vec4 v=viewMatrix*vec4(p,1.);
        vec2 q=position.xy;
        vQuad=q;
        if(kind<3.5){
          float a=t*1.6,b=t*2.3+seed.y*9.,s=(kind<2.5?.062:.085)*(.6+.8*seed.w)*k.z*(1.+.75*uSurge);
          q=mat2(cos(a),sin(a),-sin(a),cos(a))*(q*vec2(1.,.25+.75*abs(cos(b))));
          v.xy+=q*s;
          vUv=vec2((floor(seed.z*3.99)+position.x*.5+.5)*.25,position.y*.5+.5);
          tint*=.72+.5*seed.y;
        }else if(kind>6.5&&kind<7.5){
          vec3 along=mat3(viewMatrix)*normalize(vec3(uWind.xy*4.*uWind.z,-19.).xzy);
          vec2 d=normalize(along.xy+1e-4);
          v.xy+=(vec2(-d.y,d.x)*q.x*.0055+d*q.y*.42)*k.z;
          fade*=.34;
        }else{
          float s=(kind<4.5?.026:kind<5.5?.021*(1.+.6*uSurge):kind<6.5?.036:.016)*(.5+seed.w)*k.z;
          v.xy+=q*s*(1.+dist*.018);
          if(kind>4.5&&kind<5.5)fade*=.35+.65*fract(seed.y*9.+uTime*.35);
          if(kind>5.5&&kind<6.5)fade*=pow(.5+.5*sin(uTime*(.7+seed.x)+seed.y*50.),3.);
        }
        vWorld=p;
        vTint=vec4(tint,fade);
        gl_Position=projectionMatrix*v;
      }`,
    fragmentShader: `
      ${common}${lamps}
      uniform sampler2DArray uBits;
      varying vec2 vUv,vQuad;
      varying vec4 vTint;
      varying vec3 vWorld;
      varying float vKind;
      void main(){
        vec3 eye=normalize(cameraPosition-vWorld);
        float back=pow(sat(dot(-eye,uSunDir)*.5+.5),4.);
        vec3 amb=mix(uGroundAmb,uSkyAmb,.6);
        float haze=1.-airDepth(vWorld);
        if(vKind<3.5){
          vec4 t=texture(uBits,vec3(vUv,floor(vKind+.5)));
          if(t.a<.05)discard;
          vec3 c=vTint.rgb*t.rgb*t.rgb*(uSunColor*(.5+back*.9)+amb+lampLight(vWorld,vec3(0.,1.,0.)));
          float a=t.a*vTint.a;
          gl_FragColor=vec4(mix(airTint(-eye),c,haze)*a,a);
          return;
        }
        float d=length(vQuad);
        if(vKind>6.5&&vKind<7.5){
          float a=(1.-abs(vQuad.x))*(1.-vQuad.y*vQuad.y)*vTint.a;
          gl_FragColor=vec4((amb*1.6+uSunColor*back*.6+lampLight(vWorld,vec3(0.,1.,0.)))*a,a*.35);
          return;
        }
        if(d>1.)discard;
        if(vKind>4.5&&vKind<6.5){
          float core=exp(-d*d*(vKind<5.5?9.:14.))+.16*exp(-d*3.);
          gl_FragColor=vec4(vTint.rgb*core*vTint.a*(vKind<5.5?6.5:4.),0.);
          return;
        }
        float a=smoothstep(1.,.25,d)*vTint.a*(vKind<4.5?.9:.55);
        gl_FragColor=vec4(vTint.rgb*(uSunColor*(.42+back*1.2)+amb*1.1)*a,a);
      }`,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = 950;
  const natural: Record<Airborne, string> = {
    maple: "#e2321c", ginkgo: "#ffc526", petal: "#ffd3df", paper: "#fff6e4", snow: "#ffffff", ember: "#ff7a2a", firefly: "#d7ff6a", rain: "#ffffff", seed: "#fff3da",
  };
  const set = (s: typeof a, d?: Drift) => {
    s.kind.set(d ? airborne[d.kind] : 0, d?.amount ?? 0, d ? d.size ?? 1 : 0, 0);
    s.tint.set(natural[d?.kind ?? "maple"]);
    if (d?.tint) s.tint.set(d.tint);
  };
  return {
    mesh, uniforms,
    set(from: Drift | undefined, to: Drift | undefined, t: number) { set(a, from); set(b, to); uniforms.uBlend.value = t; },
    density(q: number) { quad.instanceCount = Math.round(count * q); },
  };
}

/** The guiding wind: long pale strokes that run ahead of you, some of them looping. */
export function streams(count: number) {
  const n = 40, g = new T.InstancedBufferGeometry(), position: number[] = [], index: number[] = [];
  for (let i = 0; i <= n; i++) {
    position.push(i / n, -1, 0, i / n, 1, 0);
    if (i) index.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i - 1, 2 * i + 1, 2 * i);
  }
  g.setAttribute("position", new T.Float32BufferAttribute(position, 3));
  g.setIndex(index);
  const rand = dice(5), seed = new Float32Array(count * 4);
  for (let i = 0; i < seed.length; i++) seed[i] = rand();
  g.setAttribute("seed", new T.InstancedBufferAttribute(seed, 4));
  g.instanceCount = count;
  const uniforms = { ...shared, uShow: { value: 0 }, uSurge: { value: 0 }, uAnchor: { value: new T.Vector3() } };
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms, transparent: true, depthWrite: false, side: T.DoubleSide,
    blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
    vertexShader: `
      ${common}
      attribute vec4 seed;
      uniform float uShow,uSurge;
      uniform vec3 uAnchor;
      varying float vA;
      varying vec3 vWorld;
      vec3 flow(float s,float life,vec2 dir,vec3 o){
        vec2 side=vec2(-dir.y,dir.x);
        float d=(life*1.7-.5+s*.52)*(26.+12.*seed.y)-12.;
        vec3 p=o+vec3(dir.x*d,0.,dir.y*d);
        float w=d*.17+seed.z*30.;
        p.xz+=side*(sin(w)*1.3+sin(w*.43+2.)*2.1);
        p.y+=sin(w*.8+1.)*.5+.4*sin(w*1.7);
        // A few strokes turn a loop on the way.
        if(seed.w>.62){
          float m=(d-(seed.x*12.-3.))*.42,k=exp(-m*m*.32),a=m*2.35;
          p.y+=k*(1.-cos(a))*1.05;
          p.xz-=dir*k*sin(a)*1.5;
        }
        return p;
      }
      void main(){
        float cycle=uTime*(.17+.1*seed.y)+uSurge+seed.x*7.;
        float life=fract(cycle),turn=floor(cycle);
        vec3 h=hash32(vec2(turn,seed.x*91.));
        float on=smoothstep(h.z,h.z+.12,.2+.54*uShow);
        vec2 dir=uWind.xy,side=vec2(-dir.y,dir.x);
        vec3 o=vec3(uAnchor.x,0.,uAnchor.z)+vec3(side.x,0.,side.y)*(h.x-.5)*30.+vec3(dir.x,0.,dir.y)*(h.y-.5)*16.;
        float s=position.x;
        vec3 p=flow(s,life,dir,o),q=flow(s+.01,life,dir,o);
        float base=max(0.,textureLod(uLand,landUv(p.xz),0.).x*8.+textureLod(uLand,landUv(p.xz),0.).y);
        float lift=1.1+3.6*h.z*h.z+.8*seed.z;
        p.y+=base+lift;q.y+=base+lift;
        vec3 along=normalize(q-p),eye=normalize(cameraPosition-p);
        vec3 across=normalize(cross(along,eye));
        float dist=distance(p,cameraPosition);
        float w=sin(PI*pow(s,.6))*(.011+.016*seed.z)*(1.+dist*.035);
        p+=across*position.y*w;
        vWorld=p;
        vA=on*pow(sat(sin(PI*s)),1.3)*smoothstep(0.,.18,life)*(1.-smoothstep(.75,1.,life))*.15*uShow*smoothstep(4.,10.,dist)*(1.-smoothstep(34.,60.,dist));
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
      }`,
    fragmentShader: `
      ${common}
      varying float vA;
      varying vec3 vWorld;
      void main(){
        if(vA<.004)discard;
        vec3 c=mix(uSkyAmb*1.7+uSunColor*.55,vec3(1.),.35);
        gl_FragColor=vec4(c*vA,vA*.45);
      }`,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = 960;
  return { mesh, uniforms };
}

/** A skein of geese, very far off. */
export function geese(count = 11) {
  const g = new T.InstancedBufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute([0, 0, .5, 0, 0, -.5, -1, 0, -.15, 0, 0, .5, 1, 0, -.15, 0, 0, -.5], 3));
  const rank = new Float32Array(count * 2);
  for (let i = 0; i < count; i++) { const k = Math.ceil(i / 2); rank.set([(i % 2 ? 1 : -1) * k * 2.6 + Math.sin(i * 7) * .5, -k * 2.2 + Math.cos(i * 5) * .6], i * 2); }
  g.setAttribute("rank", new T.InstancedBufferAttribute(rank, 2));
  g.instanceCount = count;
  const uniforms = { ...shared, uFrom: { value: new T.Vector4(0, 60, 0, 0) } };
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms, side: T.DoubleSide,
    vertexShader: `
      ${common}
      attribute vec2 rank;
      uniform vec4 uFrom;
      varying vec3 vWorld;
      void main(){
        vec3 p=position*vec3(1.35,1.,1.);
        float beat=sin(uTime*5.2+rank.y*1.7+rank.x);
        p.y+=abs(position.x)*(beat*.62+.1);
        p*=1.15;
        p.xz+=rank;
        p.y+=.5*sin(uTime*.7+rank.x);
        float c=cos(uFrom.w),s=sin(uFrom.w);
        p.xz=mat2(c,-s,s,c)*p.xz;
        vWorld=uFrom.xyz+p;
        gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);
      }`,
    fragmentShader: `${common}varying vec3 vWorld;void main(){gl_FragColor=vec4(air(vec3(.016,.018,.022)+uSkyAmb*.06,vWorld),1.);}`,
  }));
  mesh.frustumCulled = false;
  return { mesh, uniforms };
}

/** Leaves coming off one tree and streaming away on the wind. */
export function shed(atlas: T.Texture, layer: number, crown: { at: T.Vector3; radius: number; height: number }, count: number, tint: string) {
  const g = new T.InstancedBufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const rand = dice(layer + 41), seed = new Float32Array(count * 4), more = new Float32Array(count * 2);
  for (let i = 0; i < count; i++) { seed.set([rand(), rand(), rand(), rand()], i * 4); more.set([rand(), rand()], i * 2); }
  g.setAttribute("seed", new T.InstancedBufferAttribute(seed, 4));
  g.setAttribute("more", new T.InstancedBufferAttribute(more, 2));
  g.instanceCount = count;
  const uniforms = { ...shared, uBits: { value: atlas }, uCrown: { value: new T.Vector4(crown.at.x, crown.at.y, crown.at.z, crown.radius) }, uTall: { value: crown.height }, uTint: { value: new T.Color(tint) } };
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms, side: T.DoubleSide, alphaToCoverage: true,
    vertexShader: `
      ${common}
      attribute vec4 seed;
      attribute vec2 more;
      uniform vec4 uCrown;
      uniform vec2 uWindTrail[18];
      uniform float uTall;
      varying vec2 vUv;
      varying vec3 vWorld,vN;
      varying float vLight;
      void main(){
        float rate=.062+.03*more.x,cycle=uTime*rate+seed.x,life=fract(cycle),turn=floor(cycle);
        vec3 h=hash32(vec2(turn*1.7,seed.y*317.));
        float a=h.x*6.2832,r=sqrt(h.y)*uCrown.w;
        vec3 p=uCrown.xyz+vec3(cos(a)*r,(h.z-.5)*uTall,sin(a)*r);
        float t=life*(15.+6.*seed.z);
        // Travel since the leaf broke free, not today's wind times its age.
        float age=life/rate,elapsed=age-fract(uTime);
        int i=int(max(0.,elapsed));
        vec2 start=elapsed<0.?mix(uWindOffset,uWindTrail[0],age/max(.0001,fract(uTime)))
                            :mix(uWindTrail[i],uWindTrail[i+1],fract(elapsed));
        vec2 path=uWindOffset-start;
        p.xz+=path*(.31+.3*seed.w);
        p.xz+=vec2(-path.y,path.x)*(.14*sin(t*.55+seed.y*9.)/max(1.,age)+(more.y-.5)*.06);
        p.y-=t*(.2+.2*seed.z)-sin(t*.9+seed.x*20.)*.65-sin(t*.37+seed.y*11.)*.8;
        float ground=max(0.,textureLod(uLand,landUv(p.xz),0.).x*8.+textureLod(uLand,landUv(p.xz),0.).y);
        p.y=max(p.y,ground+.5+.4*seed.w);
        float s=(.085+.06*seed.w)*smoothstep(0.,.03,life)*(1.-smoothstep(.93,1.,life))*smoothstep(1.8,4.,distance(p,cameraPosition));
        vec3 ax=normalize(vec3(seed.x-.5,seed.y-.2,seed.z-.5));
        float w=uTime*(1.6+2.6*seed.y)+seed.z*30.;
        vec3 u=normalize(cross(ax,vec3(.2,1.,.3))),v=cross(ax,u);
        vec3 e=u*cos(w)+v*sin(w),n=normalize(cross(e,ax));
        p+=(e*position.x+ax*position.y)*s;
        vWorld=p;vN=n;vLight=.65+.5*seed.w;
        vUv=vec2((floor(seed.z*3.99)+position.x*.5+.5)*.25,position.y*.5+.5);
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
      }`,
    fragmentShader: `
      ${common}
      uniform sampler2DArray uBits;
      uniform vec3 uTint;
      varying vec2 vUv;
      varying vec3 vWorld,vN;
      varying float vLight;
      void main(){
        vec4 t=texture(uBits,vec3(vUv,${layer}.));
        if(t.a<.35)discard;
        vec3 eye=normalize(cameraPosition-vWorld);
        float d=abs(dot(normalize(vN),uSunDir)),back=pow(sat(dot(-eye,uSunDir)*.5+.5),4.);
        vec3 c=uTint*vLight*t.rgb*t.rgb*(uSunColor*(.18+.6*d+back*1.1)+mix(uGroundAmb,uSkyAmb,.6));
        gl_FragColor=vec4(air(c,vWorld),smoothstep(.35,.6,t.a));
      }`,
  }));
  mesh.frustumCulled = false;
  return mesh;
}

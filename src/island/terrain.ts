import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { Pass, shared } from "./globals";
import { noise } from "./glsl";

const cells = 112, levels = 5;

const surface = /* glsl */`
uniform sampler2D uTip,uRoot,uSoil,uKind;
uniform float uFieldReach,uStemReach;
vec3 lit(vec3 albedo,vec3 n,vec3 world,float shade,float ao){
  float d=sat(dot(n,uSunDir)*.86+.14);
  vec3 amb=mix(uGroundAmb,uSkyAmb,n.y*.5+.5)*ao;
  return albedo*(uSunColor*d*shade+amb+lampLight(world,n));
}
`;

/** Nested grids that follow the camera, each twice as coarse as the last. */
export function terrain() {
  const group = new T.Group();
  const grid = new T.PlaneGeometry(cells, cells, cells, cells).rotateX(-Math.PI / 2);
  grid.boundingSphere = new T.Sphere(new T.Vector3(), Infinity);
  const inner = Array.from({ length: levels }, () => new T.Vector4(0, 0, 0, 0));
  const meshes = inner.map((hole, level) => {
    const cell = 2 ** level;
    const material = new T.ShaderMaterial({
      uniforms: { ...shared, uCell: { value: cell }, uHole: { value: hole } },
      vertexShader: `
        ${common}
        uniform float uCell;
        uniform vec4 uHole;
        varying vec3 vWorld;
        void main(){
          vec2 local=position.xz;
          vec2 p=local*uCell+vec2(modelMatrix[3].x,modelMatrix[3].z);
          float h=landAt(p).x;
          // Morph in world space so snapping the grid origin can't move the
          // hillside. The coarse plane's diagonal runs from +x to +z.
          vec2 edge=abs(p-cameraPosition.xz)/uCell;
          float rim=smoothstep(.7,.96,max(edge.x,edge.y)/${cells / 2}.);
          vec2 odd=mod(abs(local),2.)*uCell*vec2(1.,-1.);
          if(rim>0.&&dot(odd,odd)>0.){
            float a=landAt(p+odd).x,b=landAt(p-odd).x;
            h=mix(h,(a+b)*.5,rim);
          }
          vec2 e=abs(p-uHole.xy);
          if(max(e.x,e.y)<uHole.z-uCell*.5)h-=uCell*1.6+.6;
          vWorld=vec3(p.x,h,p.y);
          gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);
        }`,
      fragmentShader: `
        ${common}${shadowed}${lamps}${surface}
        varying vec3 vWorld;
        void main(){
          vec2 uv=landUv(vWorld.xz);
          vec3 n=landAt(vWorld.xz).yzw;
          vec4 tip=texture2D(uTip,uv),root=texture2D(uRoot,uv),soil=texture2D(uSoil,uv);
          float dist=distance(vWorld,cameraPosition);
          vec4 grain=texture2D(uNoise,vWorld.xz*.23),fine=texture2D(uNoise,vWorld.xz*1.31+.4);
          vec4 broad=texture2D(uNoise,vWorld.xz*.019);
          vec2 flowers=texture2D(uKind,uv).ba;
          float grass=sat(tip.a*3.4)*sat(root.a*1.4);
          float steep=1.-smoothstep(.62,.84,n.y+.16*(grain.r-.5));
          float near=1.-smoothstep(.18,.58,dist/uFieldReach);
          n=normalize(n+vec3(grain.r-.5,0.,grain.g-.5)*(.34+.5*steep)+near*.5*vec3(fine.r-.5,0.,fine.g-.5));
          vec3 rock=mix(vec3(.055,.058,.056),vec3(.21,.205,.19),sat(grain.g*.7+broad.g*.5-.1))*(.7+.6*fine.b);
          vec3 earth=soil.rgb*soil.rgb*(.62+.75*fine.g);
          vec3 moss=mix(root.rgb*root.rgb,tip.rgb*tip.rgb,.32);
          vec3 c=mix(earth,moss,sat(grass*1.3)*.8);
          c=mix(c,rock,steep*(1.-.55*grass));
          float snow=smoothstep(44.,72.,vWorld.y+16.*(broad.g-.5)+9.*(grain.r-.5))*smoothstep(.42,.74,n.y);
          c=mix(c,vec3(.78,.82,.88),snow);
          // Wet sand at the waterline.
          float wet=1.-smoothstep(.1,1.5,vWorld.y);
          c=mix(c,vec3(.33,.30,.245)*(.7+.5*fine.g),(1.-smoothstep(.9,2.4,vWorld.y+.6*(grain.r-.5)))*(1.-grass)*(1.-steep));
          c*=mix(1.,.45,wet*wet);
          float shade=shadowAt(vWorld,2.);
          float ao=mix(1.,.42,grass*near);
          vec3 color=lit(c,n,vWorld,shade,ao);
          // Take over before the last strip of geometry, even at laptop density.
          float far=smoothstep(.32,.82,dist/uFieldReach)*grass*(1.-steep);
          if(far>0.){
            vec2 w=windAt(vWorld.xz);
            vec3 v=normalize(cameraPosition-vWorld);
            float back=pow(sat(dot(-v,uSunDir)),3.);
            float tuft=(grain.b-.38)*.38+(broad.g-.5)*.52+(grain.r-.5)*.46;
            vec3 blade=mix(root.rgb*root.rgb,tip.rgb*tip.rgb,sat(.54+.26*w.y+tuft));
            // Lilies, silver plumes and smaller wildflowers leave different
            // flecks of colour when their heads are too small to draw.
            vec3 petal=mix(vec3(.58,.57,.55),vec3(.86,.68,.43),flowers.y);
            petal=mix(petal,vec3(.71,.018,.009),flowers.x);
            float heads=smoothstep(.3,.9,dist/uStemReach)*soil.a;
            blade=mix(blade,petal,heads*sat(.23+.23*flowers.x+.95*tuft));
            float d=sat(dot(n,uSunDir)*.6+.4);
            vec3 field=blade*(uSunColor*(d*.79+back*1.1)*mix(.4,1.,shade)+mix(uGroundAmb,uSkyAmb,.8))*(.78+.36*w.y+.24*tuft);
            color=mix(color,field,far);
          }
          gl_FragColor=vec4(air(color,vWorld),1.);
        }`,
    });
    const mesh = new T.Mesh(grid, material);
    mesh.frustumCulled = false;
    mesh.renderOrder = 2 + level;
    mesh.matrixAutoUpdate = false;
    group.add(mesh);
    return mesh;
  });
  function follow(x: number, z: number) {
    meshes.forEach((mesh, level) => {
      const step = 2 ** (level + 1);
      // Vertices at half metres fall on the centres of the height texels.
      const cx = Math.round((x - .5) / step) * step + .5, cz = Math.round((z - .5) / step) * step + .5;
      mesh.matrix.setPosition(cx, 0, cz);
      mesh.matrixWorldNeedsUpdate = true;
      if (level + 1 < levels) inner[level + 1].set(cx, cz, cells / 2 * 2 ** level, 0);
    });
  }
  follow(0, 0);
  return { group, follow };
}

const rangeSize = 6400;

/** Mountains across the strait. Real geometry, so they slide against each other as you ride. */
export function ranges(renderer: T.WebGLRenderer) {
  const target = new T.WebGLRenderTarget(1024, 1024, { type: T.HalfFloatType, depthBuffer: false });
  const pass = new Pass({
    fragmentShader: `
      precision highp float;
      ${noise}
      varying vec2 vUv;
      vec3 gully(vec2 p,vec2 along){
        vec2 cell=floor(p),f=fract(p);vec3 sum=vec3(0.);float weight=0.;
        for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
          vec2 o=vec2(i,j),v=f-o-.5-(hash22(cell+o)-.5)*.85;
          float w=exp(-dot(v,v)*3.2),phase=dot(v,along)*PI*2.;
          sum+=vec3(cos(phase),-sin(phase)*along)*w;weight+=w;
        }
        return sum/weight;
      }
      float base(vec2 p){
        float r=length(p),a=atan(p.y,p.x);
        vec2 d=p/r;
        // Leave the sea open to the north, where the journey ends.
        float gap=1.-smoothstep(-.35,.5,dot(d,vec2(0.,-1.))+.25*noised(d*3.).x);
        float s=0.,k=1.,f=.00125;
        vec2 q=p;
        for(int i=0;i<5;i++){float n=1.-abs(noised(q*f).x)*2.1;s+=n*n*k*.5;f*=2.03;k*=.47;q+=31.7;}
        float ring=smoothstep(690.,1500.,r)*(.42+.9*smoothstep(1200.,2700.,r));
        return s*ring*455.*gap-34.+20.*gap;
      }
      float h(vec2 p){
        float b=base(p);
        vec2 e=vec2(9.,0.);
        vec2 slope=vec2(base(p+e.xy)-b,base(p+e.yx)-b)/e.x;
        float a=.5,f=1.;vec3 acc=vec3(0.);
        for(int i=0;i<4;i++){
          vec2 s=slope+acc.yz*.9;
          vec3 g=gully(p*.0052*f,vec2(-s.y,s.x)/(length(s)+.2));
          acc.x+=a*g.x;acc.yz+=a*g.yz*f;a*=.5;f*=2.;
        }
        return b+acc.x*62.*smoothstep(.03,.55,length(slope));
      }
      void main(){
        vec2 p=(vUv-.5)*${rangeSize}.;
        float c=h(p),e=7.;
        vec3 n=normalize(vec3(c-h(p+vec2(e,0)),e,c-h(p+vec2(0,e))));
        float hi=floor(c/16.);
        gl_FragColor=vec4(hi,c-hi*16.,n.x,n.z);
      }`,
  });
  pass.render(renderer, target);
  renderer.setRenderTarget(null);
  pass.material.dispose();

  const around = 832, out = 104, position: number[] = [], index: number[] = [];
  for (let j = 0; j <= out; j++) {
    const r = 685 + 2370 * (j / out) ** 1.22;
    for (let i = 0; i <= around; i++) {
      const a = i / around * Math.PI * 2;
      position.push(Math.cos(a) * r, 0, Math.sin(a) * r);
      if (i && j) {
        const b = j * (around + 1) + i, t = b - around - 1;
        index.push(t - 1, t, b, b, b - 1, t - 1);
      }
    }
  }
  const geometry = new T.BufferGeometry().setAttribute("position", new T.Float32BufferAttribute(position, 3)).setIndex(index);
  geometry.boundingSphere = new T.Sphere(new T.Vector3(), Infinity);
  const mesh = new T.Mesh(geometry, new T.ShaderMaterial({
    uniforms: { ...shared, uRange: { value: target.texture }, uSnow: { value: 210 } }, side: T.DoubleSide,
    vertexShader: `
      ${common}
      uniform sampler2D uRange;
      varying vec3 vWorld;
      void main(){
        vec4 t=textureLod(uRange,position.xz/${rangeSize}.+.5,0.);
        vWorld=vec3(position.x,t.x*16.+t.y,position.z);
        gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);
      }`,
    fragmentShader: `
      ${common}
      uniform sampler2D uRange;
      uniform float uSnow;
      varying vec3 vWorld;
      void main(){
        if(vWorld.y<-2.)discard;
        vec4 t=texture2D(uRange,vWorld.xz/${rangeSize}.+.5);
        vec3 n=normalize(vec3(t.z,sqrt(max(.05,1.-dot(t.zw,t.zw))),t.w));
        vec4 g=texture2D(uNoise,vWorld.xz*.0061),f=texture2D(uNoise,vWorld.xz*.031+vec2(vWorld.y*.01));
        n=normalize(n+vec3(f.r-.5,0.,f.g-.5)*.65);
        vec3 forest=mix(vec3(.028,.042,.036),vec3(.072,.088,.058),g.r);
        vec3 rock=mix(vec3(.075,.078,.082),vec3(.2,.2,.205),f.g);
        vec3 c=mix(forest,rock,(1.-smoothstep(.62,.86,n.y+.2*(g.g-.5)))*smoothstep(20.,120.,vWorld.y));
        float snow=smoothstep(uSnow-48.,uSnow+42.,vWorld.y+95.*(g.r-.5)+36.*(f.b-.45))*smoothstep(.4,.75,n.y);
        c=mix(c,vec3(.8,.84,.9),snow);
        float d=sat(dot(n,uSunDir)*.9+.1);
        c=c*(uSunColor*d+mix(uGroundAmb,uSkyAmb,n.y*.5+.5));
        if(uInked>.5){
          // Sumi ridges: dark along the crest, dissolving into paper at the foot.
          float up=smoothstep(4.,170.,vWorld.y),away=exp(-length(vWorld-cameraPosition)*.00075);
          float face=.62+.5*dot(n,normalize(vec3(-.6,.5,.4)))+.3*(f.g-.5);
          c=mix(vec3(1.04,1.03,.99),vec3(mix(.3,.05,away))*(.6+.9*face),up*(.66+.3*away));
          gl_FragColor=vec4(c,1.);
          return;
        }
        float mist=airDepth(vWorld);
        mist*=1.-.13*smoothstep(40.,230.,vWorld.y)*exp(-length(vWorld-cameraPosition)*.00032);
        gl_FragColor=vec4(mix(c,airTint(normalize(vWorld-cameraPosition)),mist),1.);
      }`,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = 5;
  return { mesh, dispose: () => target.dispose() };
}

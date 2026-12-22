import * as T from "three";
import { common, lamps, shadowedVertex } from "./glsl";
import { shared } from "./globals";
import type { Land } from "./land";

// After Eric Wohllaib's GDC 2021 talk on the fields in Ghost of Tsushima:
// Bezier blades, Voronoi clumps, tiles that halve their density with distance.
const side = 56, cell = 6 / side;

const place = /* glsl */`
attribute vec2 seat;
uniform float uStride;
uniform float uFar;
// The same blade keeps its position and traits in every level of detail.
vec2 plant(out vec3 h,out float level){
  vec2 base=vec2(modelMatrix[3].x,modelMatrix[3].z);
  vec2 id=floor(base/${cell.toFixed(8)}+.5)+seat*uStride;
  h=hash32(mod(id,4096.)+.5);
  level=mod(id.x,4.)<.5&&mod(id.y,4.)<.5?2.:mod(id.x,2.)<.5&&mod(id.y,2.)<.5?1.:0.;
  float spread=level>1.5?3.4:level>.5?1.9:1.1;
  return (id+(hash22(mod(id,4096.)+7.7)-.5)*spread)*${cell.toFixed(8)};
}
`;

const push = /* glsl */`
vec3 parted(vec2 p){
  vec2 away=vec2(0.);
  float flat_=0.;
  for(int i=0;i<6;i++){
    vec4 t=uTouch[i];
    if(t.w<=.001)continue;
    vec2 v=p-t.xy;
    float d=length(v),f=t.w*sq(sat(1.-d/t.z));
    away+=v*inversesqrt(dot(v,v)+.0225*t.z*t.z)*f;
    flat_=max(flat_,f);
  }
  return vec3(away,flat_);
}
// Keep a consistent left and right even when a bent tip points at the eye.
vec3 ribbonSide(vec3 along,vec3 eye){
  vec3 right=vec3(viewMatrix[0].x,viewMatrix[1].x,viewMatrix[2].x);
  vec3 side=cross(along,eye);
  return normalize(side+right*max(.06,.42-dot(right,side)));
}
`;

const bladeVertex = /* glsl */`
${common}${shadowedVertex}${lamps}${place}${push}
uniform sampler2D uTip,uRoot,uClump;
uniform vec2 uBand; // where this level hands over to the next
uniform float uWiden;
varying vec3 vLit;
void main(){
  vec3 h;
  float level;
  vec2 p=plant(h,level);
  vec2 uv=landUv(p);
  vec4 tip=textureLod(uTip,uv,0.),root=textureLod(uRoot,uv,0.);
  vec4 land=landAt(p);
  // Blades beside or behind the frame stop here.
  vec4 seen=projectionMatrix*viewMatrix*vec4(p.x,land.x+.6,p.y,1.);
  if(seen.w<-1.5||abs(seen.x)>seen.w*1.06+1.6){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec3 origin=vec3(p.x,land.x-.03,p.y);
  float dist=distance(origin,cameraPosition);
  float keep=1.;
  if(level<.5)keep=1.-smoothstep(uBand.x*.62,uBand.x*.97,dist+h.x*3.);
  else if(level<1.5)keep=1.-smoothstep(uBand.y*.62,uBand.y*.97,dist+h.x*7.);
  keep*=1.-smoothstep(uFar*.72,uFar,dist+h.y*14.);
  keep*=step(h.z,root.a);
  float size=tip.a*2.;
  if(keep<.02||size<.06){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec4 clump=textureLod(uClump,p*.071,0.);
  float ht=size*(.62+.5*h.x)*(.78+.44*clump.z)*mix(.16,1.,keep);
  // Neighbours share a lean. That is what makes a field read as tufts.
  float turn=mix(h.y,clump.w,.55)*6.2832+(h.x-.5)*1.7;
  vec2 face=vec2(cos(turn),sin(turn));
  // The field remembers: blades overshoot as a gust lets go, and stiff ones follow less far.
  vec4 sway=textureLod(uSway,p/uSwayBox.w,0.);
  float blown=length(sway.xy);
  vec2 wind=vec2(blown,smoothstep(.3,1.25,blown)*1.1+.05*length(sway.zw));
  float quiver=sin(uTime*(7.+h.z*5.)+h.y*40.)*(.012+.03*blown*blown);
  vec2 lean=face*(.13+.3*h.y)+sway.xy*(.5+.2*h.x)+face.yx*vec2(-1.,1.)*quiver;
  vec3 touch=parted(p);
  lean+=touch.xy*1.5;
  lean*=inversesqrt(1.+dot(lean,lean)*1.08);
  float rise=sqrt(1.-dot(lean,lean));
  ht*=1.-.35*touch.z;
  vec3 top=vec3(lean.x,rise,lean.y)*ht;
  vec3 mid=vec3(lean.x*.26,.62+.12*rise,lean.y*.26)*ht;
  float t=position.y;
  vec3 local=2.*(1.-t)*t*mid+t*t*top;
  vec3 along=normalize(2.*(1.-t)*mid+2.*t*(top-mid)+vec3(0.,1e-4,0.));
  vec3 eye=normalize(cameraPosition-origin-local*.5);
  vec3 flatSide=vec3(-face.y,0.,face.x);
  vec3 facing=ribbonSide(along,eye);
  // Never let a blade turn fully edge-on, and widen it as neighbours drop out.
  vec3 across=normalize(mix(flatSide*dot(flatSide,facing),facing,mix(.42,.9,smoothstep(3.,26.,dist))));
  float width=uWiden*(.0095+.0085*h.z)*(1.+dist*.062)*sqrt(keep)*(.7+.3*size);
  local+=across*position.x*width;
  vec3 world=origin+local;
  vec3 n=normalize(cross(across,along));
  n=normalize(n+across*position.x*.55);
  n=normalize(mix(n,land.yzw,mix(.32,.72,smoothstep(4.,40.,dist))));
  float shade=shadowVertex(origin+vec3(0.,ht*.55,0.));
  vec3 base=root.rgb*root.rgb,end=tip.rgb*tip.rgb;
  float tone=.8+.24*clump.z+.22*h.y;
  end*=tone;
  end=mix(end,end*vec3(1.16,1.02,.72),sq(h.z)*.5);
  float climb=pow(t,1.35);
  vec3 tint=mix(base*.8,end,climb)*(1.+.42*wind.y*t);
  float ao=mix(.13,1.,pow(t,.85))*mix(1.,.72,smoothstep(.5,1.6,size)*(1.-t));
  vec3 to=normalize(cameraPosition-world);
  float d=sat(dot(n,uSunDir)*.68+.32);
  // Low sun shines through the blade, strongest when you look towards it.
  float through=pow(sat(dot(-to,uSunDir)*.5+.5),5.)*(.35+.65*t);
  float gloss=pow(sat(dot(n,normalize(uSunDir+to))),26.)*t*.34;
  vec3 direct=uSunColor*shade*(d*mix(.3,.8,t)+through*.95);
  vec3 amb=mix(uGroundAmb,uSkyAmb,.42+.5*t);
  vec3 c=tint*(direct*mix(ao,1.,.25)+amb*ao+lampLight(world,n)*mix(.3,1.,t));
  c+=uSunColor*gloss*shade*(.12+tint);
  vLit=mix(c,airTint(-to),airDepth(world));
  gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
}`;

const bladeFragment = "varying vec3 vLit;void main(){gl_FragColor=vec4(vLit,1.);}";

/** Feathery heads, lilies, irises: one bent ribbon per stem, drawn from an atlas. */
const stemVertex = /* glsl */`
${common}${shadowedVertex}${lamps}${place}${push}
uniform sampler2D uTip,uSoil,uKind;
varying vec2 vUvA;
varying vec3 vLight,vHaze;
varying vec4 vMisc; // haze amount, distance, layer, coverage
void main(){
  vec3 h;
  float level;
  vec2 p=plant(h,level);
  vec2 uv=landUv(p);
  vec4 soil=textureLod(uSoil,uv,0.),kind=texelFetch(uKind,ivec2(uv*vec2(textureSize(uKind,0))),0);
  vec4 land=landAt(p);
  // Blades beside or behind the frame stop here.
  vec4 seen=projectionMatrix*viewMatrix*vec4(p.x,land.x+.6,p.y,1.);
  if(seen.w<-1.5||abs(seen.x)>seen.w*1.06+1.6){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec3 origin=vec3(p.x,land.x-.03,p.y);
  float dist=distance(origin,cameraPosition);
  float size=kind.g*3.;
  float row=floor(kind.r*255.+.5);
  // Scatter lilies among the plumes at the boundary, with a stable choice per root.
  if(row<1.5)row=step(h.y,kind.b/max(.001,kind.b+kind.a));
  float flower=step(.5,row);
  float keep=step(h.z,soil.a*.62)*(1.-smoothstep(uFar*.6,uFar,dist+h.y*8.));
  keep*=smoothstep(.72,max(1.85,3.*size*flower),dist);
  if(keep<.02||size<.05){gl_Position=vec4(2.,2.,2.,1.);return;}
  float ht=size*(.76+.42*h.x)*mix(.62,1.,keep);
  // A flower head trails a passing blade, bending less than a feathery plume.
  // A heavy head swings slower than the grass under it, so mix in the slower spring.
  vec4 sway=mix(textureLod(uSway,p/uSwayBox.w,0.),textureLod(uSwayHeavy,p/uSwayBox.w,0.),.3+.5*h.z);
  float blown=length(sway.xy);
  vec2 wind=vec2(blown,smoothstep(.3,1.25,blown));
  float turn=h.y*6.2832,nod=sin(uTime*(2.6+1.7*h.z)+h.x*30.)*(.012+.03*blown);
  vec2 lean=vec2(cos(turn),sin(turn))*.13+sway.xy*mix(.68,.47,flower)+vec2(-sway.y,sway.x)*nod;
  vec3 touch=parted(p);
  lean+=touch.xy*1.35;
  lean*=inversesqrt(1.+dot(lean,lean)*1.18);
  float rise=sqrt(1.-dot(lean,lean));
  ht*=1.-.42*touch.z;
  vec3 top=vec3(lean.x,rise,lean.y)*ht,mid=vec3(lean.x*.23,.49+.135*rise,lean.y*.23)*ht;
  float t=position.y;
  vec3 local=2.*(1.-t)*t*mid+t*t*top;
  vec3 along=normalize(2.*(1.-t)*mid+2.*t*(top-mid)+vec3(0.,1e-4,0.));
  vec3 eye=normalize(cameraPosition-origin-local);
  vec3 across=ribbonSide(along,eye);
  across.y*=smoothstep(0.,.28,t);
  float flip=h.x>.5?1.:-1.;
  float wide=ht*.25*(1.+dist*.007);
  local+=across*position.x*wide*flip;
  vec3 world=origin+local;
  float variant=floor(h.x*3.999);
  vUvA=vec2((position.x*.5+.5+variant)*.25,t);
  float shade=shadowVertex(origin+vec3(0.,ht*.7,0.));
  vec3 to=normalize(cameraPosition-world);
  float back=pow(sat(dot(-to,uSunDir)*.5+.5),6.),ao=mix(.2,1.,smoothstep(.1,.75,t));
  vLight=uSunColor*shade*(.2+1.15*back*smoothstep(.45,.7,t))*mix(.4,1.,t)+mix(uGroundAmb,uSkyAmb,.3+.45*t)*ao*vec3(.84,.8,.73)+lampLight(world,vec3(0.,1.,0.));
  vLight*=(.82+.36*h.y)*(1.+.25*wind.y*t)*(row>.5&&row<1.5?.62:.92);
  vHaze=airTint(-to);
  vMisc=vec4(airDepth(world),dist,row,keep);
  gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
}`;

const stemFragment = /* glsl */`
uniform sampler2DArray uStems;
varying vec2 vUvA;
varying vec3 vLight,vHaze;
varying vec4 vMisc;
void main(){
  // A sharper mip than the default keeps the strands, and soft coverage keeps them feathery.
  float far=smoothstep(5.,24.,vMisc.y);
  vec4 t=texture(uStems,vec3(vUvA.x,clamp(vUvA.y,.002,.998),floor(vMisc.z+.5)),mix(-.55,-.15,far));
  float a=t.a*(1.+.012*vMisc.y)*vMisc.w;
  if(a<mix(.24,.09,far))discard;
  vec3 tint=t.rgb/t.a;
  gl_FragColor=vec4(mix(tint*tint*vLight,vHaze,vMisc.x),smoothstep(mix(.24,.09,far),mix(.65,.78,far),a));
}`;

function strip(rows: number) {
  const position: number[] = [], index: number[] = [];
  for (let i = 0; i < rows; i++) {
    const t = i / rows, w = 1 - t ** 1.7;
    position.push(-w, t, 0, w, t, 0);
    if (i) index.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i - 1, 2 * i + 1, 2 * i);
  }
  position.push(0, 1, 0);
  index.push(2 * rows - 2, 2 * rows - 1, 2 * rows);
  return { position, index };
}

function ribbon(rows: number) {
  const position: number[] = [], index: number[] = [];
  for (let i = 0; i <= rows; i++) {
    position.push(-1, i / rows, 0, 1, i / rows, 0);
    if (i) index.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i - 1, 2 * i + 1, 2 * i);
  }
  return { position, index };
}

function sown({ position, index }: ReturnType<typeof strip>, n: number) {
  const g = new T.InstancedBufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(position, 3));
  g.setIndex(index);
  const seats = new Float32Array(n * n * 2);
  for (let i = 0; i < n * n; i++) seats.set([i % n, Math.floor(i / n)], i * 2);
  g.setAttribute("seat", new T.InstancedBufferAttribute(seats, 2));
  g.instanceCount = n * n;
  g.boundingSphere = new T.Sphere(new T.Vector3(), Infinity);
  return g;
}

export type Meadow = ReturnType<typeof meadow>;

export function meadow(land: Land, stems: T.Texture) {
  const group = new T.Group();
  const band = new T.Vector2(15, 46), far = shared.uFieldReach, widen = { value: 1 };
  const levels = [7, 3, 2].map((rows, level) => ({
    geometry: sown(strip(rows), side),
    material: new T.ShaderMaterial({
      uniforms: { ...shared, uStride: { value: 2 ** level }, uFar: far, uBand: { value: band }, uWiden: widen },
      vertexShader: bladeVertex, fragmentShader: bladeFragment, side: T.DoubleSide,
    }),
    size: 6 * 2 ** level, pool: [] as T.Mesh[], used: 0,
  }));
  const stemFar = shared.uStemReach;
  const flora = {
    geometry: sown(ribbon(7), 14),
    material: new T.ShaderMaterial({
      uniforms: { ...shared, uStride: { value: 4 }, uFar: stemFar, uStems: { value: stems } },
      vertexShader: stemVertex, fragmentShader: stemFragment, side: T.DoubleSide, alphaToCoverage: true,
    }),
    size: 6, pool: [] as T.Mesh[], used: 0,
  };
  const box = new T.Box3(), eye = new T.Vector3();

  function tile(layer: { geometry: T.BufferGeometry; material: T.Material; pool: T.Mesh[]; used: number }, x: number, z: number, order: number) {
    let mesh = layer.pool[layer.used];
    if (!mesh) {
      mesh = new T.Mesh(layer.geometry, layer.material);
      mesh.frustumCulled = false;
      mesh.matrixAutoUpdate = false;
      layer.pool.push(mesh);
      group.add(mesh);
    }
    layer.used++;
    mesh.visible = true;
    mesh.renderOrder = order;
    mesh.matrix.setPosition(x, 0, z);
    mesh.matrixWorldNeedsUpdate = true;
  }

  function visit(x: number, z: number, level: number, frustum: T.Frustum) {
    const { size } = levels[level];
    const y = land.at(x + size / 2, z + size / 2);
    if (y < -1 && land.at(x, z) < -1 && land.at(x + size, z + size) < -1 && land.at(x + size, z) < -1 && land.at(x, z + size) < -1) return;
    const slack = size * .7;
    box.min.set(x - 1, y - slack, z - 1);
    box.max.set(x + size + 1, y + slack + 2.4, z + size + 1);
    if (!frustum.intersectsBox(box)) return;
    const dx = Math.max(x - eye.x, 0, eye.x - x - size), dz = Math.max(z - eye.z, 0, eye.z - z - size);
    const near = Math.hypot(dx, dz, Math.max(0, eye.y - y - slack));
    if (near > far.value) return;
    if (level && near < (level === 2 ? band.y : band.x)) {
      const half = size / 2;
      for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) visit(x + i * half, z + j * half, level - 1, frustum);
      return;
    }
    tile(levels[level], x, z, near / far.value);
  }

  return {
    group,
    /** Density follows the quality tier; the shape of the field does not. */
    setQuality(q: number) {
      // The lowest tier leaves out every other blade near the camera and broadens the rest.
      band.set(q < .3 ? 0 : 6 + 9 * q, q < .3 ? 17 : 22 + 24 * q);
      widen.value = q < .3 ? 1.45 : 1;
      far.value = 74 + 58 * q;
      stemFar.value = 48 + 47 * q;
    },
    update(camera: T.PerspectiveCamera, frustum: T.Frustum) {
      eye.setFromMatrixPosition(camera.matrixWorld);
      for (const layer of [...levels, flora]) layer.used = 0;
      const size = levels[2].size, n = Math.ceil(far.value / size);
      const cx = Math.floor(eye.x / size), cz = Math.floor(eye.z / size);
      for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) visit((cx + i) * size, (cz + j) * size, 2, frustum);
      const s = flora.size, m = Math.ceil(stemFar.value / s), fx = Math.floor(eye.x / s), fz = Math.floor(eye.z / s);
      for (let j = -m; j <= m; j++) for (let i = -m; i <= m; i++) {
        const x = (fx + i) * s, z = (fz + j) * s, y = land.at(x + s / 2, z + s / 2);
        const near = Math.hypot(Math.max(x - eye.x, 0, eye.x - x - s), Math.max(z - eye.z, 0, eye.z - z - s));
        if (near > stemFar.value || y < .3) continue;
        box.min.set(x - 1, y - 4, z - 1);
        box.max.set(x + s + 1, y + 6, z + s + 1);
        if (frustum.intersectsBox(box)) tile(flora, x, z, near / far.value + .002);
      }
      for (const layer of [...levels, flora]) for (let i = layer.used; i < layer.pool.length; i++) layer.pool[i].visible = false;
      return levels.map(l => l.used).concat(flora.used);
    },
  };
}

import * as T from "three";
import { lakeLevel, stride } from "./camera";
import { closePainting, readPainting, type Painting } from "./paint";
import { atmosphere, type Air } from "./shared";
import { shores } from "./voyage";

const vertex = `
  varying vec2 tex;
  void main(){
    tex = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
  }
`;

const fragment = atmosphere + `
  uniform sampler2D pigment;
  uniform vec3 hands;
  uniform float kind, density, crop;
  varying vec2 tex;
  float hand(vec2 p, float angle, float len, float width){
    vec2 end=vec2(sin(angle),cos(angle))*len;
    float t=clamp(dot(p,end)/dot(end,end),-.12,1.);
    return 1.-smoothstep(width,width+.0017,length(p-end*t));
  }
  void main(){
    vec2 p=tex;
    // The lower third of a print is used only in the static edition. The
    // live lake reflects the actual view, including the dynamic details.
    if(kind!=4. && p.y<.351) discard;
    if(kind==4.) p.x+=.004*sin(uTime*1.35+p.y*4.)*p.y;
    if(kind==3. && p.y>.66) {
      float smoke=bell((p-vec2(.39,.82))*vec2(8.,6.));
      p.x+=.016*smoke*sin(uTime*1.1-p.y*21.);
    }
    vec4 ink=texture2D(pigment,vec2(p.x,1.-(1.-p.y)*crop));
    if(ink.a<.007)discard;
    if(kind==1.) {
      float fall=smoothstep(.55,.85,ink.r)*smoothstep(.36,.41,p.y)*(1.-smoothstep(.68,.79,p.y));
      ink.rgb+=fall*(.084*sin(p.y*211.+uTime*11.+p.x*39.)+.065*sin(p.y*92.+uTime*8.));
    } else if(kind==2.) {
      vec2 q=p-vec2(.55,.65);
      float clock=max(hand(q,hands.x,.029,.0027),hand(q,hands.y,.044,.00165));
      ink.rgb=mix(ink.rgb,vec3(.067,.078,.075),clock);
      float pin=1.-smoothstep(.004,.006,length(q));
      ink.rgb=mix(ink.rgb,vec3(.69,.09,.04),max(pin,hand(q,hands.z,.046,.00056)));
    }
    vec2 wind=vec2(.48*p.x+uTime*.011,p.y*4.+.11*uPath);
    float lowMist=texture2D(uPaper,wind).r*exp(-sq((p.y-.388)*14.));
    ink.rgb=mix(ink.rgb,vec3(.957,.953,.909),.36*lowMist);
    ink.rgb*=mix(vec3(1.),vec3(1.,.895,.816),uDusk);
    float distanceMist=smoothstep(59.,99.,1./gl_FragCoord.w);
    ink.rgb=mix(ink.rgb,vec3(.921,.925,.901),.77*distanceMist);
    gl_FragColor=vec4(ink.rgb*ink.rgb, ink.a*density*(1.-.8*distanceMist));
  }
`;

const kinds: Record<string, number> = { gorge:1, clocktower:2, beacons:3, bamboo:4, pine:4, reeds:4 };
const london = new Intl.DateTimeFormat("en-GB", {
  timeZone:"Europe/London",hour:"2-digit",minute:"2-digit",second:"2-digit",
});

// The square master is also the fallback for any newly painted shore.
const prints = import.meta.glob<string>("./prints/*.webp", { eager:true, import:"default" });

export function inkLoader(compact: boolean, request: () => void) {
  return (name: string, texture: T.Texture<Painting | null>, signal: AbortSignal) => {
    const small = compact && prints[`./prints/${name}.webp`];
    readPainting(small || `/ink/${name}.webp`, signal).then(image => {
      if (signal.aborted) return closePainting(image);
      texture.image = image;
      texture.needsUpdate = true;
      request();
    }).catch(error => {
      if (!signal.aborted) console.warn(`Missing painting: ${name}`, error);
    });
  };
}

export function shoreline(air: Air, load: ReturnType<typeof inkLoader>) {
  const group = new T.Group();
  const mesh = new T.PlaneGeometry(1,1);
  const hands = new T.Vector3();
  let second = -1;
  type Print = { texture: T.Texture<Painting | null>; abort: AbortController };
  const cache = new Map<string,Print>();
  function get(name: string) {
    const cached=cache.get(name);
    if (cached) return cached.texture;
    const texture=new T.Texture<Painting | null>();
    const abort=new AbortController();
    cache.set(name,{texture,abort});
    load(name,texture,abort.signal);
    return texture;
  }

  function release({texture,abort}: Print, name: string) {
    cache.delete(name);
    abort.abort();
    texture.dispose();
    closePainting(texture.image);
  }

  function layer(){
    const plate = new T.Mesh(mesh,new T.ShaderMaterial({
      uniforms:{...air,pigment:{value:null},kind:{value:0},density:{value:1},crop:{value:1},hands:{value:hands}},
      vertexShader:vertex,fragmentShader:fragment,transparent:true,depthWrite:false,side:T.DoubleSide,
    }));
    plate.material.forceSinglePass=true;
    group.add(plate);
    return plate;
  }

  const banks=[layer(),layer(),layer()];
  const framing = layer();
  framing.renderOrder=3;
  let centre=-1;
  function prepare(index: number) {
    if(shores[index])get(shores[index]);
  }
  function place(s: number, arrival: number, clarity: number) {
    // The foreground passes the camera faster than the shore. Both are at
    // fixed positions in world space, never translated as screen sprites.
    const index=Math.round(s);
    if(centre!==index){
      centre=index;
      const near=shores.slice(Math.max(0,index-1),index+2);
      for(const [name,texture] of cache){
        if(near.includes(name) || kinds[name]===4)continue;
        release(texture,name);
      }
    }
    // A shortcut should fetch the chosen painting before its neighbours.
    const adjacent=clarity===1 && !!get(shores[index]).image;
    for(let j=0;j<3;j++){
      const i=index+j-1;
      const plate=banks[j], name=shores[i];
      const offset=Math.abs(i-s-arrival*1.09);
      plate.visible=!!name && offset<1.18 && (i===index || adjacent);
      if(!plate.visible)continue;
      const pigment=get(name);
      if(!pigment.image){plate.visible=false;continue;}
      const uniforms=plate.material.uniforms;
      uniforms.pigment.value=pigment;
      uniforms.crop.value=pigment.image.width/pigment.image.height;
      uniforms.kind.value=kinds[name]??0;
      const depth=3*Math.sin(i*1.56);
      const size=48+depth;
      uniforms.density.value=clarity*(1-T.MathUtils.smoothstep(offset,.61,1.18));
      plate.scale.set(size,size,1);
      plate.position.set(i*stride+15,lakeLevel+.146*size,-70-depth);
      if(name==="clocktower"){
        const now=Date.now(), tick=Math.floor(now/1000);
        if(second!==tick){
          second=tick;
          const [h,m,t]=london.format(now).split(":").map(Number);
          hands.set((h+m/60)/12,(m+t/60)/60,t/60).multiplyScalar(Math.PI*2);
        }
      }
    }
    // Change the nearest foreground bank only when both are out of view.
    const bend=2*Math.round((s+.55)/2)-1;
    if(bend<0 || bend>=shores.length-1){framing.visible=false;return;}
    const plant=bend%4===1?"bamboo":"reeds";
    const frond=get(plant);
    framing.visible=!!frond.image;
    if(framing.visible){
      const height=plant==="bamboo"?.86:4.84;
      framing.position.set((bend+.45)*stride,lakeLevel+height,-23);
      framing.scale.set(10,10,1);
      framing.material.uniforms.pigment.value=frond;
      framing.material.uniforms.kind.value=4;
    }
  }
  return {group,prepare,place,dispose(){ cache.forEach(release); }};
}

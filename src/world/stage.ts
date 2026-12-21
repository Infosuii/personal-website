import * as T from "three";
import { last } from "../route";
import { junk } from "./boat";
import { cinematography, island, lakeLevel } from "./camera";
import { harbour } from "./harbour";
import { inkLoader, shoreline } from "./ink";
import { meadow } from "./meadow";
import { closePainting, type Painting } from "./paint";
import { smooth, uniforms } from "./shared";
import { airborne, scenery } from "./sky";
import { lake, tide, type Splash, type Tip } from "./tide";
import { maple } from "./tree";

export type Frame = {
  page:number;
  time:number;
  x:number;
  y:number;
  hover:number;
  breeze:number;
  velocity:number;
  lastGust:number;
  gustX:number;
  gustY:number;
  paper:number;
  pointer?:Tip;
  splash?:Splash;
};

export function createStage(context:WebGL2RenderingContext, field:Painting[], request:()=>void, initial:number) {
  const renderer=new T.WebGLRenderer({canvas:context.canvas,context,alpha:false,antialias:false});
  const canvas=renderer.domElement;
  const abort=new AbortController();
  renderer.setClearColor(new T.Color(.967,.95,.899));
  const ext=context.getExtension("WEBGL_debug_renderer_info");
  const cpu=!!ext && /swiftshader|llvmpipe|software rasterizer/i.test(context.getParameter(ext.UNMASKED_RENDERER_WEBGL));
  const frame=new T.WebGLRenderTarget(1,1,{samples:cpu?0:4,depthTexture:new T.DepthTexture(1,1)});
  const reflection=new T.WebGLRenderTarget(1,1);
  reflection.scissorTest=true;
  const textures=field.map(image=>{
    const map=new T.Texture<Painting | null>(image);
    map.needsUpdate=true;
    return map;
  });
  const [valley,paper,sprig,tuft,leaf]=textures;
  const compact=cpu || window.innerWidth<=window.innerHeight || window.innerHeight*window.devicePixelRatio<=1000;
  const loadInk=inkLoader(compact,request);
  const lakeMaps=["hills","washi","sun"];
  const backdrops=lakeMaps.map(()=>new T.Texture<Painting | null>());
  textures.push(...backdrops);
  const [hills,washi,sun]=backdrops;
  paper.wrapS=paper.wrapT=T.RepeatWrapping;
  const air=uniforms();
  air.uPaper.value=paper;
  air.uValley.value=valley;

  const world=new T.Scene();
  const camera=new T.PerspectiveCamera(37.25,1,.08,175);
  const move=cinematography(camera);
  // Reflect the view, not every mesh. Flipping the world reverses face
  // culling even for the sky and leaves whose quads stay camera-facing.
  const mirror=new T.Matrix4().makeScale(1,-1,1).setPosition(0,2*lakeLevel,0);
  const reflected=new T.PerspectiveCamera();
  reflected.matrixWorldAutoUpdate=false;
  const {sky,final}=scenery(air,frame,hills,washi,sun);
  const {bank,island:islet}=meadow(air,tuft,cpu);
  const tree=maple(air,sprig,cpu);
  const headland=new T.Group(), landing=new T.Group();
  headland.add(bank,tree);
  landing.add(islet,tree.clone());
  landing.position.set(island,lakeLevel+1.19,-57);
  landing.rotation.y=-.45;
  landing.scale.setScalar(1.31);
  const boat=junk(air);
  const pier=harbour(air);
  const shore=shoreline(air,loadInk);
  const waves=tide(renderer,air);
  const water=lake(air,waves,reflection.texture,boat.keel);
  const {leaves,pollen,gust}=airborne(air,leaf);
  const overlay=new T.Scene();
  world.add(sky,headland,landing,shore.group,pier,boat.hull,water.surface);
  overlay.add(final,leaves,pollen);

  // A visitor who stays in the field needs none of the lake paintings.
  // Start them on departure, including the lead-in to a wind shortcut.
  let launched=false;
  function prepare(page:number) {
    if(page<=0)return;
    if(!launched){
      launched=true;
      lakeMaps.forEach((name,i)=>loadInk(name,backdrops[i],abort.signal));
    }
    if(page<=last)shore.prepare(Math.max(0,Math.round(page)-1));
  }
  prepare(initial);

  let quality=cpu?.72:1;
  let width=0,height=0;
  function resize(w:number,h:number){
    width=w;
    height=h;
    const dpr=Math.max(Math.min(1,Math.sqrt(450000/(width*height))),
      quality*Math.min(window.devicePixelRatio,Math.sqrt(2220000/(width*height)),1.8));
    renderer.setSize(Math.round(width*dpr),Math.round(height*dpr),false);
    frame.setSize(canvas.width,canvas.height);
    // Stay just inside the opaque part of .margin-wash, leaving a border
    // for the blur samples. WebGL measures y from the bottom of the page.
    const left=width>height?Math.floor(canvas.width*.12):0;
    const bottom=width<=height?Math.floor(canvas.height*.52):0;
    frame.scissor.set(left,bottom,canvas.width-left,canvas.height-bottom);
    reflection.setSize(Math.ceil(canvas.width*.55),Math.ceil(canvas.height*.55));
    water.resolution.set(canvas.width,canvas.height);
    camera.aspect=air.uAspect.value=width/height;
  }
  const contact=new T.Vector3();
  const frustum=new T.Frustum(), viewProjection=new T.Matrix4();
  const farTree=new T.Sphere(new T.Vector3(island,lakeLevel+5,-57),18);
  const anchors=[[-4.21,5.99,1.46],[-2.34,7.22,2.3],[-.87,5.86,2.07],
    [1.72,6.19,1.49],[3.9,5.32,1.32],[2.94,7.02,1.73],[-1,8.3,1.26],[-5.6,4.1,1.1]];
  const tracking=anchors.map(()=>new T.Vector3());
  let frames=0,samples=0,previous=0;

  function render(f:Frame,w:number,h:number){
    if(w!==width || h!==height)resize(w,h);
    const {page,time,x,y,breeze,hover}=f;
    const elapsed=time-previous;
    const {s,land,scale,yaw,horizon,shore:waterline}=move(f);
    air.uPath.value=.13*smooth(0,1,page)+.79*(last>1?s/(last-1):land)+.08*land;
    air.uTime.value=time;
    air.uMouse.value.set(x,1-y);
    air.uTouch.value=hover;
    air.uBreeze.value=breeze;
    air.uRush.value=Math.abs(f.velocity)*(1-.68*smooth(.55,.96,page));
    air.uDusk.value=land;
    air.uLake.value=1-smooth(-8,11,camera.position.z);
    air.uHorizon.value=horizon;
    air.uSkyPan.value=yaw*2.7+s*.316+land*.53;
    air.uScale.value=1+(scale-1)*smooth(.41,.9,page);
    gust.uAge.value=time-f.lastGust;
    gust.uStart.value.set(f.gustX,1-f.gustY);

    frustum.setFromProjectionMatrix(viewProjection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
    landing.visible=frustum.intersectsSphere(farTree);
    if(!launched && page>.005)prepare(page);
    const clarity=smooth(.075,.42,page);
    shore.group.visible=clarity>0 && land<1;
    if(shore.group.visible)shore.place(s,land,clarity);

    // Stagger the first draws behind the ridge. Starting the hull, water,
    // reflections and ripple buffers on the same frame stalls the crossing.
    const harbourInRange=page>.21;
    const afloat=air.uLake.value>0;
    pier.visible=boat.hull.visible=harbourInRange;
    water.surface.visible=false;
    if(harbourInRange){
      if(!afloat)renderer.initRenderTarget(reflection);
      boat.place(f,elapsed);
      water.surface.position.x=camera.position.x;
      water.bank.value=waterline-.025*scale;
      contact.copy(boat.hull.position).project(camera);
      contact.set(.5+.5*contact.x,.5-.5*contact.y,0);
    }
    waves.advance(page>.26,water.bank.value,f.pointer,f.splash,contact);
    if(afloat){
      headland.visible=false;
      air.uMirror.value=1;
      reflected.projectionMatrix.copy(camera.projectionMatrix);
      reflected.matrixWorld.multiplyMatrices(mirror,camera.matrixWorld);
      reflected.matrixWorldInverse.multiplyMatrices(camera.matrixWorldInverse,mirror);
      // Only the band below the far shore can be sampled, plus room for ripples.
      reflection.scissor.w=Math.ceil(reflection.height*Math.min(1,1.15-waterline));
      renderer.setRenderTarget(reflection);
      renderer.render(world,reflected);
      air.uMirror.value=0;
    }
    water.surface.visible=page>.345;
    headland.visible=camera.position.z>-4.45;
    frame.scissorTest=f.paper===1;
    renderer.setRenderTarget(frame);
    renderer.render(world,camera);
    renderer.setRenderTarget(null);
    renderer.render(overlay,camera);

    if(elapsed>0 && elapsed<.12 && quality>.64 && frames++>12){
      samples+=elapsed;
      if(frames>=60){
        if(samples/47>.026){
          quality=Math.max(.64,quality*.82);
          width=0;
        }
        frames=0;
        samples=0;
      }
    }
    previous=time;
    if(page<.32 && hover>.01){
      anchors.forEach(([x,y,z],i)=>tracking[i].set(x,y,z).project(camera));
      return tracking;
    }
  }
  return {
    prepare,render,
    dispose(){
      abort.abort();
      const materials=new Set<T.Material>();
      const geometries=new Set<T.BufferGeometry>();
      for(const scene of [world,overlay])scene.traverse(node=>{
        if(node instanceof T.Mesh || node instanceof T.Points){
          geometries.add(node.geometry);
          if(node instanceof T.InstancedMesh)node.dispose();
          materials.add(node.material);
        }
      });
      for(const mat of materials)mat.dispose();
      for(const geometry of geometries)geometry.dispose();
      for(const map of textures){
        map.dispose();
        closePainting(map.image);
      }
      shore.dispose();
      waves.dispose();
      reflection.dispose();
      frame.dispose();
      renderer.dispose();
    },
  };
}

import * as T from "three";
import { last } from "../route";
import { junk } from "./boat";
import { cinematography, island, lakeLevel } from "./camera";
import { harbour } from "./harbour";
import { shoreline } from "./ink";
import { meadow } from "./meadow";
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
  pointer?:Tip;
  splash?:Splash;
};

export async function createStage(canvas:HTMLCanvasElement, signal:AbortSignal, progress:(n:number)=>void,
  request:()=>void, initial:number) {
  const context=canvas.getContext("webgl2",{alpha:false,antialias:false,powerPreference:"high-performance"});
  if(!context)throw new Error("WebGL 2 unavailable");
  const loader=new T.TextureLoader();
  const images=["scene/valley","world/fibers","world/momiji","world/susuki","world/leaf"];
  let loaded=0;
  const textures=await Promise.all(images.map(async name=>{
    const map=await loader.loadAsync(`/${name}.webp`);
    progress(++loaded/(images.length+1));
    return map;
  }));
  signal.throwIfAborted();
  const renderer=new T.WebGLRenderer({canvas,context,alpha:false,antialias:false});
  renderer.setClearColor(new T.Color(.967,.95,.899));
  const ext=context.getExtension("WEBGL_debug_renderer_info");
  const cpu=!!ext && /swiftshader|llvmpipe|software rasterizer/i.test(context.getParameter(ext.UNMASKED_RENDERER_WEBGL));
  const frame=new T.WebGLRenderTarget(1,1,{samples:cpu?0:4});
  const reflection=new T.WebGLRenderTarget(1,1);
  const [valley,paper,sprig,tuft,leaf]=textures;
  const [hills,washi,sun]=["hills","washi","sun"].map(name=>loader.load(`/ink/${name}.webp`,request));
  textures.push(hills,washi,sun);
  paper.wrapS=paper.wrapT=T.RepeatWrapping;
  const air=uniforms();
  air.uPaper.value=paper;
  air.uValley.value=valley;

  const world=new T.Scene();
  const camera=new T.PerspectiveCamera(37.25,1,.08,175);
  const move=cinematography(camera);
  const {sky,final}=scenery(air,frame.texture,hills,washi,sun);
  const {bank,grass}=meadow(air,tuft,cpu);
  const tree=maple(air,sprig,cpu);
  const boat=junk(air);
  const pier=harbour(air);
  const shore=shoreline(air,request);
  const waves=tide(renderer,air);
  const water=lake(air,waves,reflection.texture,boat.keel);
  const {leaves,pollen,gust}=airborne(air,leaf);
  const overlay=new T.Scene();
  world.add(sky,bank,tree,shore.group,pier,boat.hull,water.surface);
  overlay.add(final,leaves,pollen);
  shore.place(Math.max(0,Math.min(last-1,initial-1)),0);

  let quality=cpu?.72:1;
  let width=0,height=0;
  function resize(){
    width=Math.max(1,canvas.clientWidth);
    height=Math.max(1,canvas.clientHeight);
    const dpr=Math.max(Math.min(1,Math.sqrt(450000/(width*height))),
      quality*Math.min(window.devicePixelRatio,Math.sqrt(2220000/(width*height)),1.8));
    renderer.setSize(Math.round(width*dpr),Math.round(height*dpr),false);
    frame.setSize(canvas.width,canvas.height);
    reflection.setSize(Math.ceil(canvas.width*.55),Math.ceil(canvas.height*.55));
    water.resolution.set(canvas.width,canvas.height);
    camera.aspect=air.uAspect.value=width/height;
  }
  const contact=new T.Vector3();
  const anchors=[[-4.21,5.99,1.46],[-2.34,7.22,2.3],[-.87,5.86,2.07],
    [1.72,6.19,1.49],[3.9,5.32,1.32],[2.94,7.02,1.73],[-1,8.3,1.26],[-5.6,4.1,1.1]];
  const tracking=anchors.map(()=>new T.Vector3());
  let frames=0,samples=0,previous=0;

  function render(f:Frame){
    if(canvas.clientWidth!==width || canvas.clientHeight!==height)resize();
    const {page,time,x,y,breeze,hover}=f;
    const elapsed=time-previous;
    const {s,land,scale,yaw,horizon}=move(f);
    const homecoming=page>last;
    air.uPath.value=.13*smooth(0,1,page)+.79*s/Math.max(1,last-1)+.08*land;
    air.uTime.value=time;
    air.uMouse.value.set(x,1-y);
    air.uTouch.value=hover;
    air.uBreeze.value=breeze;
    air.uRush.value=Math.abs(f.velocity)*(page<1?1.02:.32);
    air.uDusk.value=land;
    air.uLake.value=smooth(.161,.725,page);
    const onLake=air.uLake.value>0;
    air.uHorizon.value=horizon;
    air.uSkyPan.value=yaw*2.7+s*.316+land*.53;
    air.uScale.value=1+(scale-1)*smooth(.76,1,page);
    gust.uAge.value=time-f.lastGust;
    gust.uStart.value.set(f.gustX,1-f.gustY);

    // Once the camera passes the trunk it is behind the lens. Reuse the same
    // tree on the island, well beyond the far end of the shipping channel.
    grass.visible=!homecoming;
    tree.visible=bank.visible=page<.75 || homecoming;
    tree.position.set(homecoming?island:0, homecoming?lakeLevel+1.19:0, homecoming?-57:0);
    tree.rotation.y=homecoming?-.51:0;
    tree.scale.setScalar(homecoming?1.31:1);
    bank.position.copy(tree.position);
    bank.scale.copy(tree.scale);
    if(homecoming)bank.scale.y=.79;
    pier.visible=onLake && page<2.25;
    boat.hull.visible=onLake;
    boat.place(f,elapsed);
    shore.place(s,land);
    water.surface.position.x=camera.position.x;
    water.surface.visible=false;
    if(onLake){
      water.bank.value=horizon+.035*scale;
      contact.copy(boat.hull.position).project(camera);
      contact.set(.5+.5*contact.x,.5-.5*contact.y,0);
      waves.advance(water.bank.value,f.pointer,f.splash,contact);

      // A real reflection pass, not a flipped background. Render everything
      // above the lake about its plane before shading the ripples and wake.
      const nearTree=tree.visible;
      tree.visible=bank.visible=homecoming;
      air.uMirror.value=1;
      world.scale.y=-1;
      world.position.y=2*lakeLevel;
      renderer.setRenderTarget(reflection);
      renderer.render(world,camera);
      world.scale.y=1;
      world.position.y=0;
      air.uMirror.value=0;
      tree.visible=bank.visible=nearTree;
      water.surface.visible=true;
    }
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
  progress(1);
  return {
    render,
    dispose(){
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
      for(const map of textures)map.dispose();
      shore.dispose();
      waves.dispose();
      reflection.dispose();
      frame.dispose();
      renderer.dispose();
    },
  };
}

import * as T from "three";
import { lakeLevel } from "./camera";
import { atmosphere, quad, type Air } from "./shared";

export type Tip = { x: number; y: number };
export type Splash = Tip & { at: number };

// RG are height and vertical velocity; BA are contact and shoreline pressure.
const integrate = `
  uniform sampler2D state, noiseMap;
  uniform vec4 stroke;
  uniform vec3 impact, displacement;
  uniform float dt, seconds;
  uniform vec2 size;
  float head(ivec2 cell) {
    vec4 s=texelFetch(state,cell,0);
    return s.x+s.z+s.w;
  }

  float pressure(vec2 p) {
    vec2 a=stroke.xy, b=stroke.zw;
    if(max(a.y,b.y)<9.)return 0.;
    a.y*=3.4;
    b.y*=3.4;
    vec2 path=b-a;
    float k=clamp(dot(p-a,path)/max(dot(path,path),.001),0.,1.);
    vec2 nearTip=a+k*path;
    float speed=smoothstep(0.,28.,length(path)/max(dt,.001));
    vec2 tip=(p-b)/17.;
    vec2 swept=(p-nearTip)/(15.+3.*speed);
    return smoothstep(9.,22.,nearTip.y/3.4)*
      (1.48*exp(-dot(tip,tip))+1.5*speed*exp(-dot(swept,swept)));
  }

  void main() {
    vec2 p=gl_FragCoord.xy*4.;
    // The solver reads exact grid cells. Only the visible water needs filtering.
    ivec2 cell=ivec2(gl_FragCoord.xy);
    ivec2 lo=max(cell-1,ivec2(0)), hi=min(cell+1,textureSize(state,0)-1);
    vec4 s=texelFetch(state,cell,0);
    float axis=head(ivec2(lo.x,cell.y))+head(ivec2(hi.x,cell.y))+
               head(ivec2(cell.x,lo.y))+head(ivec2(cell.x,hi.y));
    float corners=head(lo)+head(hi)+head(ivec2(lo.x,hi.y))+head(ivec2(hi.x,lo.y));
    float lap=(4.*axis+corners-20.*(s.x+s.z+s.w))/6.;
    vec2 edge=min(p,size-p);
    float damping=.045+.48*(1.-smoothstep(0.,47.,min(edge.x,edge.y)));
    float speed=(s.y+dt*1.08*1.08*lap)*exp(-damping*dt);

    float bank=0.;
    if(p.y<152.) {
      vec2 grain=texture2D(noiseMap,vec2(p.x/405.-seconds*.067,p.y/274.+seconds*.012)).rg-.5;
      float distanceToBank=(p.y-68.-22.*grain.y)/28.;
      bank=.14*smoothstep(-.24,.35,grain.x)*exp(-distanceToBank*distanceToBank);
    }
    vec2 radius=(p-impact.xy)/21.;
    float weight=pressure(p)+impact.z*exp(-dot(radius,radius));
    vec2 keel=(p-displacement.xy)/vec2(42.,13.);
    weight+=displacement.z*exp(-dot(keel,keel));
    gl_FragColor=vec4(clamp(s.x+dt*speed,-4.,4.),speed,weight,bank);
  }
`;

export function tide(renderer: T.WebGLRenderer, air: Air) {
  const full = renderer.extensions.has("EXT_color_buffer_float");
  const supported = full || renderer.extensions.has("EXT_color_buffer_half_float");
  const type = full && renderer.extensions.has("OES_texture_float_linear") ? T.FloatType : T.HalfFloatType;
  let read = new T.WebGLRenderTarget(1, 1, {type, depthBuffer:false});
  let write = read.clone();
  const view = new T.Vector2();
  const size = new T.Vector2();
  const stroke = new T.Vector4();
  const impact = new T.Vector3();
  const displacement = new T.Vector3();
  const start = new T.Vector2();
  const end = new T.Vector2();
  const state = {value: null as T.Texture | null};
  const dt = {value:.5};
  const pass = quad({
    state, dt, noiseMap: air.uPaper, seconds: air.uTime,
    size:{value:size}, stroke:{value:stroke}, impact:{value:impact}, displacement:{value:displacement},
  }, integrate);
  const camera = new T.Camera();
  let last = -1;

  function advance(active: boolean, bank: number, pointer?: Tip, splash?: Splash, boat?: T.Vector3) {
    const aspect = air.uAspect.value, time = air.uTime.value;
    view.set(aspect,1).multiplyScalar(Math.min(900,1920/aspect));
    if (!supported || !active) {
      last = -1;
      state.value = null;
      return;
    }

    // One cell per four reference pixels. Extend beyond the visible reflection
    // to absorb outgoing waves rather than bouncing them off the screen.
    const w = Math.ceil(view.x / 4);
    const h = Math.ceil(view.y * 3.4 * (aspect <= 1 ? .21 : .44) / 4);
    if (w !== read.width || h !== read.height || last < 0) {
      size.set(w*4,h*4);
      read.setSize(w,h);
      write.setSize(w,h);
      renderer.setRenderTarget(read);
      const paper = renderer.getClearColor(new T.Color());
      renderer.setClearColor(0, 0);
      renderer.clear();
      renderer.setClearColor(paper, 1);
      start.set(0,-1000);
      state.value = read.texture;
      last = time;
    }
    if (time === last) return;
    const duration = Math.min(1.8,(time-last)*30);
    last = time;
    // Two half-steps at 30 Hz, or the equivalent smaller steps at higher rates.
    const steps = Math.ceil(duration/.59);
    dt.value = duration/steps;
    if (pointer) end.set(pointer.x*view.x,(pointer.y-bank)*view.y);
    else end.set(0,-1000);
    if (start.distanceTo(end)>215) start.copy(end);
    if (boat) {
      displacement.set(boat.x*view.x, (boat.y-bank)*view.y*3.4, .47+.16*Math.sin(time*3.1));
    } else displacement.z = 0;
    if (splash && time-splash.at < .22 && splash.y > bank) {
      impact.set(splash.x*view.x,(splash.y-bank)*view.y*3.4,3.2*Math.exp(-23*(time-splash.at)));
    } else impact.z = 0;
    const dx = (end.x-start.x)/steps, dy = (end.y-start.y)/steps;
    for (let i=0;i<steps;i++) {
      stroke.set(start.x+i*dx,start.y+i*dy,start.x+(i+1)*dx,start.y+(i+1)*dy);
      renderer.setRenderTarget(write);
      renderer.render(pass,camera);
      [read,write] = [write,read];
      state.value = read.texture;
    }
    start.copy(end);
  }

  return {
    uniforms: { uTide:state, uView:{value:view}, uGrid:{value:size} },
    advance,
    dispose() {
      read.dispose();
      write.dispose();
      pass.geometry.dispose();
      pass.material.dispose();
    },
  };
}

const water = atmosphere + `
  uniform sampler2D uTide;
  uniform sampler2D reflection;
  uniform vec2 uView, uGrid, resolution;
  uniform float uBank;
  uniform vec4 keel;
  varying vec2 world;
  vec3 wind(vec2 at) { return texture2D(uPaper,at).rgb-.5; }
  vec3 readFrame(vec2 p){return sqrt(max(vec3(0.),texture2D(reflection,clamp(p,.001,.999)).rgb));}

  void main() {
    vec2 uv=gl_FragCoord.xy/resolution;
    float d=1.-uv.y-uBank;
    float z=max(0.,d)*uView.y;
    float wet=smoothstep(0.,17.,z)*(1.-smoothstep(.4,.49,d));
    float depth=clamp(z/(235.*uScale),0.,1.);
    float loop=uTime/48.;
    float phase=6.2831853*loop;
    vec2 p=vec2(uv.x*uView.x,z);
    vec2 place=world*vec2(14.,22.);
    vec3 drift=wind(place/vec2(725.,455.)-vec2(1.,2.)*loop);
    vec3 detail=wind(place/vec2(231.,142.)+vec2(-2.,1.)*loop+.11*drift.xy);
    vec3 slope=cos(vec3(dot(place,vec2(.009,.068))-11.*phase+1.46*drift.x,
                        dot(place,vec2(-.018,.107))-14.*phase+1.28*drift.z,
                        dot(place,vec2(.034,.163))+17.*phase+1.12*detail.y));
    float rise=dot(slope,vec3(.52,.30,.18));
    float across=dot(slope,vec3(.52,-.44,.17));
    vec2 sampleAt=p+vec2(5.*detail.x+2.*drift.y,1.85*detail.y+.68*rise);
    vec2 grid=max(uGrid,vec2(4.));
    vec2 st=sampleAt*vec2(1.,3.4)/grid;
    vec2 dx=vec2(4./grid.x,0.),dy=vec2(0.,4./grid.y);
    vec4 wave=texture2D(uTide,st);
    vec2 grad=vec2(texture2D(uTide,st+dx).r-texture2D(uTide,st-dx).r,
                   texture2D(uTide,st+dy).r-texture2D(uTide,st-dy).r);
    vec2 tilt=wet*grad/(.115+length(grad));
    rise+=1.42*tilt.y;
    across+=1.62*tilt.x;

    vec2 cap=world/vec2(9.94,3.8);
    vec3 fine=wind(cap+vec2(-2.,-5.)*loop+.26*detail.xy);
    vec3 ripple=wind(cap*vec2(1.64,1.92)+vec2(2.,6.)*loop+.16*fine.xy);
    float chop=.74*fine.y+.46*ripple.x;
    float rough=wet*(.54+.46*depth);
    // Kelvin-like waves originate at the bow. Measure in the moving boat's
    // frame so the wake changes direction, not just length, through a bend.
    vec2 course=vec2(cos(keel.z),-sin(keel.z));
    vec2 rel=world-keel.xy;
    float aft=3.05-dot(rel,course);
    float beam=abs(dot(rel,vec2(-course.y,course.x)));
    float run=clamp(keel.w,0.,1.);
    float trail=smoothstep(-.27,1.25,aft)*(1.-smoothstep(4.,9.+run*16.,aft));
    float wedge=beam-(.8*smoothstep(-.5,2.8,aft)+.26*aft);
    float pattern=sin(9.4*wedge-4.1*uTime+1.9*detail.x+.66*fine.y);
    float ridge=trail*exp(-abs(wedge)*1.2);
    float wake=pattern*ridge*(.33+run*1.27);
    float wash=bell(vec2(.3*(aft-3.),1.15*beam));
    float froth=max(0.,.51+pattern)*ridge*(.3+.8*run);
    rise+=wake;
    vec2 bend=vec2(7.*across+5.*drift.x+8.*fine.x+4.*ripple.z,
                   15.*rise+4.*drift.y+36.*chop)*rough;
    vec2 mirror=uv+bend/uView;
    vec2 spread=vec2(.83+rough,1.76+abs(chop)*6.)/uView;
    vec3 ink=.4*readFrame(mirror)+.2*(readFrame(mirror-spread)+readFrame(mirror+spread));
    spread*=vec2(-.66,1.9);
    ink+=.1*(readFrame(mirror-spread)+readFrame(mirror+spread));
    float band=smoothstep(.03,.38,d/uScale);
    vec3 pool=mix(vec3(.81,.823,.79),vec3(.956,.942,.887),band);
    pool=mix(pool,vec3(.44,.443,.425),uDusk*band);
    float facet=clamp(.49+.16*rise+.28*fine.z+.24*ripple.y,.29,.73);
    vec3 color=mix(pool,ink,facet+.15*wash);
    color*=1.-.39*wash-.081*ridge;
    color+=wet*.057*(.64*rise+.7*chop+.4*detail.x);
    color*=1.-.26*max(-tilt.y,0.);
    float crest=max(0.,tilt.y+.23*tilt.x)+.31*length(tilt);
    float broken=.35+.87*smoothstep(-.36,.37,fine.x+.63*ripple.y+.52*detail.x);
    float glimmer=crest*(.27+.24*crest)*broken;
    float rim=exp(-sq((wave.z-.43)/.21))*wet*smoothstep(0.,.14,wave.z);
    float glint=smoothstep(.68,.99,rise+.19*detail.z+.17*drift.x);
    color+=vec3(.91,.97,1.)*(.67*glimmer+.17*rim+.095*wet*min(1.,abs(wave.y))+.105*wet*glint);
    color=mix(color,vec3(1.,.989,.929),min(.98,froth*(.64+1.36*chop+.46*detail.y)));
    // Lose the far water in the same ink haze as the foot of the mountains.
    float distant=smoothstep(-84.,-59.,world.y+3.*detail.y);
    gl_FragColor=vec4(color*color,distant);
  }
`;

export function lake(air:Air, waves:ReturnType<typeof tide>, image:T.Texture, keel:T.Vector4) {
  const resolution=new T.Vector2();
  const bank={value:.5};
  const surface=new T.Mesh(new T.PlaneGeometry(400,86),new T.ShaderMaterial({
    uniforms:{...air,...waves.uniforms,uBank:bank,keel:{value:keel},resolution:{value:resolution},reflection:{value:image}},
    vertexShader:`
      varying vec2 world;
      void main(){
        vec4 p=modelMatrix*vec4(position,1.);
        world=p.xz;
        gl_Position=projectionMatrix*viewMatrix*p;
      }
    `,
    fragmentShader:water,transparent:true,
  }));
  surface.rotation.x=-Math.PI/2;
  surface.position.z=-47;
  surface.position.y=lakeLevel;
  surface.renderOrder=-4;
  return {surface,bank,resolution};
}

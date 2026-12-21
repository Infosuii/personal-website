import * as T from "three";
import { lakeLevel, sailPath } from "./camera";
import { atmosphere, type Air } from "./shared";
import type { Frame } from "./stage";
import { Timber, type Point } from "./timber";

const dark=0x241b16, oak=0x553626, cedar=0x704932, cord=0xb08c5d, cream=0xf1d49f;

function shipwright(air:Air) {
  const build=new Timber();
  // Sweep contoured strakes around a narrow keel. The fore and aft stations
  // rise at different rates, with a flared bow and turned-up stern.
  function station(u:number, height:number, side:number):Point {
    const bow=Math.max(0,u), stern=Math.max(0,-u);
    const beam=(.843-.13*u) * Math.pow(1-Math.abs(u)**2.21,.78);
    const rise=.65*bow**4+.51*stern**5;
    return [
      u*(2.91+.57*height),
      -.31 + height*.816 + rise,
      beam*side*(.322+.678*Math.sin(height*1.71)),
    ];
  }
  const bands=[-.01,.35,.49,.525,.71,.81,.84,.966,1];
  const stains=[dark,0x33221b,0x161611,0x482b20,0x231b18,0xb3401a,dark,cedar];
  for(let j=0;j<40;j++){
    const a=j/20-1, b=(j+1)/20-1;
    for(const side of [-1,1]){
      for(let k=0;k<stains.length;k++){
        const y=bands[k], top=bands[k+1];
        build.face(station(a,y,side),station(b,y,side),station(b,top,side),station(a,top,side),stains[k]);
      }
      build.pole(station(a,1,side),station(b,1,side),.049,cream,.049,5);
      if(j%4===2){
        const base=station(a,1,side);
        build.pole(base,[base[0],base[1]+.109,base[2]],.036,dark);
      }
    }
    build.face(station(a,.928,-1),station(b,.928,-1),station(b,.928,1),station(a,.928,1),j%2===0?cedar:oak);
  }

  // A small slatted cabin, arched roof and planked walkway aft of the mast.
  build.box([-1.43,.781,0],1.54,.57,1.07,0x33251a);
  for(const side of [-1,1]){
    build.box([-1.43,.818,.546*side],1.4,.392,.038,0xd9b87e);
    for(let j=0;j<=8;j++)build.box([-2.11+j*.17,.79,.584*side],.064,.57,.045,dark);
    build.box([-1.43,.90,.581*side],1.48,.053,.049,oak);
  }
  const roof=(t:number,x:number):Point=>[x,1.08+.24*Math.sin(Math.PI*t),1.41*(t-.5)];
  for(let j=0;j<14;j++){
    const a=j/14,b=(j+1)/14;
    build.face(roof(a,-2.33),roof(a,-.563),roof(b,-.563),roof(b,-2.33),j%2?dark:0x312825);
    for(const x of [-2.28,-1.87,-.93,-.6])build.pole(roof(a,x),roof(b,x),.024,cord);
  }
  build.pole([.13,.36,0],[.13,6.21,0],.097,oak,.039,10);
  build.pole([.13,6.165,0],[.13,6.27,0],.077,cord);
  for(const y of [.86,1.54,2.2,3.02,3.73,4.5,5.33,5.85]){
    build.pole([.13,y,0],[.13,y+.068,0],.083,cord);
  }
  for(const side of [-1,1]){
    build.line([.13,5.78,0],[side*3.21,.94,0],.018,dark,.146);
    build.line([.13,4.46,0],[.61,.53,side*.762],.014,dark,.04);
  }
  build.pole([-2.86,1,0],[-3.15,1.68,0],.044,dark);
  build.lamp(-2.945,1.46,.14,.36);
  build.pole([-2.87,.88,.35],[-4.14,-.16,.77],.048,oak,.074);
  build.pole([-3.8,.14,.68],[-4.26,-.29,.78],.087,dark,.105);
  // A boatman, cloak and broad reed hat give the hull a human scale.
  build.pole([1.86,.432,.06],[1.76,1.16,.06],.167,dark,.107);
  build.pole([1.77,1.086,.06],[1.73,1.34,.06],.084,oak);
  build.pole([1.72,1.305,.06],[1.732,1.48,.06],.242,cord,.016,12);
  build.pole([1.8,1.07,.065],[1.59,.91,.18],.055,dark);
  build.pole([1.48,1.25,.08],[2.82,.17,.64],.021,cedar);
  return build.build(air);
}

const cloth = atmosphere + `
  uniform float streamer, wind, trim;
  varying vec2 tex;
  varying float light;
  void main() {
    tex=uv;
    float u=uv.x,v=uv.y;
    float gust=.54+.23*sin(uTime*1.83)+.19*sin(3.47*uTime+v*1.81)+.5*wind;
    vec3 p;
    if (streamer>.5) {
      float ripple=sin(u*9.-uTime*8.2);
      p=vec3(.13-u*1.83,6.14+u*.088 + .105*ripple*u-(1.-v)*(.29-.19*u),
             .14*u*sin(u*8.-uTime*7.2));
      light=.92+.18*ripple;
    } else {
      // The sail hinges at the mast. Its leech is free to swing and billow,
      // while each panel keeps its top and bottom fixed to a bamboo batten.
      float luff=-1.93+.18*v+.147*sin(v*4.55);
      float leech=.065+1.378*(1.-v)+.64*sin(3.14*v);
      float t=mix(luff,leech,u);
      float top=mix(4.98,5.89,u);
      float hem=1.34+.16*sq(2.*u-1.);
      float belly=sin(u*3.14159)*sin(v*2.5+.33);
      float seam=sin(fract(v*7.)*3.14159);
      float fill=.44+.285*gust;
      float swing=trim-.245-.105*sin(uTime*.92)-.18*wind;
      p.x=.13+t*cos(swing)+belly*.128*gust;
      p.y=mix(hem,top,v)+.038*gust*sin(4.*v+uTime*2.4)*(1.-u)-.09*belly;
      p.z=.086+t*sin(swing)+belly*fill+.038*seam*(.8+gust);
      light=.87+.117*seam+.13*belly+.061*cos(u*4.+v*7.+2.*gust);
    }
    gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
  }
`;

const silk = atmosphere + `
  uniform float streamer;
  varying float light;
  varying vec2 tex;
  void main() {
    vec2 p=tex;
    vec3 grain=texture2D(uPaper,p*vec2(1.46,1.93)).rgb-.5;
    vec3 c=mix(vec3(.609,.102,.057),vec3(.929,.244,.116),.48+.57*grain.x+.25*p.y);
    if(streamer<.5){
      float seam=abs(fract(p.y*7.+.5)-.5);
      float edge=min(min(p.x,1.-p.x),min(p.y,1.-p.y));
      float band=1.-smoothstep(.022,.048,seam);
      float threads=1.-smoothstep(.002,.015,abs(fract(p.x*4.+.5)-.5));
      c*=1.-threads*.23;
      // A reserved-paper wind crest between the stiffening strips.
      vec2 q=(p-vec2(.51,.48))*vec2(1.,1.4);
      float stripe=sin(125.*q.y-5.*sin(q.x*17.));
      float crest=(1.-smoothstep(.126,.132,length(q)))*smoothstep(-.34,.38,stripe);
      c=mix(c,vec3(.977,.864,.68),.81*crest);
      c=mix(c,vec3(.19,.096,.052),max(band,1.-smoothstep(.006,.012,edge)));
    }
    c=(c+.046*grain.y)*light;
    gl_FragColor=harbourMist(c,1./gl_FragCoord.w);
  }
`;

export function junk(air:Air) {
  const hull=shipwright(air);
  const wind={value:0},trim={value:0};
  for(const streamer of [0,1]){
    const sail=new T.Mesh(new T.PlaneGeometry(1,1,32,streamer?2:56),new T.ShaderMaterial({
      uniforms:{...air,wind,trim,streamer:{value:streamer}},
      vertexShader:cloth,fragmentShader:silk,side:T.DoubleSide,
    }));
    sail.frustumCulled=false;
    hull.add(sail);
  }
  const keel=new T.Vector4();
  function place(f:Frame,dt:number) {
    const {x,z,heading}=sailPath(f.page);
    const t=f.time;
    const wave=Math.sin(1.53*t+.24*x)+.38*Math.sin(2.97*t+.41*z);
    wind.value+= (1.06*Math.abs(f.velocity)+.56*f.breeze-wind.value)*(1-Math.exp(-3.71*dt));
    const yaw=heading+.041*Math.sin(t*.75)+.077*f.velocity;
    trim.value=.78*Math.sin(heading);
    hull.position.set(x+.132*Math.sin(.748*t),lakeLevel+.059*wave,z+.14*Math.cos(.88*t));
    hull.rotation.set(.026*wave+.058*wind.value,yaw,.018*Math.sin(1.6*t+.11*x)+.012*wind.value,"YXZ");
    keel.set(hull.position.x,hull.position.z,yaw,wind.value);
  }
  return {hull,keel,place};
}

import * as T from "three";
import { atmosphere, dice, instances, quad, type Air } from "./shared";

const sky = atmosphere + `
  uniform sampler2D uHills, uWashi, uSun;
  varying vec2 vUv;
  void main() {
    vec2 q = vec2(vUv.x,1.-vUv.y);
    if (uMirror > .5) q.y = 2.*uHorizon-q.y;
    vec2 pan = (uMouse-vec2(.5))*.014;
    vec2 uv = (q-.5)*vec2(.95*min(1.,.44+uAspect*.52),1.)+.5;
    uv.x = (uv.x-.5) * (1.-.22*uLake) + .5 + pan.x + uSkyPan*.052;
    uv.y = (uv.y - uHorizon + .37)*mix(1.185,1.,uLake)+.162 + pan.y;
    float mist = texture2D(uPaper, vec2(uv.x*.56 + uTime*.006,uv.y*1.26)).r;
    float veil = texture2D(uPaper, vec2(uv.x*1.61 + uTime*.021,uv.y*6.3)).r;
    vec3 c = texture2D(uValley,vec2(uv.x,1.-uv.y)).rgb;
    vec3 fog = vec3(.939,.94,.91);
    float hills = smoothstep(.26,.57,uv.y);
    c = mix(c, fog, (.18*mist + .31*smoothstep(.28,.95,veil))*hills);
    float light = bell((q-vec2(.22,.38))*vec2(3.,4.));
    c = mix(c,vec3(1.,.992,.951),light*.23);
    if(uLake > 0.) {
      vec2 wash = vec2(q.x,(q.y-uHorizon)/uScale);
      vec4 paper = texture2D(uWashi, vUv);
      vec3 rice = mix(vec3(.972,.955,.92),paper.rgb,paper.a);
      c = mix(c, rice, uLake*.93);
      float setting=smoothstep(.54,1.,uPath);
      float cx=mix((uAspect<=1.?.44:.615)-.089*sin(uSkyPan),uAspect<=1.?.705:.804,setting);
      cx+=.052*uDusk;
      vec2 at=vec2((q.x-cx+pan.x)*uAspect/uScale,
                    wash.y+.215-.058*setting+.059*uDusk+pan.y);
      float size=mix(.355,.268,setting);
      vec4 sun=texture2D(uSun,vec2(at.x,-at.y)/size+.5);
      c=mix(c, vec3(1.,.686,.48), (.2+.55*bell(at*2.2))*setting*(.85+.15*mist));
      c=mix(c,mix(sun.rgb,vec3(1.,.985,.815),uDusk),uLake*sun.a);
      // Leave room to pan without stretching a single edge texel on wide screens.
      float span=min(.92,uAspect/(uScale*3.21));
      float sweep=min(.19,.499-.5*span)*sin(uSkyPan*.91-1.22);
      vec2 ridge=vec2(.5+(q.x-.5)*span+sweep,.493-wash.y);
      vec4 range=texture2D(uHills,ridge);
      c=mix(c,range.rgb,range.a*uLake*(.93-.57*uDusk));
      float wisp = smoothstep(.16,.94,veil)*bell(vec2(0.,(wash.y+.04)*8.));
      c=mix(c,rice,uLake*(.41*wisp+.18*mist*step(.0,wash.y)));
    }
    c += vec3(.015,.013,.01)*(mist-.5);
    gl_FragColor=vec4(c*c,1.);
  }
`;

const finish = atmosphere + `
  varying vec2 vUv;
  uniform sampler2D uImage, uDepth;
  float rand(vec2 co){
    vec3 p3=fract(co.xyx*.1031);
    p3 += dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
  }
  void main(){
    vec2 p = vUv;
    float y=1.-p.y;
    vec2 dir = p-.5;
    // Only stalks and branches within a few metres of the lens lose focus.
    float blur=smoothstep(.013,.055,1.-texture2D(uDepth,p).r);
    vec2 drift=dir*dot(dir,dir)*uRush*.023;
    vec3 light;
    if (blur>.005) {
      light=texture2D(uImage,p).rgb;
      vec2 radius=vec2(1./uAspect,1.)*blur*.0043;
      for (int i=1;i<=6;i++) {
        float angle=float(i)*2.4;
        vec2 offset=vec2(cos(angle),sin(angle))*radius*sqrt(float(i)/6.);
        light+=texture2D(uImage,p+offset-drift*float(i)).rgb;
      }
      light/=7.;
    } else if (uRush>.004) {
      // Away from the lens three bilinear samples cover the same line of motion.
      light=(texture2D(uImage,p-drift*.6).rgb+texture2D(uImage,p-drift*3.).rgb+
             texture2D(uImage,p-drift*5.4).rgb)/3.;
    } else light=texture2D(uImage,p).rgb;
    vec3 c=sqrt(max(vec3(0.),light));
    float paper=(1.-smoothstep(.21,.53,p.x))*(1.-smoothstep(.61,.85,y));
    c = mix(c,vec3(.97,.965,.929),paper*uDusk*.88*step(1.,uAspect));
    if (uAspect<=1.) {
      float wash = smoothstep(.35,.49,y);
      c=mix(c,vec3(.961,.952,.923),wash*uDusk*.98);
    }
    // A slight optical falloff at the edges and a static silver grain.
    c *= 1.-(.145-.108*uLake)*dot(dir,dir);
    c += (rand(gl_FragCoord.xy)-.5)*.026;
    gl_FragColor=vec4(c,1.);
  }
`;

export function scenery(air: Air, frame: T.WebGLRenderTarget, hills: T.Texture, washi: T.Texture, sun: T.Texture) {
  // Shade the sky only where opaque grass, branches and timber left a gap.
  const backdrop=quad({...air, uHills:{value:hills}, uWashi:{value:washi}, uSun:{value:sun}},sky);
  backdrop.material.depthTest=true;
  backdrop.renderOrder=10;
  return {
    sky: backdrop,
    final: quad({...air,uImage:{value:frame.texture},uDepth:{value:frame.depthTexture}},finish),
  };
}

const leafVertex = atmosphere + `
  attribute vec3 root;
  attribute vec4 trait;
  varying vec2 tex;
  varying float opacity;
  varying float shade;
  uniform float uAge;
  uniform vec2 uStart;
  void main() {
    float seed = trait.z;
    bool burst = root.z<0.;
    float close = abs(root.z);
    float t = uTime*(.12 + .17*seed);
    float path = smoothstep(.04,.7,uPath)*.64 + uPath*.34;
    float travel = t*(.09+.34*close)+path*(.97+close);
    float phase = t*10.+seed*300.;
    float x = fract(root.x-travel);
    float y = root.y + (.3+.21*seed)*(x-.46)+.045*sin(phase*.68);
    vec2 p = vec2(x*1.24-.12,y);
    float size = trait.x*mix(.38,1.,close*close);
    opacity = .77+.21*sin(seed*70.);
    float spin = phase*.83;
    if(burst){
      float age = clamp(uAge/(1.+seed*.91),.0,1.);
      float radial=1.-pow(1.-age,3.);
      float a = 35.*root.y+age*1.15;
      vec2 jump = vec2(cos(a),sin(a))*radial*(.02+.052*root.x);
      p = uStart + vec2((jump.x-.12*age)/uAspect,jump.y+sin(age*3.14)*.038-age*age*.08);
      opacity *= 1.-smoothstep(.39,1.,age);
      spin += age*7.;
      size = (.01+.012*seed)*(1.-age*.4);
    } else {
      vec2 delta=(p-uMouse)*vec2(uAspect,1.);
      float influence=.12*bell(delta*4.)*uTouch;
      p += (delta+vec2(-.033,.013))*influence;
      opacity *= mix(1.,.32,uLake*(1.-uDusk));
      float clearText=1.-smoothstep(.37,.55,p.x);
      opacity *= 1.-clearText*(1.-smoothstep(.08,.21,abs(.61-p.y)))*.86;
      opacity *= 1.-smoothstep(.76,.95,p.y)*.9;
      if(uAspect<=1.)opacity*=mix(1.,.08,smoothstep(.34,.56,p.y)*(1.-uLake)+uLake*(1.-smoothstep(.44,.56,p.y)));
      p.y += .16*sin(6.*path+seed*53.)*uRush;
    }
    shade = (.8+.23*abs(cos(spin))+.19*uRush);
    vec2 bend = position.xy;
    bend.y *= .71+.38*cos(phase*1.8);
    bend.y += .26*abs(bend.x)*sin(phase);
    bend=mat2(cos(spin),sin(spin),-sin(spin),cos(spin))*bend;
    tex = uv;
    gl_Position=vec4(2.*(p+vec2(bend.x/uAspect,bend.y)*size*(1.+1.5*uRush*close))-1.,0.,1.);
  }
`;
const leafFragment = `
  varying vec2 tex;
  varying float opacity;
  varying float shade;
  uniform sampler2D uLeaf;
  void main(){
    vec4 s=texture2D(uLeaf,tex);
    gl_FragColor=vec4(s.rgb*shade,s.a*opacity);
  }
`;

export function airborne(air: Air, leaf: T.Texture) {
  const rand = dice(455);
  const roots: number[] = [], traits: number[] = [];
  for (let i=0; i<95; i++) {
    const close = i>87 ? -rand() : i<73 ? rand()*.66 : .64+rand()*.36;
    roots.push(rand(),rand()*.83+.055,close);
    traits.push(.012+rand()**3*(Math.abs(close)>.84 ? .07 : .034),rand(),rand(),rand());
  }
  const gust = { uStart:{ value:new T.Vector2() }, uAge:{ value:5 } };
  const leaves = instances(new T.PlaneGeometry(1,1,2,1), roots, traits, new T.ShaderMaterial({
    uniforms: { ...air, ...gust, uLeaf:{value:leaf} }, vertexShader: leafVertex, fragmentShader: leafFragment,
    side: T.DoubleSide, transparent: true, depthTest:false, depthWrite:false,
  }));
  leaves.material.forceSinglePass = true;
  const flecks = new T.BufferGeometry();
  flecks.setAttribute("position",new T.Float32BufferAttribute(Array.from({ length: 1350 },rand),3));
  const pollen = new T.Points(flecks, new T.ShaderMaterial({
    uniforms:air, vertexShader:atmosphere+`
      varying float alpha;
      void main(){
        float depth=position.z;
        vec2 p=fract(position.xy+vec2(-.016,.007)*(uTime+uPath*17.)*(depth+.4));
        p.y+=.04*sin(2.*3.14*p.x+uTime*.4+depth*3.);
        gl_Position=vec4(p*2.-1.,0.,1.);
        gl_PointSize=1.+depth*depth*(2.+5.*uRush);
        alpha=depth*(.14+.58*uRush+.27*(1.-p.y));
      }`, fragmentShader:`
      varying float alpha;
      void main(){
        gl_FragColor=vec4(1.,.99,.96,alpha*(1.-smoothstep(.12,.5,length(gl_PointCoord-.5))));
      }`, transparent:true,depthTest:false,depthWrite:false,
  }));
  pollen.frustumCulled=false;
  return { leaves, pollen, gust };
}

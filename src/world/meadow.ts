import * as T from "three";
import { lakeLevel } from "./camera";
import { atmosphere, dice, instances, mix, smooth, type Air } from "./shared";

const bladeVertex = atmosphere + `
  attribute vec3 root;
  attribute vec4 trait;
  varying vec2 tex;
  varying float light;
  void main(){
    vec4 clip = projectionMatrix*modelViewMatrix*vec4(root+vec3(0,1,0),1.);
    if(clip.w<.02 || abs(clip.x)>clip.w+4. || clip.y < -clip.w-3.6) {
      gl_Position=vec4(-2.,-2.,-2.,1.);
      return;
    }
    float sweep = .43*sin(root.x*1.3+root.z*2.2+uTime*1.7) +
                  .23*sin(root.x*1.8-root.z*3.8+uTime*3.1) +
                  .34*cos(root.x*.64+root.z*1.8+uTime*1.31);
    float twist = sweep+.27*sin(trait.x*61.+uTime*3.);
    vec2 delta = cursor(clip);
    float impulse = uBreeze*bell((delta+vec2(.065,0))*vec2(6.,9.));
    float lean = .57+.15*twist + .34*(trait.x-.42)+.4*impulse;
    float h = uv.y;
    vec3 stem = vec3(position.x*trait.y - lean*h*mix(.33,1.,h),
                     h*(1.10 - h*lean*.35) - position.x*lean*.48*h,
                     (trait.x-.5)*position.x*.58 + h*h*twist*.08);
    vec3 pos = root + stem*trait.z;
    gl_Position = projectionMatrix*modelViewMatrix*vec4(pos,1.);
    tex = vec2((mix(.007,.993,uv.x)+floor(trait.x*4.))*.25,uv.y);
    float depth = - (modelViewMatrix*vec4(pos,1.)).z;
    float shade = .14*sweep + .06*twist + .08*impulse;
    light = trait.w * (.92+shade) * (.61+.54*smoothstep(0.,1.,h)) *
       mix(.54,1.04,smoothstep(1.,22.,depth));
  }
`;

const bladeFragment = `
  uniform sampler2D uTuft;
  varying vec2 tex;
  varying float light;
  void main(){
    vec4 s = texture2D(uTuft,tex);
    if(s.a<.31)discard;
    vec3 c = s.rgb * light;
    c = mix(vec3(.03,.057,.054), c, .95);
    gl_FragColor=vec4(c*c, smoothstep(.3,.8,s.a));
  }
`;

// Fine, curved stalks interrupt the silhouettes of the denser grass clumps.
const plumeVertex = atmosphere + `
  attribute vec3 root;
  attribute vec4 trait;
  varying vec2 tex;
  varying float light;
  void main(){
    vec4 eye=modelViewMatrix*vec4(root,1.);
    vec4 clip=projectionMatrix*eye;
    if(clip.w<-.4 || abs(clip.x)>clip.w+5. || clip.y < -clip.w-6.) {
      gl_Position=vec4(-2.,-2.,-2.,1.);
      return;
    }
    vec2 delta=cursor(clip);
    float gust=uBreeze*bell(delta*5.);
    float sway=.15*sin(root.x*1.3+root.z*2.2+uTime*1.7)+.07*sin(root.x*.89+uTime*3.);
    float h=uv.y;
    float lean=.31+.42*trait.x+sway+.29*gust;
    float head=smoothstep(.60,.79,h)*(1.-smoothstep(.81,1.,h));
    float w=.009+head*trait.y;
    vec2 tangent=normalize(vec2(-(.31+1.38*h)*lean,1.-.41*h*lean));
    vec3 p=root+trait.z*vec3(-lean*h*(.31+.69*h),h*(1.-.205*h*lean),.14*h*sway);
    p.xy+=vec2(tangent.y,-tangent.x)*w*position.x;
    tex=uv;
    light=trait.w*(.73+.25*smoothstep(1.,21.,-eye.z)+.14*sway);
    gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
  }
`;
const plumeFragment = `
  varying vec2 tex;
  varying float light;
  void main(){
    float edge=abs(tex.x-.5);
    float barb=.5+.5*sin(125.*(tex.y-.19*edge));
    if(edge>.34+.16*barb)discard;
    vec3 c=mix(vec3(.38,.39,.32),vec3(1.,.987,.923),smoothstep(.56,.78,tex.y));
    c*=light*(.84+.19*barb);
    gl_FragColor=vec4(c*c,1.);
  }
`;

function ground(x: number, z: number) {
  const ridge = z+1.1+.55*Math.sin(x*.64);
  const noise = .12*Math.sin(x*.5+z*.72)+.11*Math.sin(x*.78-z*1.8)+.16*Math.cos(z*.54-x*.31);
  const hollow = .48*Math.exp(-((x+3.49)**2*.83+ridge*ridge*.16));
  const field = -1.64 + noise + 1.06*Math.exp(-ridge*ridge*.103) - hollow;
  const root = .085-.034*x*x-.046*z*z + .4*noise;
  const rise = mix(root,field,smooth(1.74,4.4,Math.hypot(x,z*1.27)));
  // The ledge below the tree falls away into the actual water plane.
  return mix(rise,lakeLevel-.8,smooth(2.1,11.2,-z+.82*Math.sin(x*.57)));
}

function islet(x: number, z: number) {
  const r=Math.hypot(x,z*1.78)+.25*Math.cos(x*3+z*2);
  return .08-.032*r*r-.55*smooth(4,6.2,r);
}

function terrain(air:Air, far:boolean, lite=false) {
  const span=far?16:86, depth=far?10:74;
  const soil = new T.PlaneGeometry(span,depth,far?64:lite?90:180,far?40:lite?82:164);
  const verts = soil.attributes.position;
  for (let i=0; i<verts.count; i++) {
    const x = verts.getX(i), z = (far?0:24)-verts.getY(i);
    verts.setXYZ(i,x,(far?islet:ground)(x,z),z);
  }
  soil.computeVertexNormals();
  return new T.Mesh(soil,new T.ShaderMaterial({
    uniforms:air, side:far?T.DoubleSide:T.FrontSide,
    vertexShader:`
      varying vec3 p;
      varying float light;
      void main(){
        p=position;
        light=.7+.35*max(0.,dot(normal,normalize(vec3(-.44,.86,.34))));
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      uniform sampler2D uPaper;
      varying vec3 p;
      varying float light;
      void main(){
        vec2 uv=p.xz+vec2(p.y*.16,p.y*.34);
        vec3 n=texture2D(uPaper,uv*.19).rgb;
        vec3 fine=texture2D(uPaper,uv*1.53).rgb;
        vec3 c=mix(vec3(.082,.091,.075),vec3(.31,.307,.25),n.r*.66+fine.b*.34);
        c*=light*(.7+.49*fine.g);
        gl_FragColor=vec4(c*c,1.);
      }`,
  }));
}

export function meadow(air: Air, tuft: T.Texture, lite: boolean) {
  const bank = new T.Group(), island = new T.Group();
  bank.add(terrain(air,false,lite));
  island.add(terrain(air,true));
  const rand = dice(3049);
  const rock = new T.IcosahedronGeometry(1, lite?1:2);
  const pos = rock.getAttribute("position");
  for (let i=0; i<pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const v = .92 + .067*Math.sin(x*5+y*3+z*2) + .091*Math.cos(x*2+z*4);
    pos.setXYZ(i,x*v,y*v,z*v);
  }
  rock.computeVertexNormals();
  const stone = new T.ShaderMaterial({
    uniforms: air, side: T.DoubleSide,
    vertexShader: `
      varying vec3 coord;
      varying float l;
      void main(){
        vec4 p = instanceMatrix * vec4(position,1.);
        coord=p.xyz;
        vec3 n = normalize(mat3(instanceMatrix) * mix(normal,position,.74));
        l = .62 + .52*max(0.,dot(n,vec3(-.59,.74,.36)));
        gl_Position=projectionMatrix*modelViewMatrix*p;
      }`,
    fragmentShader: `
      uniform sampler2D uPaper;
      varying vec3 coord;
      varying float l;
      void main(){
        vec2 uv=coord.xz+vec2(coord.y*.35,coord.y*1.35);
        vec3 n=texture2D(uPaper,uv*.51).rgb;
        vec3 grit=texture2D(uPaper,uv*3.6).rgb;
        vec3 c=mix(vec3(.145,.15,.134),vec3(.41,.41,.364),n.r)*l;
        c*=.72+.32*n.g+.26*grit.b;
        gl_FragColor=vec4(c*c,1.);
      }`,
  });
  const pebble = new T.Object3D();
  for(const far of [false,true]){
    const outcrop = new T.InstancedMesh(rock,stone,lite?168:265);
    for (let i=0; i<outcrop.count; i++) {
      const a = rand()*Math.PI*2, r = Math.sqrt(rand());
      const x = r*Math.cos(a)*5.81, z = r*Math.sin(a)*3.03;
      const path = Math.exp(-((x+3.72)**2+z*z*.12));
      const w = .058 + rand()**3 * (far?.77:.48)*(1-.76*path);
      pebble.position.set(x, (far?islet:ground)(x,z)-.083*w, z);
      pebble.rotation.set(rand()*.21,rand()*3,.1-rand()*.28);
      pebble.scale.set(w*1.43,w*(.35+.36*rand()),w*.87);
      pebble.updateMatrix();
      outcrop.setMatrixAt(i,pebble.matrix);
    }
    (far?island:bank).add(outcrop);
  }

  const roots: number[] = [], traits: number[] = [];
  const stems: number[] = [], seed: number[] = [];
  // Sow from the camera outwards: front-to-back depth rejection matters here.
  for (let z=58; z>-8; z-=lite?.56:.39) {
    const edge = z>28 ? 16 : 31;
    for (let x=-edge; x<edge; x+=(lite?.46:.26)+rand()*.24) {
      const xp = x + (rand()-.5)*.41, zp = z + rand()*.44;
      const light = Math.sin(.98*xp + zp*1.16)*.085 + Math.sin(zp*.64-xp*.62)*.062;
      const shadow = Math.exp(-(xp*xp*.092+zp*zp*.111));
      const gap = Math.exp(-((xp+3.53+zp*.13)**2*.55+zp*zp*.036));
      const size = 1.42*(1+.42*light)*(.79+rand()*.52)*(1-.81*shadow)*(1-.41*gap);
      const y=ground(xp,zp);
      roots.push(xp,y-.14,zp);
      traits.push(rand(),(lite?.69:.50)+rand()*.29,size,(.81+rand()*.31+light)*(1-.39*shadow));
      if(z<32 && Math.abs(xp)<21 && rand()<.52){
        stems.push(xp+.16,y-.08,zp);
        seed.push(rand(),.022+.047*rand(),size*(1.03+.29*rand()),(.77+.35*rand())*(1-.31*shadow));
      }
    }
  }
  const grass = instances(new T.PlaneGeometry(1,1,1,lite?2:4), roots, traits, new T.ShaderMaterial({
    uniforms: { ...air, uTuft: { value: tuft } }, vertexShader: bladeVertex,
    fragmentShader: bladeFragment, side: T.DoubleSide, alphaToCoverage: !lite,
  }),lite);
  bank.add(grass);
  bank.add(instances(new T.PlaneGeometry(1,1,1,8),stems,seed,new T.ShaderMaterial({
    uniforms:air,vertexShader:plumeVertex,fragmentShader:plumeFragment,side:T.DoubleSide,
  }),lite));
  return { bank, island };
}

import * as T from "three";
import { atmosphere, dice, instances, type Air } from "./shared";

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
    float lean = .68+.19*twist + .29*(trait.x-.42)+.48*impulse;
    float h = uv.y;
    vec3 stem = vec3(position.x*trait.y - lean*h*mix(.33,1.,h),
                     h*(1.10 - h*lean*.35) - position.x*lean*.48*h,
                     (trait.x-.5)*position.x*.58 + h*h*twist*.08);
    vec3 pos = root + stem*trait.z;
    gl_Position = projectionMatrix*modelViewMatrix*vec4(pos,1.);
    tex = vec2((uv.x+floor(trait.x*4.))*.25,uv.y);
    float depth = - (modelViewMatrix*vec4(pos,1.)).z;
    float shade = .14*sweep + .06*twist + .08*impulse;
    light = trait.w * (.88+shade) * (.62+.5*smoothstep(0.,1.,h)) *
       mix(.37,1.04,smoothstep(3.,26.,depth));
  }
`;

const bladeFragment = `
  uniform sampler2D uTuft;
  varying vec2 tex;
  varying float light;
  void main(){
    vec4 s = texture2D(uTuft,tex);
    if(s.a<.19)discard;
    vec3 c = s.rgb * light;
    c = mix(vec3(.03,.057,.054), c, .95);
    gl_FragColor=vec4(c*c, smoothstep(.18,.83,s.a));
  }
`;

function ground(x: number, z: number) {
  const hill = Math.exp(-((x*x*.054+z*z*.21)));
  return -1.64 + hill*1.59 + .14*Math.sin(x*.5+z*.72) + .15*Math.sin(x*.78-z*1.8)
    + .22*Math.cos(z*.54-x*.31) - .084*Math.cos(z*2+x*3);
}

export function meadow(air: Air, tuft: T.Texture, lite: boolean) {
  const bank = new T.Group();
  const rand = dice(3049);
  const rock = new T.DodecahedronGeometry(1, lite?0:1);
  const pos = rock.getAttribute("position");
  for (let i=0; i<pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const v = .83 + .127*Math.sin(x*8+y*6+z*2) + .121*Math.cos(x*2+z*4);
    pos.setXYZ(i,x*v,y*v,z*v);
  }
  rock.computeVertexNormals();
  const outcrop = new T.InstancedMesh(rock, new T.ShaderMaterial({
    uniforms: air,
    vertexShader: `
      varying vec3 coord;
      varying float l;
      void main(){
        vec4 p = instanceMatrix * vec4(position,1.);
        coord=p.xyz;
        vec3 n = normalize(mat3(instanceMatrix) * normal);
        l = .57 + .67*max(0.,dot(n,vec3(-.59,.74,.36)));
        gl_Position=projectionMatrix*modelViewMatrix*p;
      }`,
    fragmentShader: `
      uniform sampler2D uPaper;
      varying vec3 coord;
      varying float l;
      void main(){
        vec3 n=texture2D(uPaper,(coord.xy+coord.z*.57)*.26).rgb;
        vec3 c = mix(vec3(.13,.13,.103),vec3(.38,.39,.34),n.r) * l * (.56+.93*n.g);
        gl_FragColor=vec4(c*c,1.);
      }`,
  }), lite?220:570);
  const pebble = new T.Object3D();
  for (let i=0; i<outcrop.count; i++) {
    const a = rand()*Math.PI*2, r = Math.sqrt(rand());
    const x = r*Math.cos(a)*6.1, z = r*Math.sin(a)*2.68;
    const w = .12 + rand()**3 * (x*x+z*z<4 ? .28 : .84);
    pebble.position.set(x, ground(x,z)-.055, z);
    pebble.rotation.set(rand()*.62,rand()*3,.1-rand()*.57);
    pebble.scale.set(w*1.43,w*(.4+.45*rand()),w*.87);
    pebble.updateMatrix();
    outcrop.setMatrixAt(i,pebble.matrix);
  }
  bank.add(outcrop);

  const roots: number[] = [], traits: number[] = [];
  // Sow from the camera outwards: front-to-back depth rejection matters here.
  for (let z=58; z>-4; z-=lite?.64:.39) {
    const edge = z>28 ? 16 : 26;
    for (let x=-edge; x<edge; x+=(lite?.55:.276)+rand()*.28) {
      const xp = x + (rand()-.5)*.41, zp = z + rand()*.44;
      const light = Math.sin(.98*xp + zp*1.16)*.085 + Math.sin(zp*.64-xp*.62)*.062;
      const shadow = Math.exp(-(xp*xp*.041+zp*zp*.074));
      const size = 1.51*(1+.42*light)*(.79+rand()*.57)*(1-.85*shadow);
      roots.push(xp,ground(xp,zp)-.19,zp);
      traits.push(rand(),(lite?.79:.54)+rand()*.33,size,(.78+rand()*.36+light)*(1-.57*shadow));
    }
  }
  const grass = instances(new T.PlaneGeometry(1,1,1,lite?2:4), roots, traits, new T.ShaderMaterial({
    uniforms: { ...air, uTuft: { value: tuft } }, vertexShader: bladeVertex,
    fragmentShader: bladeFragment, side: T.DoubleSide, alphaToCoverage: !lite,
  }));
  bank.add(grass);

  const soil = new T.PlaneGeometry(60,60,111,129);
  const verts = soil.attributes.position;
  for (let i=0; i<verts.count; i++) {
    const x = verts.getX(i), z = 25-verts.getY(i);
    verts.setXYZ(i,x,ground(x,z)-.1,z);
  }
  const earth = new T.Mesh(soil,new T.MeshBasicMaterial({ color: 0x212722, fog:false }));
  grass.add(earth);
  return { bank, grass };
}

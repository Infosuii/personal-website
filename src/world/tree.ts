import * as T from "three";
import branches from "./branches.json";
import { atmosphere, dice, instances, mix, type Air } from "./shared";

const woodVertex = `
  varying vec2 bark;
  varying float light;
  void main() {
    bark = uv;
    vec3 n = normalize(normal);
    float highlight = max(0., dot(n,normalize(vec3(-.82, .6, .48))));
    light = .46 + .8*highlight + .72*pow(1.-abs(n.z),3.);
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
  }
`;
const woodFragment = `
  uniform sampler2D uPaper;
  varying vec2 bark;
  varying float light;
  void main() {
    vec3 fiber = texture2D(uPaper, bark).rgb;
    vec2 grain = vec2(bark.x*6.+fiber.g*.11,bark.y*1.47);
    vec3 ridges = texture2D(uPaper,grain).rgb;
    float split = smoothstep(.49,.76,ridges.r+.12*ridges.g);
    float v = (.51 + fiber.b*.52 + fiber.g*.27 + .33*split) * light;
    vec3 color = mix(vec3(.117,.098,.09),vec3(.21,.165,.133),ridges.b)*v;
    gl_FragColor = vec4(color*color,1.);
  }
`;

const sprigVertex = atmosphere + `
  attribute vec3 root;
  attribute vec4 trait;
  varying vec2 tex;
  varying vec3 tone;
  void main(){
    vec3 pos = root;
    float wind = sin(1.9*pos.x+uTime*2.2+pos.y) * .6 + sin(pos.x*.89+uTime*1.5 + pos.z) * .4;
    float speed = .54+.46*sin(uTime*3.4+trait.z*93.);
    pos.x -= (.12*wind+.045*speed)*(.35+trait.x);
    pos.y += .044*wind;
    vec4 mv = modelViewMatrix*vec4(pos,1.);
    vec2 delta = cursor(projectionMatrix*mv);
    // Sprigs follow the breeze together rather than parting around the pointer.
    float impulse = (.05*uTouch+.35*uBreeze)*bell(delta*6.5);
    mv.xy += vec2(-.25,.07+.07*wind)*impulse*(.57+trait.x);
    float a = trait.y*6.28 + wind*.19 + speed*.08 + impulse*.36;
    vec2 leaf = position.xy * vec2(1.,.8) * trait.x;
    mv.xy += mat2(cos(a),sin(a),-sin(a),cos(a))*leaf;
    tex = vec2((uv.x+floor(4.*trait.z))*.25,uv.y);
    float light = (trait.w+.046*wind + .055*impulse);
    tone = vec3(light,pow(light,1.6),light);
    gl_Position = projectionMatrix*mv;
  }
`;
const sprigFragment = atmosphere + `
  uniform sampler2D uSprig;
  varying vec2 tex;
  varying vec3 tone;
  void main(){
    vec4 patchColor=texture2D(uSprig,tex);
    if(patchColor.a<.27) discard;
    vec3 c=patchColor.rgb*tone;
    c.r = min(1., c.r*1.07);
    c.gb += vec2(.045,.04)*sq(c.r);
    c *= 1. - .32*uDusk;
    gl_FragColor=vec4(c*c,smoothstep(.24,.72,patchColor.a));
  }
`;

const up = new T.Vector3(0, 0, 1);

export function maple(air: Air, sprig: T.Texture, lite: boolean) {
  const rand = dice(65382);
  const tree = new T.Group();
  const positions: number[] = [], tex: number[] = [], indices: number[] = [];
  const seams: number[] = [];
  const roots: number[] = [], traits: number[] = [];
  const joints: T.Vector3[] = [];
  const point = (x: number, y: number, depth: number) => new T.Vector3((x-906)/100, (982-y)/100, depth);

  // Sweep an irregular, tapering ring along each spline. Fuse all the bark,
  // including the small twigs, into one indexed mesh.
  function grow(knots: T.Vector3[], radii: number[], sides: number, steps: number) {
    const path = new T.CatmullRomCurve3(knots);
    const offset = positions.length / 3;
    let axis = up.clone();
    let length = 0;
    let prev = knots[0];
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const origin = path.getPoint(t);
      length += origin.distanceTo(prev);
      prev = origin;
      const dir = path.getTangent(t);
      const cross = new T.Vector3().crossVectors(dir, axis).normalize();
      axis = new T.Vector3().crossVectors(cross, dir).normalize();
      const f = t*(radii.length-1);
      const r = mix(radii[Math.floor(f)], radii[Math.ceil(f)], f%1);
      const first = positions.length/3;
      if (sides>=9)seams.push(first,first+sides);
      for (let j = 0; j <= sides; j++) {
        const a = j/sides*Math.PI*2;
        const width = r*(1+.061*Math.sin(a*5+length*2.8)+.085*Math.cos(a*3-length*3.1)+rand()*.052);
        const pos = origin.clone().addScaledVector(axis, Math.cos(a)*width).addScaledVector(cross, Math.sin(a)*width);
        if (j===sides)positions.push(positions[first*3],positions[first*3+1],positions[first*3+2]);
        else positions.push(pos.x, pos.y, pos.z);
        tex.push(j/sides, length*.16);
        if (i && j) {
          const b = offset+i*(sides+1)+j;
          const a = b-sides-1;
          indices.push(a-1,a,b,b,b-1,a-1);
        }
      }
      if (sides >= 9) joints.push(origin);
    }
  }

  const trunk = branches.limbs[2];
  const closest = (p: T.Vector3) => {
    let dist = Infinity, match = p;
    for (const n of joints) {
      const d = (n.x-p.x)**2+(n.y-p.y)**2;
      if (d < dist) { match = n; dist = d; }
    }
    return match;
  };
  for (const limb of [trunk, ...branches.limbs.filter(l => l !== trunk)]) {
    const center = closest(point(limb[0][0], limb[0][1], 0));
    const fan = (rand()-.5)*2.5;
    const pts = limb.map(([x,y], j) => {
      const t = j/(limb.length-1);
      const z = center.z + Math.sin(t*Math.PI*2)*.29 + fan*t;
      const root = limb===branches.limbs[0] || limb===branches.limbs[1];
      return j ? point(x,root?y+42*t*t:y,z) : center;
    });
    grow(pts, limb.map(p => p[2]/100), limb === trunk ? 26 : 12, pts.length*6);
  }
  for (const side of [-1, 1]) {
    const pads = side > 0 ? branches.front : branches.back;
    for (const [x,y,w,h,tilt,ax,ay] of pads) {
      const origin = closest(point(ax,ay,0));
      const pos = point(x,y,(.32+rand()*1.88)*side+.27*Math.cos(.013*x));
      const fork = origin.clone().lerp(pos,.55);
      fork.y -= .2;
      fork.x += (rand()-.5)*.34;
      grow([origin,fork,pos], [.062,.044,.013], 7, 9);
      for (let i=0;i<(lite ? 6 : 12);i++) {
        const a = rand()*Math.PI*2, dx = Math.cos(a)*w*.0084;
        const end = pos.clone().add(new T.Vector3(dx, (rand()-.35)*h*.008 - dx*tilt, Math.sin(a)*w*.0063));
        const joint = fork.clone().lerp(end,.56);
        joint.y += (rand()-.6)*.4;
        grow([fork,joint,end], [.025,.014,.002], 4, 4);
      }
      for (let i=0; i<19+w*h*(lite ? .009 : .023); i++) {
        const a = rand()*Math.PI*2, d = Math.sqrt(rand());
        const dx = d*Math.cos(a)*w*.01, z = d*Math.sin(a);
        const v = (rand()*2-1)*Math.sqrt(1-d*d);
        const dy = v*h*.01 - tilt*dx;
        roots.push(pos.x+dx, pos.y+dy, pos.z+z*w*.0065);
        const light = .75 + v*.51 + (.15*rand()) + .08*z + .16*side - .08*dx;
        traits.push((lite?.43:.28)+rand()*.55, rand(), rand(), Math.max(.31, light));
      }
    }
  }
  for(let i=0;i<7;i++){
    const angle=i*2.4;
    const dx=Math.cos(angle), dz=Math.sin(angle);
    grow([
      point(904,946,0),
      new T.Vector3(.67*dx,.24,.52*dz),
      new T.Vector3(1.27*dx,.066,1.07*dz),
      new T.Vector3(1.97*dx,-.28,1.45*dz),
    ],[.33,.208,.093,.006],10,18);
  }
  const bark = new T.BufferGeometry();
  bark.setAttribute("position", new T.Float32BufferAttribute(positions, 3));
  bark.setAttribute("uv", new T.Float32BufferAttribute(tex, 2));
  bark.setIndex(indices);
  bark.computeVertexNormals();
  const normals=bark.getAttribute("normal");
  const n=new T.Vector3(),other=new T.Vector3();
  for(let i=0;i<seams.length;i+=2){
    const a=seams[i],b=seams[i+1];
    n.fromBufferAttribute(normals,a).add(other.fromBufferAttribute(normals,b)).normalize();
    normals.setXYZ(a,n.x,n.y,n.z);
    normals.setXYZ(b,n.x,n.y,n.z);
  }
  tree.add(new T.Mesh(bark, new T.ShaderMaterial({
    uniforms: air, vertexShader: woodVertex, fragmentShader: woodFragment, side: T.DoubleSide,
  })));
  tree.add(instances(new T.PlaneGeometry(), roots, traits, new T.ShaderMaterial({
    uniforms: { ...air, uSprig: { value: sprig } },
    vertexShader: sprigVertex, fragmentShader: sprigFragment, alphaToCoverage: true,
  }), lite));
  return tree;
}

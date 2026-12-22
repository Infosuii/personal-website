import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { shared } from "./globals";

const cell = [160, 900] as const;
const papers = ["#f2e8d2", "#e7b9a2", "#e6cd94", "#c9d3c2", "#c4cdd8", "#efe0c4"];

/** Writes each name down its own strip of paper, the way wishes are written for Tanabata. */
function written(names: string[]) {
  const canvas = document.createElement("canvas"), g = canvas.getContext("2d")!, [w, h] = cell;
  canvas.width = w * names.length;
  canvas.height = h;
  names.forEach((name, i) => {
    g.save();
    g.beginPath();
    g.rect(i * w, 0, w, h);
    g.clip();
    g.fillStyle = papers[i % papers.length];
    g.fillRect(i * w, 0, w, h);
    g.globalAlpha = .05;
    for (let k = 0; k < 240; k++) {
      g.strokeStyle = k % 2 ? "#fff" : "#4a3420";
      g.beginPath();
      const x = i * w + (k * 73 % w), y = k * 131 % h, a = k * 2.4;
      g.moveTo(x, y);
      g.lineTo(x + Math.cos(a) * 26, y + Math.sin(a) * 26);
      g.stroke();
    }
    g.globalAlpha = 1;
    g.strokeStyle = "rgba(120,40,24,.55)";
    g.lineWidth = 3;
    g.strokeRect(i * w + 11, 11, w - 22, h - 22);
    if (name) {
      g.translate(i * w + w / 2, 92);
      g.rotate(Math.PI / 2);
      let size = 104;
      do g.font = `600 ${size}px "Cormorant Garamond Variable", Georgia, serif`; while (g.measureText(name).width > h - 270 && (size -= 4) > 40);
      g.fillStyle = "#1b1a18";
      g.textBaseline = "middle";
      g.fillText(name, 0, 4);
      g.setTransform(1, 0, 0, 1, 0, 0);
    }
    g.fillStyle = "#a3281a";
    g.fillRect(i * w + w / 2 - 25, h - 104, 50, 50);
    g.fillStyle = papers[i % papers.length];
    g.fillRect(i * w + w / 2 - 13, h - 92, 26, 5);
    g.fillRect(i * w + w / 2 - 13, h - 78, 26, 5);
    g.fillRect(i * w + w / 2 - 2.5, h - 92, 5, 27);
    g.restore();
  });
  const t = new T.CanvasTexture(canvas);
  t.anisotropy = 8;
  t.generateMipmaps = true;
  t.minFilter = T.LinearMipmapLinearFilter;
  return t;
}

export type Strip = { at: T.Matrix4; name?: number; tint?: number };

/** Strips of paper on cords. They turn with every breath of wind, and the chosen one turns to you. */
export function slips(strips: Strip[], names: string[], size: [number, number]) {
  const map = written(names.length ? names : [""]), n = strips.length;
  const g = new T.PlaneGeometry(1, 1, 3, 14).translate(0, -.5, 0), own = new Float32Array(n * 4), c = new T.Color();
  strips.forEach((s, i) => { c.set(papers[(s.tint ?? i) % papers.length]); own.set([s.name ?? -1, c.r, c.g, c.b], i * 4); });
  g.setAttribute("own", new T.InstancedBufferAttribute(own, 4));
  const uniforms = { ...shared, uNames: { value: map }, uCount: { value: Math.max(1, names.length) }, uSize: { value: new T.Vector2(...size) }, uChosen: { value: new Float32Array(16) } };
  const vertex = `
    ${common}
    attribute vec4 own;
    uniform vec2 uSize;
    uniform float uChosen[16];
    varying vec2 vUv;
    varying vec3 vN,vWorld;
    varying vec4 vOwn;
    varying float vChosen;
    void main(){
      mat4 m=modelMatrix*instanceMatrix;
      float seed=dot(m[3].xz,vec2(3.1,5.7)),t=-position.y,chosen=own.x<0.?0.:uChosen[int(own.x+.5)];
      vec4 give=swung(uSway,m[3].xz);vec2 blow=vec2(length(give.xy)+.35*dot(give.zw,uWind.xy),0.);
      float calm=1.-.85*chosen;
      vec2 wind=vec2(dot(normalize(m[0].xz),uWind.xy),dot(normalize(m[2].xz),uWind.xy));
      float spin=(sin(uTime*(.5+.2*fract(seed))+seed)*.5+sin(uTime*1.3+seed*2.)*.16)*(own.x<0.?1.5:.34)*calm;
      float swing=blow.x*(.26+.09*sin(uTime*1.15+seed*1.7));
      vec3 p=vec3(position.x*uSize.x,-t*uSize.y,0.);
      p.z+=sin(t*3.2-uTime*1.9+seed)*.055*t*uSize.y*calm+.05*uSize.x*sin(position.x*3.1)*t;
      float a=spin*t;
      p.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*p.xz;
      // The cord holds the top edge; neighbouring wishes catch the same gust.
      vec2 bend=wind*swing*t*calm;
      if(own.x>=0.)bend.x*=.42;
      p.xz+=bend*t*uSize.y;
      p.y*=sqrt(max(.1,1.-dot(bend,bend)));
      p*=1.+.07*chosen*t;
      vec4 w=m*vec4(p,1.);
      vWorld=w.xyz;vUv=vec2(position.x+.5,1.-t);vOwn=own;vChosen=chosen;
      vN=mat3(m)*normalize(vec3(sin(a)*-1.,.12*cos(t*3.2-uTime*1.9+seed),cos(a)));
      gl_Position=projectionMatrix*viewMatrix*w;
    }`;
  const mesh = new T.InstancedMesh(g, new T.ShaderMaterial({
    uniforms, side: T.DoubleSide, vertexShader: vertex, fragmentShader: `
      ${common}${shadowed}${lamps}
      uniform sampler2D uNames;
      uniform float uCount;
      varying vec2 vUv;
      varying vec3 vN,vWorld;
      varying vec4 vOwn;
      varying float vChosen;
      void main(){
        vec3 n=normalize(vN),to=normalize(cameraPosition-vWorld);
        vec3 c=vOwn.yzw*(.8+.4*texture2D(uNoise,vUv*vec2(.3,1.3)+vOwn.y).g);
        bool front=dot(n,to)>0.;
        if(!front)n=-n;
        if(vOwn.x>-.5){
          vec2 q=vec2((vOwn.x+(front?vUv.x:1.-vUv.x))/uCount,vUv.y);
          vec3 ink=texture2D(uNames,q).rgb;
          ink*=ink;
          c=front?ink:mix(vOwn.yzw,ink,.35);
        }
        float shade=shadowAt(vWorld+n*.04,2.),through=pow(sat(dot(-to,uSunDir)*.5+.5),2.);
        vec3 col=c*(uSunColor*shade*(sat(dot(n,uSunDir))*.7+.16+through*.5)+mix(uGroundAmb,uSkyAmb,.72)*1.2+lampLight(vWorld,n));
        col+=c*vec3(1.05,.72,.4)*vChosen*.75;
        gl_FragColor=vec4(air(col,vWorld),1.);
      }` }), n);
  const low = new T.InstancedMesh(g, new T.ShaderMaterial({ uniforms, side: T.DoubleSide, vertexShader: vertex, fragmentShader: "void main(){gl_FragColor=vec4(1.);}" }), n);
  strips.forEach((s, i) => { mesh.setMatrixAt(i, s.at); low.setMatrixAt(i, s.at); });
  mesh.frustumCulled = low.frustumCulled = false;
  return { mesh, low, map, chosen: uniforms.uChosen.value };
}

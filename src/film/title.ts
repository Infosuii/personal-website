import face from "@fontsource/cinzel-decorative/files/cinzel-decorative-latin-700-normal.woff2?url";
import * as T from "three";
import { clamp, flat, fullscreen, shared, smooth } from "../island/globals";

/** What stands in the picture: the name, and what kind of thing it is. */
export type Name = { text: string; kind: string };

/** Everything is measured in ems of the name, from the middle of the lettering upwards. */
const high = 2.78, base = .14, rule = -.36, edge = .6;
const count = 900;

const timing = `
uniform sampler2D uNoise;
uniform vec2 uEms;
#define RULE ${rule.toFixed(2)}
/** When a spot catches fire: along the name from left to right, then outwards from the middle of the line under it. */
float born(vec2 p,float n){
  float name=(p.x/uEms.x+.5)*.95+n*1.15+.15,line=.95+abs(p.x)*.34+n*.25,kind=1.55+abs(p.x)*.3+n*.4;
  return mix(mix(kind,line,smoothstep(RULE-.24,RULE-.16,p.y)),name,smoothstep(RULE+.16,RULE+.3,p.y));
}
/** When it burns away again. */
float lost(vec2 p,float n){return mix(.12+n*.5,(p.x/uEms.x+.5)*.5+n*1.3+.45,smoothstep(RULE+.16,RULE+.3,p.y));}
float ragged(vec2 p){return texture2D(uNoise,p*.42).r*.6+texture2D(uNoise,p*1.3+.3).r*.4-.5;}
/** Embers from white hot to dull red. */
vec3 fire(float h){return mix(vec3(.93,.2,.035),mix(vec3(1.,.53,.14),vec3(1.,.95,.78),smoothstep(.45,1.,h)),smoothstep(0.,.5,h));}
`;

const lettering = `
precision highp float;
varying vec2 vUv;
uniform sampler2D uLines,uDist;
uniform vec4 uBox;
uniform vec2 uStep;
uniform vec3 uMist;
uniform float uT,uOut,uOn,uInk;
${timing}
const vec3 ink=vec3(.094,.102,.094),paper=vec3(.952,.936,.89);
void main(){
  vec2 b=(vUv-uBox.xy)/uBox.zw;
  // Dusk gathers behind the name, so that it can be read over any picture.
  float veil=smoothstep(1.,.0,length(b*vec2(1.25,1.12)))*smoothstep(0.,1.2,uT)*(1.-smoothstep(.1,1.5,uOut));
  vec4 o=vec4(mix(uMist*.55,paper,uInk),1.)*veil*mix(.5,.62,uInk);
  if(max(abs(b.x),abs(b.y))<.5){
    vec2 p=b*uEms,uv=vec2(b.x+.5,.5-b.y);
    vec2 rim=smoothstep(vec2(.5),vec2(.4),abs(b));
    // The letters catch and go with a ragged edge. The light around them follows more softly.
    float age=uT-born(p,ragged(p)),left=uOut-lost(p,ragged(p+.9)),even=(texture2D(uNoise,p*.42,4.).r-.5)*.8,odd=(texture2D(uNoise,(p+.9)*.42,4.).r-.5)*.8,warm=uT-born(p,even),cool=uOut-lost(p,odd);
    float d=texture2D(uDist,uv).r,off=max(-d,0.);
    vec3 l=texture2D(uLines,uv).rgb;
    float cover=max(l.r,max(l.g,l.b)),name=l.r/max(cover,.001),fade=mix(2.6,1.65,name);
    float there=mix(smoothstep(0.,.07,age),smoothstep(0.,.45,age),uInk)*(1.-smoothstep(-.03,mix(.08,.4,uInk),left));
    float heat=max(step(0.,age)*exp(-age*fade),exp(-max(-left,0.)*5.));
    float light=max(smoothstep(-.3,.25,warm)*exp(-max(warm,0.)*fade),exp(-max(-cool,0.)*5.)*(1.-smoothstep(-.1,.6,cool)))*(1.-uInk);
    float stay=smoothstep(-.3,.9,warm)*(1.-smoothstep(-.3,.6,cool))*rim.x*rim.y;

    float shade=(exp(-off*off*30.)*.36+exp(-off*4.5)*.22)*stay*mix(1.,.7,uInk);
    o=mix(o,vec4(mix(uMist*.28,paper,uInk),1.),shade);

    // Cut like a chisel would, and gilded: one side of every stroke takes the light.
    vec2 g=vec2(texture2D(uDist,uv+vec2(uStep.x,0.)).r-texture2D(uDist,uv-vec2(uStep.x,0.)).r,texture2D(uDist,uv-vec2(0.,uStep.y)).r-texture2D(uDist,uv+vec2(0.,uStep.y)).r)/(2.*uStep*uEms);
    vec3 n=normalize(vec3(-g*.95,1.));
    float lit=dot(n,normalize(vec3(-.5,.78,.62))),grain=texture2D(uNoise,p*7.3).r;
    vec3 gold=mix(vec3(.76,.53,.22),vec3(1.,.97,.86),smoothstep(-.05,.8,lit))*mix(.87,1.05,smoothstep(.1,.85,p.y))*(.97+.06*grain);
    float along=(p.x*.95+p.y*.32)/uEms.x+.5,beam=exp(-pow((along-mix(-.25,1.3,smoothstep(2.,3.7,uT)))/.05,2.));
    gold+=beam*vec3(1.,.86,.6)*(.12+.6*max(lit,0.));
    vec3 c=mix(vec3(1.,.95,.865),gold,name);
    c=mix(c,fire(heat),smoothstep(.05,.6,heat));
    c=mix(c,ink*(.8+.4*grain),uInk);
    o=mix(o,vec4(c,1.),cover*there);

    float flick=.8+.4*texture2D(uNoise,p*.6+vec2(uT*.11,-uT*.31)).r;
    float glow=((exp(-off*30.)*.62*mix(1.,there,.6)+exp(-off*9.)*.34)*light*flick+exp(-off*16.)*.07*stay)*rim.x*rim.y*(1.-uInk);
    o.rgb+=glow*mix(vec3(1.,.36,.08),vec3(1.,.62,.26),light);
  }
  gl_FragColor=o*uOn;
}`;

const sparks = {
  vertex: `
attribute vec4 aSeed;
uniform vec4 uBox;
uniform float uT,uOut,uSize;
varying vec4 vFire;
varying vec2 vWay;
${timing}
vec2 path(vec2 from,float age,float late){
  float a=aSeed.w*6.2832;
  vec2 v=vec2(cos(a),sin(a))*mix(.12,.85,aSeed.y*aSeed.y)+vec2(.05,.2),wind=vec2(.5,.26)*mix(.55,1.25,late);
  vec2 p=from+v*(1.-exp(-age*2.4))/2.4+wind*(age-(1.-exp(-age*1.3))/1.3);
  return p+vec2(sin(p.y*5.2+age*2.3+aSeed.x*6.),cos(p.x*4.1+age*1.9+aSeed.z*6.))*.055*age;
}
void main(){
  float late=step(.4,aSeed.x),start=late>.5?lost(position.xy,ragged(position.xy+.9))+(aSeed.y-.35)*.3:born(position.xy,ragged(position.xy))+aSeed.y*.7;
  float age=(late>.5?uOut:uT)-start,life=mix(.7,1.9,aSeed.z*aSeed.z);
  gl_PointSize=0.;gl_Position=vec4(2.,2.,0.,1.);
  if(age<0.||age>life)return;
  vec2 p=path(position.xy,age,late),q=path(position.xy,age+.03,late)-p;
  float t=age/life;
  vWay=length(q)>1e-5?normalize(q):vec2(1.,0.);
  vFire=vec4(fire(1.-t*1.05),smoothstep(0.,.06,age)*(1.-t*t)*(.62+.38*sin(age*mix(9.,24.,aSeed.w)+aSeed.y*40.)));
  gl_Position=vec4((uBox.xy+p/uEms*uBox.zw)*2.-1.,0.,1.);
  gl_PointSize=uSize*mix(1.3,4.4,pow(aSeed.z,3.))*(1.-.45*t)*6.;
}`,
  fragment: `
precision highp float;
uniform float uOn,uInk;
varying vec4 vFire;
varying vec2 vWay;
void main(){
  vec2 q=vec2(gl_PointCoord.x-.5,.5-gl_PointCoord.y),k=vec2(dot(q,vWay),dot(q,vec2(-vWay.y,vWay.x)));
  float core=exp(-(k.x*k.x*34.+k.y*k.y*230.)),halo=exp(-dot(q,q)*30.)*.2;
  gl_FragColor=mix(vec4(vFire.rgb*(core*1.25+halo),0.),vec4(.094,.102,.094,1.)*core*.85,uInk)*vFire.a*uOn;
}`,
};

/** Squared distances to the nearest zero along every row and column (Felzenszwalb and Huttenlocher). */
function spread(field: Float32Array, w: number, h: number) {
  const most = Math.max(w, h), f = new Float32Array(most), at = new Uint16Array(most), z = new Float32Array(most + 1);
  const line = (from: number, step: number, n: number) => {
    for (let q = 0; q < n; q++) f[q] = field[from + q * step];
    at[0] = 0; z[0] = -Infinity; z[1] = Infinity;
    for (let q = 1, k = 0; q < n; q++) {
      let s: number;
      do s = (f[q] - f[at[k]] + q * q - at[k] * at[k]) / (2 * (q - at[k])); while (s <= z[k] && --k >= 0);
      at[++k] = q; z[k] = s; z[k + 1] = Infinity;
    }
    for (let q = 0, k = 0; q < n; q++) { while (z[k + 1] < q) k++; field[from + q * step] = f[at[k]] + (q - at[k]) ** 2; }
  };
  for (let x = 0; x < w; x++) line(x, w, h);
  for (let y = 0; y < h; y++) line(y * w, 1, w);
}

/** Blurs every row over five points and turns the field on its side, so that a second go does the columns. */
function soften(from: Float32Array, to: Float32Array, w: number, h: number) {
  for (let y = 0; y < h; y++) {
    const at = (x: number) => from[y * w + Math.min(w - 1, Math.max(0, x))];
    let sum = at(-2) + at(-1) + at(0) + at(1) + at(2);
    for (let x = 0; x < w; x++) { to[x * h + y] = sum / 5; sum += at(x + 3) - at(x - 2); }
  }
}

const idle = () => new Promise<void>(done => "requestIdleCallback" in window ? requestIdleCallback(() => done(), { timeout: 400 }) : setTimeout(done, 30));

/** The name of a place, burnt large into the picture as a flight enters it. It cools to gold, and goes up in embers before the camera lands. */
export class Title {
  private readonly scene = new T.Scene();
  private readonly points = new T.BufferGeometry();
  private readonly uniforms = {
    uLines: { value: null as T.Texture | null }, uDist: { value: null as T.Texture | null }, uNoise: shared.uNoise, uMist: { value: new T.Vector3() },
    uBox: { value: new T.Vector4() }, uEms: { value: new T.Vector2(1, 1) }, uStep: { value: new T.Vector2() }, uSize: { value: 1 },
    uT: { value: 0 }, uOut: { value: -9 }, uOn: { value: 0 }, uInk: { value: 0 },
  };
  private readonly box = new T.Vector4();
  private written = "";

  constructor(private readonly renderer: T.WebGLRenderer) {
    const shared = { uniforms: this.uniforms, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor } as const;
    const sheet = new T.Mesh(fullscreen, new T.ShaderMaterial({ ...shared, vertexShader: "varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: lettering }));
    this.points.setAttribute("position", new T.BufferAttribute(new Float32Array(count * 3), 3));
    this.points.setAttribute("aSeed", new T.BufferAttribute(Float32Array.from({ length: count * 4 }, Math.random), 4));
    const embers = new T.Points(this.points, new T.ShaderMaterial({ ...shared, vertexShader: sparks.vertex, fragmentShader: sparks.fragment }));
    embers.renderOrder = 1;
    for (const o of [sheet, embers]) { o.frustumCulled = false; this.scene.add(o); }
    renderer.compile(this.scene, flat);
  }

  /** Letters a name ahead of time, a step at a time, so that neither the page nor a flight has to wait for it. */
  async write({ text, kind }: Name, mist: readonly number[]) {
    const { x: W, y: H } = this.renderer.getDrawingBufferSize(new T.Vector2()), key = `${text} ${W} ${H}`;
    if (key === this.written) return;
    this.written = key;
    await Promise.all([new FontFace("Cinzel Decorative", `url(${face})`, { weight: "700" }).load().then(f => document.fonts.add(f)), document.fonts.load('600 40px "Cormorant Garamond Variable"')]);
    await idle();
    if (this.written !== key) return;

    const sheet = document.createElement("canvas"), g = sheet.getContext("2d")!, name = (px: number) => `700 ${px}px "Cinzel Decorative"`, loose = .035;
    g.font = name(100);
    const starts = [...text].map((c, i) => (g.measureText(text.slice(0, i + 1)).width - g.measureText(c).width) / 100 + i * loose), long = g.measureText(text).width / 100 + (text.length - 1) * loose;
    const em = Math.min(W * .84 / long, H * .3), wide = long + edge * 2, w = sheet.width = Math.round(wide * em), h = sheet.height = Math.round(high * em);
    const x = (e: number) => (e + wide / 2) * em, y = (e: number) => (high / 2 - e) * em;
    g.fillRect(0, 0, w, h);
    g.globalCompositeOperation = "lighter";
    g.font = name(em);
    g.fillStyle = "#f00";
    [...text].forEach((c, i) => g.fillText(c, (edge + starts[i]) * em, y(base)));
    g.font = `600 ${em * Math.min(.2, .24 * W * .84 / (long * em) || 1)}px "Cormorant Garamond Variable"`;
    g.fillStyle = "#00f";
    g.textAlign = "center";
    g.fillText(kind, x(0), y(rule - .5));

    // A line that runs out on either side of a cut stone, with a curl springing off it.
    g.fillStyle = g.strokeStyle = "#0f0";
    g.lineCap = "round";
    const reach = Math.min(2.5, long * .4);
    for (const s of [-1, 1]) {
      const X = (e: number) => x(e * s), Y = (e: number) => y(rule + e), stone = (at: number, r: number) => { g.beginPath(); g.moveTo(X(at - r), Y(0)); g.lineTo(X(at), Y(r)); g.lineTo(X(at + r), Y(0)); g.lineTo(X(at), Y(-r)); g.fill(); };
      g.beginPath(); g.moveTo(X(.17), Y(.009)); g.lineTo(X(reach), Y(.001)); g.lineTo(X(reach), Y(-.001)); g.lineTo(X(.17), Y(-.009)); g.fill();
      g.lineWidth = em * .015;
      for (const [from, up, size] of [[.2, 1, 1], [.56, -1, .72]] as const) {
        const cx = (e: number) => X(from + e * size), cy = (e: number) => Y(e * up * size);
        g.beginPath(); g.moveTo(cx(0), cy(0)); g.bezierCurveTo(cx(.16), cy(.005), cx(.3), cy(.02), cx(.31), cy(.085)); g.bezierCurveTo(cx(.315), cy(.145), cx(.225), cy(.155), cx(.215), cy(.1)); g.bezierCurveTo(cx(.21), cy(.065), cx(.255), cy(.055), cx(.262), cy(.085)); g.stroke();
      }
      stone(1.1, .034);
      stone(reach, .016);
    }
    g.lineWidth = em * .013;
    g.lineJoin = "miter";
    for (const r of [.062, .112]) { g.beginPath(); g.moveTo(x(-r), y(rule)); g.lineTo(x(0), y(rule + r)); g.lineTo(x(r), y(rule)); g.lineTo(x(0), y(rule - r)); g.closePath(); if (r < .1) g.fill(); else g.stroke(); }
    await idle();

    // How far every point is from the edge of a stroke, worked out at half the size.
    const half = document.createElement("canvas"), hw = half.width = Math.ceil(w / 2), hh = half.height = Math.ceil(h / 2), hg = half.getContext("2d", { willReadFrequently: true })!;
    hg.drawImage(sheet, 0, 0, hw, hh);
    const px = hg.getImageData(0, 0, hw, hh).data, out = new Float32Array(hw * hh), into = new Float32Array(hw * hh);
    for (let i = 0; i < out.length; i++) {
      const c = Math.max(px[i * 4], px[i * 4 + 1], px[i * 4 + 2]) / 255, e = .5 - c;
      out[i] = c >= 1 ? 0 : c <= 0 ? 1e9 : Math.max(0, e) ** 2;
      into[i] = c <= 0 ? 0 : c >= 1 ? 1e9 : Math.max(0, -e) ** 2;
    }
    await idle();
    spread(out, hw, hh);
    await idle();
    spread(into, hw, hh);
    await idle();
    // Not while the last one is still in the picture.
    while (this.uniforms.uOn.value > 0) await new Promise(done => setTimeout(done, 200));
    if (this.written !== key) return;
    const near = new Uint16Array(hw * hh), rims: number[] = [], one = 2 / em;
    for (let i = 0; i < out.length; i++) out[i] = (Math.sqrt(into[i]) - Math.sqrt(out[i])) * one;
    // Smoothed, so that the gold has no ripples in it.
    for (let twice = 0; twice < 2; twice++) { soften(out, into, hw, hh); soften(into, out, hh, hw); }
    for (let i = 0; i < near.length; i++) {
      const v = out[i];
      near[i] = T.DataUtils.toHalfFloat(v);
      if (v > -.01 && v < .03 && px[i * 4 + 2] < 9 && i % 3 === 0) rims.push(i);
    }

    const u = this.uniforms, lines = new T.CanvasTexture(sheet), dist = new T.DataTexture(near, hw, hh, T.RedFormat, T.HalfFloatType);
    lines.flipY = false;
    lines.generateMipmaps = false;
    for (const t of [lines, dist]) { t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; this.renderer.initTexture(t); }
    u.uLines.value?.dispose();
    u.uDist.value?.dispose();
    u.uLines.value = lines;
    u.uDist.value = dist;
    u.uEms.value.set(wide, high);
    u.uStep.value.set(1.5 / hw, 1.5 / hh);
    u.uMist.value.set(mist[0], mist[1], mist[2]);
    u.uSize.value = Math.max(1, H / 1000);
    this.box.set(.5, 1 - (.405 + (.49 * em) / H), w / W, h / H);
    const births = this.points.getAttribute("position") as T.BufferAttribute;
    for (let i = 0; i < count; i++) { const r = rims[Math.floor(Math.random() * rims.length)] ?? 0; births.setXYZ(i, ((r % hw + .5) / hw - .5) * wide, (.5 - (Math.floor(r / hw) + .5) / hh) * high, 0); }
    births.needsUpdate = true;
  }

  /** Draws over the picture. `now` is how long ago the name began to show and how long ago it began to leave, or nothing when the flight is off. */
  draw(dt: number, now: [t: number, out: number] | undefined, ink: boolean) {
    const u = this.uniforms;
    if (now && !u.uLines.value) return;
    if (now) {
      // The film's clock moves in steps, so this one runs by itself and is drawn towards it.
      const [t, out] = now, next = u.uT.value + dt, own = Math.abs(t - next) > .2 ? t : next + (t - next) * .1;
      u.uT.value = own;
      u.uOut.value = out + own - t;
      u.uOn.value = 1;
    } else {
      if (u.uOn.value <= 0) return;
      u.uT.value += dt;
      u.uOut.value += dt;
      u.uOn.value = Math.max(0, u.uOn.value - dt / .3);
    }
    if (u.uOut.value > 3.4) return;
    u.uInk.value = ink ? 1 : 0;
    // It comes slowly closer all the while.
    const near = .985 + .03 * smooth(0, 7, clamp(u.uT.value, 0, 7));
    u.uBox.value.set(this.box.x, this.box.y, this.box.z * near, this.box.w * near);
    this.renderer.setRenderTarget(null);
    this.renderer.render(this.scene, flat);
  }

  dispose() {
    this.uniforms.uLines.value?.dispose();
    this.uniforms.uDist.value?.dispose();
    this.points.dispose();
    for (const o of this.scene.children) ((o as T.Mesh).material as T.Material).dispose();
  }
}

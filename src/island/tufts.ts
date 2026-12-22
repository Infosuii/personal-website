import * as T from "three";
import { common, lamps, shadowedVertex } from "./glsl";
import { shared } from "./globals";
import { leafKinds } from "./foliage";
import type { Site } from "./places";

const kinds = {
  /** Stands in the shallows. A few stems in each clump carry a brown head. */
  reed: { blades: 18, rows: 6, tall: 1.75, wide: .016, spread: .42, lean: .2, give: .5, frond: false },
  /** A ring of fronds that arch out over the forest floor. */
  fern: { blades: 13, rows: 7, tall: 1.15, wide: .2, spread: .05, lean: .8, give: .2, frond: true },
};

/** Clumps set by hand where the meadow can't grow. They bend on the same springs as the grass. */
export function tufts(site: Site, kind: keyof typeof kinds, spots: [x: number, z: number, size: number][], tip: string, root: string) {
  const k = kinds[kind], g = new T.InstancedBufferGeometry(), position: number[] = [], index: number[] = [];
  for (let b = 0; b < k.blades; b++) for (let i = 0; i <= k.rows; i++) {
    const n = position.length / 3;
    position.push(-1, i / k.rows, b, 1, i / k.rows, b);
    if (i) index.push(n - 2, n - 1, n, n - 1, n + 1, n);
  }
  g.setAttribute("position", new T.Float32BufferAttribute(position, 3));
  g.setIndex(index);
  const at = new Float32Array(spots.length * 4), box = new T.Box3(), p = new T.Vector3();
  spots.forEach(([x, z, size], i) => { p.copy(site.point(x, Math.max(-.7, site.y(x, z)) - .04, z)); at.set([p.x, p.y, p.z, size], i * 4); box.expandByPoint(p); });
  g.setAttribute("at", new T.InstancedBufferAttribute(at, 4));
  g.instanceCount = spots.length;
  g.boundingSphere = box.expandByScalar(3).getBoundingSphere(new T.Sphere());
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms: { ...shared, uLeaves: { value: site.sheets.leaves.texture }, uTipTint: { value: new T.Color(tip) }, uRootTint: { value: new T.Color(root) } },
    side: T.DoubleSide, alphaToCoverage: k.frond,
    vertexShader: `
      ${common}${shadowedVertex}${lamps}
      attribute vec4 at;
      uniform vec3 uTipTint,uRootTint;
      varying vec3 vLit;
      varying vec4 vHaze;
      varying vec2 vTex;
      void main(){
        vec3 h=hash32(at.xz*7.3+position.z*3.17),q=hash32(at.zx*5.1+position.z*1.7+9.);
        float t=position.y,turn=(position.z+h.x*.8)/${k.blades}.*6.2832*${k.frond ? "1." : "2.4"}+at.x;
        vec2 out_=vec2(cos(turn),sin(turn));
        vec3 origin=at.xyz+vec3(out_.x,0.,out_.y)*${k.spread}*at.w*sqrt(h.y);
        float ht=at.w*${k.tall}*(.62+.5*h.z);
        vec4 s=swung(uSway,origin.xz);
        float gust=length(s.xy);
        vec2 lean=out_*(${k.lean}*(.55+.7*q.x))+s.xy*${k.give}*(.8+.5*q.y)+vec2(-out_.y,out_.x)*sin(uTime*(3.+4.*q.z)+q.x*30.)*(.014+.04*gust);
        float d=dot(lean,lean);
        lean*=inversesqrt(1.+d*.9);
        float rise=sqrt(max(.04,1.-dot(lean,lean)));
        vec3 top=vec3(lean.x,rise${k.frond ? "*.62" : ""},lean.y)*ht,mid=vec3(lean.x*.3,.6+.16*rise,lean.y*.3)*ht;
        vec3 local=2.*(1.-t)*t*mid+t*t*top,along=normalize(2.*(1.-t)*mid+2.*t*(top-mid)+vec3(0.,1e-4,0.));
        vec3 eye=normalize(cameraPosition-origin-local),flat_=normalize(cross(along,vec3(out_.x,.001,out_.y)+vec3(0.,.4,0.)));
        vec3 facing=normalize(cross(along,eye)+flat_*.02);
        float dist=distance(origin,cameraPosition);
        ${k.frond ? `
        vec3 across=flat_;
        float wide=ht*${k.wide};
        vTex=vec2((floor(q.z*3.99)+.5+position.x*.225)*.25,mix(.02,.985,t));
        float head=0.;` : `
        vec3 across=facing;
        float head=step(.82,q.z)*smoothstep(.76,.79,t)*(1.-smoothstep(.93,.96,t));
        float wide=${k.wide}*at.w*(1.-t*t*.94)*(1.+dist*.045)*mix(1.,.5,step(.82,q.z))+.034*head*at.w;
        vTex=vec2(0.);`}
        local+=across*position.x*wide;
        vec3 world=origin+local,n=normalize(cross(across,along));
        if(n.y<0.)n=-n;
        n=normalize(mix(n,vec3(0.,1.,0.),.35));
        float shade=shadowVertex(origin+vec3(0.,ht*.5,0.));
        vec3 to=normalize(cameraPosition-world);
        float back=pow(sat(dot(-to,uSunDir)*.5+.5),4.),ao=mix(.16,1.,pow(t,.8));
        vec3 tint=mix(uRootTint,uTipTint*(.7+.6*q.y),pow(t,1.2));
        tint=mix(tint,vec3(.085,.038,.016),head);
        vec3 c=tint*(uSunColor*shade*(sat(dot(n,uSunDir))*.7+.2+back*(1.-head)*1.1)*mix(.35,1.,t)+mix(uGroundAmb,uSkyAmb,.4+.5*n.y)*ao+lampLight(world,n)*mix(.35,1.,t)*1.1);
        // Rain and dew leave a cold shine along the top of the arch.
        c+=uSkyAmb*tint*pow(1.-sat(abs(dot(n,to))),3.)*1.4*ao;
        vLit=c;
        vHaze=vec4(airTint(-to),airDepth(world));
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
      }`,
    fragmentShader: `
      uniform sampler2DArray uLeaves;
      varying vec3 vLit;
      varying vec4 vHaze;
      varying vec2 vTex;
      void main(){
        ${k.frond ? `vec4 t=texture(uLeaves,vec3(vTex,${leafKinds.indexOf("fern")}.),-.5);
        if(t.a<.34)discard;
        vec3 tint=t.rgb/t.a;
        gl_FragColor=vec4(mix(vLit*tint*tint*1.15,vHaze.rgb,vHaze.a),smoothstep(.34,.6,t.a));` : "gl_FragColor=vec4(mix(vLit,vHaze.rgb,vHaze.a),1.);"}
      }`,
  }));
  site.own(mesh);
  return mesh;
}

import * as T from "three";
import { common } from "./glsl";
import { fullscreen, shared } from "./globals";

export const skyUniforms = {
  uCloud: { value: new T.Vector4(.5, .25, .8, 0) }, // cover, softness, amount, drift
  uCloudLit: { value: new T.Color() },
  uCloudDark: { value: new T.Color() },
  uDisc: { value: new T.Vector4(.03, .004, 6, .3) }, // angular radius, edge, strength, halo
  uDiscColor: { value: new T.Color() },
};

/** Drawn last among the opaque layers, only where nothing else covered the screen. */
export function sky() {
  const mesh = new T.Mesh(fullscreen, new T.ShaderMaterial({
    uniforms: { ...shared, ...skyUniforms }, depthWrite: false, depthFunc: T.LessEqualDepth,
    vertexShader: `
      varying vec3 ray;
      void main(){
        // The mirror has an oblique clip plane. Its far corners can cross
        // infinity; reconstruct a direction without dividing by their w.
        vec2 lens=vec2(projectionMatrix[0].x,projectionMatrix[1].y);
        ray=vec3((position.xy+projectionMatrix[2].xy)/lens,-1.)*mat3(viewMatrix);
        gl_Position=vec4(position.xy,1.,1.);
      }`,
    fragmentShader: `
      ${common}
      uniform vec4 uCloud,uDisc;
      uniform vec3 uCloudLit,uCloudDark,uDiscColor;
      varying vec3 ray;
      float cover(vec2 p){
        float a=texture2D(uNoise,p*.11).r,b=texture2D(uNoise,p*.31+vec2(.4,.1)).r,c=texture2D(uNoise,p*1.07+.7).g;
        return a*.62+b*.28+c*.14;
      }
      void main(){
        vec3 d=normalize(ray);
        vec3 c=skyBase(d);
        float s=dot(d,uSunDir),angle=acos(clamp(s,-1.,1.));
        float night=uSkyShape.w;
        if(night>.01&&d.y>0.){
          vec2 q=d.xz/(d.y+.55)*92.;
          vec2 id=floor(q);
          vec3 h=hash32(id);
          float star=smoothstep(.11*h.z+.02,0.,length(fract(q)-.2-.6*h.xy))*step(.72,h.x)*(.35+.65*h.y);
          float band=exp(-sq(dot(d,normalize(vec3(.62,-.18,.55)))*3.1));
          float dust=texture2D(uNoise,d.xz/(d.y+.6)*.5).r*texture2D(uNoise,d.xz/(d.y+.6)*1.7+.3).r;
          float tw=.7+.3*sin(uTime*2.+h.y*80.);
          c+=night*smoothstep(.02,.3,d.y)*(star*tw*vec3(.75,.85,1.)*(1.1+1.4*band)+band*dust*vec3(.085,.105,.17)*1.5);
        }
        float glow=exp(-angle*(5.5-3.*uDisc.w));
        c+=uDiscColor*glow*uDisc.w*.24;
        float disc=smoothstep(uDisc.x+uDisc.y,uDisc.x-uDisc.y,angle);
        float veil=1.;
        // Clouds on a flat deck. A second tap towards the sun gives them a lit side.
        float lift=d.y+.09;
        if(lift>.0){
          vec2 p=d.xz/lift*.62+vec2(uCloud.w,uCloud.w*.4);
          vec2 to=normalize(uSunDir.xz+1e-4)*.16;
          float a=cover(p),b=cover(p+to);
          float edge=uCloud.x,soft=uCloud.y;
          float m=smoothstep(edge,edge+soft,a);
          float shade=sat((a-b)*3.4+.5);
          float thin=1.-smoothstep(edge+soft*.3,edge+soft*1.3,a);
          vec3 lit=mix(uCloudDark,uCloudLit,sat(shade*.75+thin*.5*pow(sat(s*.5+.5),3.)));
          lit+=uCloudLit*pow(sat(s),14.)*thin*1.1;
          float fade=smoothstep(.0,.2,d.y)*uCloud.z;
          c=mix(c,lit,m*fade);
          veil=1.-m*fade*.88;
        }
        c=mix(c,uDiscColor*uDisc.z,disc*veil*step(.001,uDisc.z));
        // The horizon dissolves into the same air as everything else.
        c=mix(c,airTint(d),smoothstep(.1,-.01,d.y)*.85);
        gl_FragColor=vec4(c,1.);
      }`,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = 900;
  return mesh;
}

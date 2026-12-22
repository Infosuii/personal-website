import * as T from "three";
import { common, lamps, shadowed } from "./glsl";
import { shared } from "./globals";

/** The sea, the river and every pond share one level, so one mirror serves them all. */
export function water(renderer: T.WebGLRenderer) {
  const target = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, generateMipmaps: false });
  const uniforms = {
    ...shared, uMirror: { value: target.texture }, uMirrorMatrix: { value: new T.Matrix4() }, uMirrored: { value: 0 },
    uShallow: { value: new T.Color("#5f8078") }, uDeep: { value: new T.Color("#123038") }, uCalm: { value: .5 },
    uRings: { value: Array.from({ length: 6 }, () => new T.Vector4(0, 0, 99, 0)) },
  };
  const position: number[] = [], index: number[] = [];
  const around = 72, out = 24;
  for (let j = 0; j <= out; j++) for (let i = 0; i <= around; i++) {
    const r = 3400 * (j / out) ** 3.2, a = i / around * Math.PI * 2;
    position.push(Math.cos(a) * r, 0, Math.sin(a) * r);
    if (i && j) {
      const b = j * (around + 1) + i, t = b - around - 1;
      index.push(t - 1, b, t, b, t - 1, b - 1);
    }
  }
  const geometry = new T.BufferGeometry().setAttribute("position", new T.Float32BufferAttribute(position, 3)).setIndex(index);
  const mesh = new T.Mesh(geometry, new T.ShaderMaterial({
    uniforms, side: T.DoubleSide,
    vertexShader: `
      varying vec3 vWorld;
      void main(){
        vWorld=vec3(position.x+modelMatrix[3].x,0.,position.z+modelMatrix[3].z);
        gl_Position=projectionMatrix*viewMatrix*vec4(vWorld,1.);
      }`,
    fragmentShader: `
      ${common}${shadowed}${lamps}
      uniform sampler2D uMirror;
      uniform mat4 uMirrorMatrix;
      uniform float uMirrored,uCalm;
      uniform vec3 uShallow,uDeep;
      uniform vec4 uRings[6];
      varying vec3 vWorld;
      void main(){
        vec2 p=vWorld.xz;
        vec3 ray=vWorld-cameraPosition;
        float dist=length(ray);
        vec3 eye=-ray/dist;
        vec2 inside=step(abs(p),vec2(uWorld*.5-2.));
        float bed=inside.x*inside.y>.5?landAt(p).x:-11.;
        if(bed>.55)discard;
        float depth=max(0.,-bed);
        vec2 drift=uWindOffset*.14;
        vec4 a=texture2D(uNoise,p*.021+drift*.006),b=texture2D(uNoise,p*.093-drift*.013+.3),c=texture2D(uNoise,p*.31+drift*.05);
        // Long swells first, then ripples that only stand up where a gust is touching down.
        float ruffle=windAt(p).x;
        vec2 slope=(a.rg-.5)*.34,warp=(a.rg-.5)*5.;
        for(int i=0;i<6;i++){
          float k=float(i),q=.55*pow(1.62,k),turn=1.9*sin(k*2.4+.6);
          vec2 dir=mat2(cos(turn),sin(turn),-sin(turn),cos(turn))*uWind.xy;
          float phase=dot(p+warp,dir)*q-uTime*sqrt(9.8*q)*.52+k*1.7,thin=exp(-dist*q*.011);
          slope+=dir*cos(phase)*exp(sin(phase)-1.)*(.17+.05*k)*thin*mix(.55,1.6,sat(ruffle*(.35+.18*k)));
        }
        slope+=(b.rg-.5)*.32+(c.rg-.5)*.55*exp(-dist*.03)*(.3+ruffle);
        slope*=mix(.42,.1,uCalm)*(.5+.75*ruffle)*mix(.35,1.,smoothstep(0.,.8,depth));
        for(int i=0;i<6;i++){
          vec4 r=uRings[i];
          if(r.w<=0.)continue;
          vec2 v=p-r.xy;
          float d=length(v),e=d-r.z*2.1;
          slope+=v/max(d,.05)*sin(e*9.)*exp(-e*e*2.2)*r.w*exp(-r.z*.9)*.32;
        }
        slope/=1.+dist*.006;
        vec3 n=normalize(vec3(-slope.x,1.,-slope.y));
        vec3 bounce=reflect(-eye,n);
        bounce.y=abs(bounce.y);
        vec3 sky=mix(skyBase(bounce),airTint(bounce),.3*exp(-bounce.y*6.));
        vec3 mirror=sky;
        if(uMirrored>0.){
          vec4 q=uMirrorMatrix*vec4(p.x,0.,p.y,1.);
          vec2 uv=q.xy/q.w+slope*vec2(.32,.9)*min(1.,dist*.05);
          vec2 edge=smoothstep(vec2(0.),vec2(.045),min(uv,1.-uv));
          mirror=mix(sky,min(texture2D(uMirror,clamp(uv,.001,.999)).rgb,vec3(12.)),edge.x*edge.y*uMirrored);
        }
        float facing=sat(dot(eye,n));
        float fresnel=.03+.97*pow(1.-facing,4.2);
        vec3 light=uSunColor*(.18+.5*sat(uSunDir.y*2.))+mix(uGroundAmb,uSkyAmb,.85);
        vec3 body=mix(uShallow,uDeep,1.-exp(-depth*.85))*light*.62;
        // The bed shows through where it is shallow.
        body=mix(vec3(.10,.088,.062)*light,body,smoothstep(0.,.75,depth));
        vec3 color=mix(body+lampLight(vWorld,n)*.1,mirror,sat(fresnel));
        vec3 h=normalize(uSunDir+eye);
        float glint=pow(sat(dot(n,h)),mix(220.,420.,uCalm))*mix(1.,.5,uCalm)*smoothstep(.3,.62,b.r*.5+c.g*.5)*smoothstep(-.02,.06,uSunDir.y);
        color+=uSunColor*glint*(2.4+3.*smoothstep(.8,1.,c.a))*shadowAt(vWorld,1.);
        float foam=smoothstep(.34,.02,depth+.16*(b.r-.5)+.1*sin(uTime*.9+a.r*22.))*smoothstep(.36,.62,c.g+.16*sin(uTime*.7+p.x*.3))*(1.-uCalm*.82);
        color=mix(color,vec3(.82,.86,.86)*light,foam*.7);
        gl_FragColor=vec4(air(color,vWorld),1.);
      }`,
  }));
  mesh.frustumCulled = false;
  mesh.renderOrder = 20;

  const eye = new T.PerspectiveCamera(), at = new T.Vector3(), forward = new T.Vector3(), up = new T.Vector3();
  const plane = new T.Plane(), clip = new T.Vector4(), q = new T.Vector4();
  const bias = new T.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
  return {
    mesh, uniforms,
    resize(w: number, h: number) { target.setSize(Math.max(4, w), Math.max(4, h)); },
    follow(x: number, z: number) { mesh.position.set(Math.round(x), 0, Math.round(z)); mesh.updateMatrixWorld(); },
    /** Look up through the surface from underneath, and keep only what is above it. */
    reflect(scene: T.Scene, camera: T.PerspectiveCamera) {
      at.setFromMatrixPosition(camera.matrixWorld);
      camera.getWorldDirection(forward);
      up.setFromMatrixColumn(camera.matrixWorld, 1);
      eye.position.set(at.x, -at.y, at.z);
      eye.up.set(up.x, -up.y, up.z);
      eye.lookAt(at.x + forward.x, -at.y - forward.y, at.z + forward.z);
      eye.updateMatrixWorld();
      eye.projectionMatrix.copy(camera.projectionMatrix);
      eye.projectionMatrix.elements[8] *= -1; // lens shift, seen in a mirror
      uniforms.uMirrorMatrix.value.copy(bias).multiply(eye.projectionMatrix).multiply(eye.matrixWorldInverse);
      plane.setFromNormalAndCoplanarPoint(up.set(0, 1, 0), at.set(0, -.02, 0)).applyMatrix4(eye.matrixWorldInverse);
      clip.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant);
      const m = eye.projectionMatrix.elements;
      q.set((Math.sign(clip.x) + m[8]) / m[0], (Math.sign(clip.y) + m[9]) / m[5], -1, (1 + m[10]) / m[14]);
      clip.multiplyScalar(2 / clip.dot(q));
      m[2] = clip.x; m[6] = clip.y; m[10] = clip.z + 1; m[14] = clip.w;
      eye.projectionMatrixInverse.copy(eye.projectionMatrix).invert();
      renderer.setRenderTarget(target);
      renderer.clear();
      renderer.render(scene, eye);
      renderer.setRenderTarget(null);
    },
    dispose() { target.dispose(); },
  };
}
export type Water = ReturnType<typeof water>;

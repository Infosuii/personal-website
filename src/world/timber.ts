import * as T from "three";
import { atmosphere, mix, type Air } from "./shared";

export type Point = [number,number,number];

// Batch planks, spars, ropes and fittings into a single draw per moving part.
// Colour is specified in the same ink palette as the printed illustrations.
export class Timber {
  private points: number[] = [];
  private colours: number[] = [];
  private indices: number[] = [];

  face(a:Point, b:Point, c:Point, d:Point, ink:number) {
    const n=this.points.length/3;
    this.points.push(...a,...b,...c,...d);
    for(let i=0;i<4;i++)this.colours.push((ink>>16)/255,((ink>>8)&255)/255,(ink&255)/255);
    this.indices.push(n,n+1,n+2,n+2,n+3,n);
  }

  box([x,y,z]:Point,w:number,h:number,d:number,ink:number) {
    const p=(i:number,j:number,k:number):Point=>[x+i*w*.5,y+j*h*.5,z+k*d*.5];
    for(const s of [-1,1]){
      this.face(p(-1,s,-1),p(1,s,-1),p(1,s,1),p(-1,s,1),ink);
      this.face(p(s,-1,-1),p(s,1,-1),p(s,1,1),p(s,-1,1),ink);
      this.face(p(-1,-1,s),p(1,-1,s),p(1,1,s),p(-1,1,s),ink);
    }
  }

  pole(start:Point,end:Point,r:number,ink:number,tip=r,sides=7) {
    const a=new T.Vector3(...start), b=new T.Vector3(...end);
    const dir=b.clone().sub(a).normalize();
    const u=new T.Vector3(0,1,0);
    if(Math.abs(dir.y)>.99)u.set(1,0,0);
    u.cross(dir).normalize();
    const v=new T.Vector3().crossVectors(dir,u);
    const edge=(p:T.Vector3,k:number,rad:number):Point=>{
      const t=k*2*Math.PI/sides;
      return p.clone().addScaledVector(u,rad*Math.cos(t)).addScaledVector(v,rad*Math.sin(t)).toArray();
    };
    // Adjacent facets can share both rings: lighting comes from screen-space
    // derivatives, so sharing a position does not smooth its edges.
    const first=this.points.length/3;
    const cap=first+2*sides;
    const red=(ink>>16)/255, green=((ink>>8)&255)/255, blue=(ink&255)/255;
    for(let i=0;i<sides;i++){
      this.points.push(...edge(a,i,r),...edge(b,i,tip));
      this.colours.push(red,green,blue,red,green,blue);
      const j=first+2*i, k=first+2*((i+1)%sides);
      this.indices.push(j,j+1,k+1,k+1,k,j);
      if(tip>.035)this.indices.push(cap,j+1,k+1);
    }
    if(tip>.035){
      this.points.push(...end);
      this.colours.push(red,green,blue);
    }
  }

  line(a:Point,b:Point,r:number,ink:number,sag=0){
    const point=(t:number):Point=>[mix(a[0],b[0],t),mix(a[1],b[1],t)-4*t*(1-t)*sag,mix(a[2],b[2],t)];
    const steps=sag?10:1;
    for(let i=0;i<steps;i++)this.pole(point(i/steps),point((i+1)/steps),r,ink,r,4);
  }

  lamp(x:number,y:number,z:number,size:number){
    const at=(t:number):Point=>[x,y+t*size,z];
    for(let i=-3;i<3;i++){
      const radius=(j:number)=>size*(.313-.041*(j/3)**2);
      this.pole(at(i*.13),at((i+1)*.13),radius(i),0xcf361e,radius(i+1),12);
    }
    for(const side of [-1,1]){
      this.pole(at(side*.39),at(side*.468),size*.272,0xab2b17,size*.19,12);
      this.pole(at(side*.468),at(side*.53),size*.20,0x1b1714,size*.20,12);
    }
    for(let i=-3;i<=3;i++){
      const radius=size*(.319-.039*(i/3)**2);
      this.pole(at(i*.108),at(i*.108+.014),radius,0x8c2c1c,radius,12);
    }
    this.pole(at(-.54),at(-.76),size*.019,0x852319,size*.033);
  }

  build(air:Air) {
    const geometry=new T.BufferGeometry();
    geometry.setAttribute("position",new T.Float32BufferAttribute(this.points,3));
    geometry.setAttribute("tint",new T.Float32BufferAttribute(this.colours,3));
    geometry.setIndex(this.indices);
    return new T.Mesh(geometry,new T.ShaderMaterial({
      uniforms:air,side:T.DoubleSide,
      vertexShader:`
        attribute vec3 tint;
        varying vec3 tone, local, surface;
        void main(){
          tone=tint;
          local=position;
          surface=(modelMatrix*vec4(position,1.)).xyz;
          gl_Position=projectionMatrix*viewMatrix*vec4(surface,1.);
        }
      `,
      fragmentShader: atmosphere + `
        varying vec3 tone, local, surface;
        void main(){
          vec3 n=normalize(cross(dFdx(surface),dFdy(surface)));
          n*=1.-2.*uMirror;
          float light=.71+.42*max(0.,dot(n,normalize(vec3(-.68,.92,.41))));
          vec2 wood=vec2(local.x*.32+local.z*.19,local.y*2.9+local.z*1.8);
          vec3 grain=texture2D(uPaper,wood).rgb;
          vec3 streak=texture2D(uPaper,wood*vec2(.82,4.2)+grain.xy*.057).rgb;
          vec3 c=(tone*(.74+.24*grain.r+.3*streak.b)+.055*(grain.g-.5))*light;
          c=mix(c,vec3(dot(c,vec3(.25,.6,.15))),.26);
          if(tone.r>.68 && tone.g<.32)c+=vec3(.18,.049,.01)*(.74+.49*grain.g);
          gl_FragColor=harbourMist(c,1./gl_FragCoord.w);
        }
      `,
    }));
  }
}

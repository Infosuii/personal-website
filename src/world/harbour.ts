import * as T from "three";
import { lakeLevel } from "./camera";
import { dice, type Air } from "./shared";
import { Timber, type Point } from "./timber";

const wood=0x4c3b2d, iron=0x24211d, cord=0x806548;

export function harbour(air:Air) {
  const quay=new Timber();
  const rand=dice(712);
  const plank=[0x705746,0x715b4a,0x876e53,0x594939,0x766350];
  function jetty(cx:number,cz:number,count:number,cross=false,lanterns=true){
    const local=(x:number,h:number,d:number):Point=>cross?[cx+d,h,cz+x]:[cx+x,h,cz-d];
    const length=count*3.6;
    for(const side of [-1,1]){
      const x=side*1.32;
      quay.box(local(x,.92,length/2),cross?length:.22,.27,cross?.22:length,wood);
      for(let i=0;i<=count;i++){
        const d=i*3.6;
        const top=i%2===0?2.36:1.67;
        quay.pole(local(x,-1,d),local(x,top,d),.161,iron,.138,10);
        quay.pole(local(x,top-.068,d),local(x,top,d),.148,cord,.148,10);
        for(let b=0;b<3;b++){
          quay.pole(local(x,1.36-.055*b,d),local(x,1.4-.055*b,d),.167,cord,.167,10);
        }
        if(i>0){
          quay.line(local(x,top-.26,d),local(x,top===2.36?1.45:2.1,d-3.6),.034,wood,.35);
          quay.pole(local(x,.22,d),local(x,.92,d-1.04),.077,wood);
          quay.pole(local(x,.22,d-3.6),local(x,.92,d-2.56),.077,wood);
        }
        if(lanterns && i%4===0){
          const pole=x+side*.04;
          quay.pole(local(pole,1.75,d),local(pole,4.36,d),.091,iron,.066);
          quay.pole(local(pole-side*.17,4.09,d),local(pole+side*.83,4.09,d),.066,iron);
          quay.line(local(pole,3.67,d),local(pole+side*.41,4.09,d),.043,iron);
          quay.line(local(pole+side*.64,4.1,d),local(pole+side*.64,3.81,d),.014,iron);
          quay.lamp(...local(pole+side*.64,3.47,d),.69);
        }
      }
    }
    for(let j=0;j<count*10;j++){
      const width=3.04+rand()*.21;
      const tone=plank[Math.floor(rand()*plank.length)];
      quay.box(local((rand()-.5)*.13,1.095+rand()*.022,.18+j*.36),cross?.349:width,.144,cross?width:.349,tone);
    }
  }

  jetty(-7.96,-9.1,5);
  jetty(-9.28,-25.8,1,true);
  jetty(9.2,-46,6,true);
  jetty(16.8,-47.25,5,false,false);

  // A roofed landing marks the junction of the quay and the shore walk.
  const eave=(x:number,t:number,side:number):Point=>[
    16.8+x,5.76-1.37*t+.38*t*t+.43*(x/4)**4,-46+side*t*2.43,
  ];
  for(const side of [-1,1]){
    for(const end of [-1,1]){
      const x=16.8+end*2.77, z=-46+side*1.14;
      quay.pole([x,1.1,z],[x,4.94,z],.13,wood,.108,9);
      quay.pole([x,3.79,z],[x-end*.89,4.58,z],.082,wood);
      quay.box([x,4.47,z],.52,.19,.44,iron);
    }
    quay.box([16.8,4.69,-46+1.14*side],7.16,.26,.25,wood);
    quay.lamp(16.8+side*2.25,4.08,-44.8,.61);
    for(let i=-12;i<12;i++){
      const x=i/3, next=(i+1)/3;
      for(let j=0;j<4;j++){
        const a=j*.25,b=a+.25;
        quay.face(eave(x,a,side),eave(next,a,side),eave(next,b,side),eave(x,b,side),
          i%2?0x302f2a:0x403d34);
      }
      quay.pole(eave(x,1,side),eave(next,1,side),.096,iron);
      if(side===1)quay.pole(eave(x,0,side),eave(next,0,side),.122,iron);
    }
  }
  for(let j=0;j<9;j++){
    const x=(j<3?10.1:21.7)+rand()*(j<3?2.5:6),z=-46+rand()*.97;
    const h=.63+rand()*.63;
    quay.box([x,1.17+h*.5,z],1.02,h,.73,wood);
    for(const k of [1.23,1.12+h])quay.box([x,k,z],1.036,.083,.78,cord);
    for(const k of [-.32,.32])quay.box([x+k,1.17+h*.5,z],.076,h,.76,iron);
  }
  const mesh=quay.build(air);
  mesh.position.y=lakeLevel;

  // A second line of moorings leads from the deep channel to the city gate.
  const piles=new Timber();
  let previous:Point|undefined;
  for(let i=0;i<18;i++){
    const x=3.6+i*1.26;
    const z=-50.2-i*.59 + 2*Math.sin(i*.43);
    const h=.61+rand()*.43;
    const top:Point=[x,h,z];
    piles.pole([x,-.27,z],top,.095,wood);
    if(i%6===0)piles.pole(top,[x,h+1.49,z],.068,iron);
    if(previous)piles.line(previous,top,.017,wood,.28);
    previous=top;
  }
  const moorings=piles.build(air);
  moorings.position.y=lakeLevel;
  const group=new T.Group();
  group.add(mesh,moorings);
  return group;
}

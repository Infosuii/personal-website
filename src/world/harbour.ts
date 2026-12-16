import * as T from "three";
import { lakeLevel } from "./camera";
import { dice, type Air } from "./shared";
import { Timber, type Point } from "./timber";

const wood=0x4c3b2d, iron=0x24211d, cord=0x806548;

export function harbour(air:Air) {
  const quay=new Timber();
  const rand=dice(712);
  const plank=[0x705746,0x715b4a,0x876e53,0x594939,0x766350];
  function jetty(cx:number,cz:number,count:number,cross=false){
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
        if(i%4===0){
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
      quay.box(local(0,1.095+rand()*.02,.18+j*.36),cross?.337:width,.144,cross?width:.337,plank[Math.floor(rand()*plank.length)]);
    }
  }

  jetty(-6.89,-3.4,7);
  jetty(-8.2,-26.7,1,true);
  jetty(7.6,-28.8,6,true);
  for(let j=0;j<9;j++){
    const x=11+rand()*12,z=-29+rand()*.97;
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

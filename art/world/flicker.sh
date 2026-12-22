#!/bin/bash
# flicker.sh FOLDER FIRST LAST: brightness and movement from frame to frame, so a dimmed or doubled frame shows up.
cd "$(dirname "$0")/out"; ffmpeg -v error -start_number "$2" -i "$1/%04d.png" -frames:v $(( $3 - $2 + 1 )) -vf "scale=64:36:flags=area,format=rgb24" -f rawvideo - | node -e '
const a=+process.argv[1],b=require("fs").readFileSync(0),S=64*36*3,n=b.length/S|0,f=i=>b.subarray(i*S,i*S+S);let s=[],q=[],m=[];
for(let i=0;i<n;i++){let t=0,top=0;const x=f(i);for(let k=0;k<S;k++){t+=x[k];if(x[k]>top)top=x[k]}m.push(t/S);if(i){let d=0;const p=f(i-1);for(let k=0;k<S;k++)d+=Math.abs(x[k]-p[k]);s.push([i+a,d/S])}
if(i>1){let w=0;const p=f(i-1),o=f(i-2);for(let k=0;k<S;k++)w=Math.max(w,Math.abs(2*p[k]-o[k]-x[k]));q.push([i-1+a,w])}}
const top=(l,c)=>[...l].sort((x,y)=>y[1]-x[1]).slice(0,c).map(x=>x[0]+":"+x[1].toFixed(1)).join(" ");
console.log(n,"frames, mean change",(s.reduce((t,x)=>t+x[1],0)/s.length).toFixed(2),"| largest",top(s,6),"| smallest",[...s].sort((x,y)=>x[1]-y[1]).slice(0,6).map(x=>x[0]+":"+x[1].toFixed(2)).join(" "),"| single-frame bumps",top(q,8));
let e=0,o=0;q.forEach(x=>x[0]%2?o+=x[1]:e+=x[1]);console.log("bump mean: even",(e/q.length*2).toFixed(2),"odd",(o/q.length*2).toFixed(2))' "$2"

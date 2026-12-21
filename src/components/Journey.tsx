import { useEffect, useRef, type RefObject } from "react";
import { flushSync } from "react-dom";
import { crossingTime, destination, dolly, last, measureRoute, reflectStop, type Chapter, type Travel } from "../route";
import { closePainting, loadField } from "../world/paint";
import type { createStage, Frame } from "../world/stage";
import { clamp, ease, mix, shores } from "../world/voyage";
import { startWind } from "./WindSweep";

type Stage=ReturnType<typeof createStage>;
type Props = {
  root: RefObject<HTMLElement | null>;
  paused: boolean;
  busy: boolean;
  onChapter: (name:Chapter)=>void;
  onProject: (index:number)=>void;
  onStatus: (state:"ready"|"fallback")=>void;
};

function chapterAt(page: number): Chapter {
  if (page < .78) return "home";
  return page > last + .44 ? "about" : "work";
}

function readingStop(page: number) {
  // Keep small movements within the scene. Once the navigation changes,
  // releasing the wheel should always leave the corresponding text readable.
  const chapter = chapterAt(page);
  if (chapter === "home") return page;
  if (chapter === "about") return Math.max(page, last + .93);
  const stop = Math.round(page);
  return Math.max(1, Math.min(last, stop + Math.max(-.19, Math.min(.19, page - stop))));
}

function tracking(svg: SVGSVGElement){
  const path=svg.querySelector("path")!;
  const points=Array.from(svg.querySelectorAll("g"));
  // Projected branch positions keep the marks tethered as the camera turns.
  return (nodes:ReturnType<Stage["render"]>,frame:Frame,w:number,h:number)=>{
    svg.style.opacity=String(nodes ? .55*frame.hover*(1-clamp(frame.page*3)) : 0);
    if(!nodes || frame.page>.34) return;
    const nearest=nodes.map(node=>{
      const x=(1+node.x)*w*.5, y=(1-node.y)*h*.5;
      return {x,y,d:Math.hypot(x-w*frame.x,y-h*frame.y)/h};
    }).sort((a,b)=>a.d-b.d);
    let line="";
    points.forEach((point,i)=>{
      const {x,y,d}=nearest[i];
      line+=`${i?"L":"M"}${x} ${y}`;
      point.setAttribute("transform",`translate(${x} ${y})`);
      const label=point.lastChild!;
      const text=String(Math.round(clamp(1-d*2.45)*99)).padStart(2,"0");
      if(label.textContent!==text)label.textContent=text;
    });
    path.setAttribute("d",line);
  };
}

export function StillLake({ current }: { current: number }) {
  return (
    <div className="printing" aria-hidden="true">
      <img className="still-sun" src="/ink/sun.webp" alt=""/>
      <img className="still-hills" src="/ink/hills.webp" alt=""/>
      <img className="still-town" src={`/ink/${shores[current]}.webp`} alt=""/>
      <img className="still-boat" src="/ink/boat.webp" alt=""/>
    </div>
  );
}

export function Journey({root,paused,busy,onChapter,onProject,onStatus}:Props){
  const canvas=useRef<HTMLCanvasElement>(null);
  const svg=useRef<SVGSVGElement>(null);
  const suspended=useRef({paused,busy});
  const wake=useRef<()=>void>(()=>{});

  useEffect(()=>{
    suspended.current={paused,busy};
    wake.current();
  },[paused,busy]);

  useEffect(()=>{
    const screen=canvas.current!;
    const main=root.current!;
    const trace=tracking(svg.current!);
    const meter=main.querySelector<HTMLElement>(".meter")!;
    const book=main.querySelector<HTMLElement>(".book")!;
    const about=main.querySelector<HTMLElement>("#about")!;
    const abort=new AbortController();
    const signal=abort.signal;
    const f:Frame={page:0,time:0,x:.5,y:.5,hover:0,breeze:0,velocity:0,lastGust:-5,gustX:0,gustY:0,paper:0};
    let route=measureRoute();
    let width=1,height=1;
    let stage:Stage|undefined;
    let target=0, speed=0, chapter:Chapter|undefined, current=-1;
    let tick=0, previousTime=0, lastMove=-10, pointerX=.5,pointerY=.5;
    let scrollTime=0, wheeling=false;
    let swipeStart:number|undefined;
    let glide:{from:number; to:number; duration:number; elapsed:number}|undefined;
    let cancelWind:(()=>void)|undefined;
    let motion=0;
    let loaded=false, issued=false;

    function request(){
      if(!tick && !signal.aborted)tick=requestAnimationFrame(update);
    }
    wake.current=request;

    function scroll(){
      // Pausing or rotating can clamp scrollY before ResizeObserver fires.
      // Let resize() map the current stop onto the new track first.
      if(glide || about.offsetTop!==route.end)return;
      let y=window.scrollY;
      if((wheeling || swipeStart!==undefined) && stage && issued && !suspended.current.paused && !suspended.current.busy){
        const camera=route.distance(f.page);
        // On reversal, steer from the visible scene instead of unwinding the
        // previous flick. Ignore subpixel rounding from our own scrollTo.
        const delta=y-route.distance(target);
        const reverse=wheeling && Math.abs(delta)>1 && delta*(target-f.page)<0;
        const travel=reverse?delta:y-camera;
        // Discard excess momentum at the native scroll position too, so a
        // single flick can't queue several titles after the wheel stops.
        const lead=route.leg*.9;
        const limited=camera+Math.max(-lead,Math.min(lead,travel));
        if(Math.abs(y-limited)>1){
          y=limited;
          // A scrollTo during a touch drag emits an early scrollend.
          if(wheeling)window.scrollTo({top:y,behavior:"instant"});
        }
      }
      const next=route.position(y);
      // A single jump of several screens (Home, End or the scrollbar) is a
      // destination, not a backlog of cards to play after input stops.
      if(Math.abs(next-target)>2)issued=false;
      target=next;
      scrollTime=performance.now();
      request();
    }
    function settleSwipe(){
      wheeling=false;
      const start=swipeStart;
      swipeStart=undefined;
      if(start===undefined || glide || suspended.current.busy)return;
      const distance=window.scrollY-start;
      const from=route.position(start);
      const adjacent=Math.round(from)+Math.sign(distance);
      // Let short drags scrub the water. A deliberate swipe settles one stop away.
      const snap=chapterAt(from)==="work" && Math.abs(distance)>=height*.45 &&
        Math.abs(from-Math.round(from))<=.25 && adjacent>=1 && adjacent<=last &&
        Math.abs(adjacent-f.page)<=1.25;
      const top=route.distance(snap?adjacent:target);
      if(Math.abs(top-window.scrollY)>1)window.scrollTo({top,behavior:"instant"});
    }
    function interrupt(event:Event){
      if(main.dataset.wind)stopWind();
      wheeling=event.type==="wheel";
      swipeStart=event.type==="touchstart" && (event as TouchEvent).touches.length===1 && !suspended.current.busy
        ? window.scrollY : undefined;
      if(!glide)return;
      glide=undefined;
      scroll();
    }
    function stopWind(){
      cancelWind?.();
      cancelWind=undefined;
    }
    function jump(page:number){
      f.page=target=page;
      issued=false;
      window.scrollTo({top:route.distance(page),behavior:"instant"});
    }
    function seek(page:number,travel:Travel){
      stopWind();
      stage?.prepare(page);
      wheeling=false;
      swipeStart=undefined;
      const distance=Math.abs(page-f.page);
      speed=0;
      glide=undefined;
      if(travel==="instant" || !loaded || !issued || suspended.current.paused || distance<.005){
        jump(page);
      }else if(travel==="auto" && stage && distance<=1.45){
        const duration=crossingTime(Math.round(f.page),page)*Math.sqrt(distance);
        glide={from:f.page,to:page,duration,elapsed:0};
      }else{
        cancelWind=startWind(main,page>f.page?"forward":"back",()=>{
          jump(page);
          // Commit the camera and the mounted project before the new frame is captured.
          cancelAnimationFrame(tick);
          flushSync(()=>update(performance.now()));
        });
        return;
      }
      request();
    }
    function hash(){
      const page=destination(window.location.hash.slice(1) || "home");
      if(page!==undefined)seek(page,"instant");
    }
    function navigate(event:Event){
      const {page,travel}=(event as CustomEvent).detail;
      seek(page,travel);
    }
    function resize(){
      const previous=route;
      width=Math.max(1,screen.clientWidth);
      height=Math.max(1,screen.clientHeight);
      route=measureRoute();
      if(issued && (previous.start!==route.start || previous.end!==route.end)){
        window.scrollTo({top:route.distance(target),behavior:"instant"});
      }
      scroll();
    }
    function gust(){
      f.gustX=pointerX;
      f.gustY=pointerY;
      f.lastGust=f.time;
      motion=1;
    }
    function move(e:PointerEvent){
      if(suspended.current.busy || suspended.current.paused)return;
      const x=e.clientX/width,y=e.clientY/height;
      const distance=Math.hypot(x-pointerX,y-pointerY);
      motion=Math.max(motion,Math.min(.5,distance*8));
      pointerX=clamp(x);pointerY=clamp(y);
      f.pointer={x:pointerX,y:pointerY};
      lastMove=f.time;
    }
    function down(e:PointerEvent){
      if(suspended.current.busy || suspended.current.paused || e.button!==0)return;
      if((e.target as HTMLElement).closest("a,button:not(.stir),dialog,input,.book"))return;
      move(e);
      if (chapter==="home") gust();
      else f.splash={x:pointerX,y:pointerY,at:f.time};
    }
    function up(e:PointerEvent){
      if(e.pointerType==="touch" || e.type==="pointercancel")f.pointer=undefined;
    }
    function leave(){
      f.pointer=undefined;
      lastMove=-10;
    }
    function key(e:KeyboardEvent){
      if(suspended.current.busy || suspended.current.paused)return;
      const el=e.target as HTMLElement;
      if(el.closest(".stir") && (e.code==="Space" || e.key==="Enter" || e.key.startsWith("Arrow"))){
        e.preventDefault();
        const center=width<=height?.54:.71;
        pointerX=center+(e.key==="ArrowLeft"?-.17:e.key==="ArrowRight"?.16:0);
        pointerY=e.key==="ArrowDown"?.75:e.key==="ArrowUp"?.26:width<=height?.54:.36;
        lastMove=f.time;
        gust();
      }
    }
    function fail(){
      if(signal.aborted)return;
      stage?.dispose();
      stage=undefined;
      loaded=true;
      onStatus("fallback");
      request();
    }
    function update(now:number){
      tick=0;
      const {busy}=suspended.current;
      if(main.dataset.wind && (suspended.current.paused || busy))stopWind();
      if(document.hidden || busy){
        previousTime=0;
        return;
      }
      const paused=suspended.current.paused || !stage;
      const dt=previousTime ? Math.min(.10,(now-previousTime)/1000) : 0;
      previousTime=paused?0:now;
      const a=1-Math.exp(-10.8*dt);
      const previous=f.page;
      if(paused || !issued){
        glide=undefined;
        f.page=paused?Math.round(target):target;
        speed=0;
      } else if(glide){
        glide.elapsed+=dt;
        f.page=target=mix(glide.from,glide.to,ease(glide.elapsed/glide.duration));
        window.scrollTo({top:route.distance(target),behavior:"instant"});
        if(glide.elapsed>=glide.duration)glide=undefined;
      } else {
        const aim=mix(target,readingStop(target),ease((now-scrollTime-280)/240));
        [f.page,speed]=dolly(previous,speed,aim,dt);
      }
      const rate=(f.page-previous)/Math.max(.001,dt);
      f.velocity=paused || !issued ? 0 : mix(f.velocity,Math.max(-1,Math.min(1,rate)),1-Math.exp(-5.5*dt));
      const at=chapterAt(f.page);
      const stop=Math.max(1,Math.min(last,Math.round(f.page)));
      if(chapter && (chapter!==at || current!==stop-1))reflectStop(at,stop-1);
      if(chapter!==at){
        chapter=at;
        onChapter(at);
      }
      if(current!==stop-1){
        current=stop-1;
        onProject(current);
      }
      if(!issued || f.page!==previous || paused){
        const delta=at==="home"?f.page:at==="about"?f.page-last-1:f.page-Math.max(1,Math.min(last,f.page));
        // Finish dismissing the introduction even if the wheel stops mid-fade.
        main.toggleAttribute("data-departed",f.page>.072);
        const alpha=at==="home"?1:at==="about"?ease((delta+.302)/.21):
          ease((f.page-.86)/.116)*(1-ease((f.page-last-.055)/.2));
        main.toggleAttribute("data-between",alpha===0);
        main.style.setProperty("--copy-alpha",String(alpha));
        main.style.setProperty("--copy-offset",`${-delta*154}px`);
        const print=ease((f.page-.78)/.138)*(1-ease((f.page-last-.195)/.24));
        main.style.setProperty("--footer-wash",String(ease((f.page-.715)/.115)));
        main.style.setProperty("--progress",`${clamp((f.page-1)/Math.max(1,last-1))*100}%`);
        // At the midpoint the mask is clear, so only one project ever needs
        // to be mounted. Reversing the camera retraces the same brush edge.
        const distance=f.page>1 && f.page<last ? Math.abs(f.page-stop) : 0;
        const wash=clamp((distance-.225)/.275);
        f.paper=print*(1-.43*ease(wash));
        main.style.setProperty("--print-opacity",String(f.paper));
        book.toggleAttribute("data-washing",wash>0);
        book.style.setProperty("--wash",String(wash*wash*(2-wash)));
      }
      issued=true;
      if(!paused){
        f.time+=dt;
        const idle=f.time-lastMove>3.7;
        f.x=mix(f.x,idle?.5:pointerX,a*.59);
        f.y=mix(f.y,idle?.5:pointerY,a*.59);
        const portrait=width<=height;
        const centerX=portrait?.5:.704;
        const centerY=portrait?.55:.393;
        const d=Math.hypot((centerX-pointerX)*width/height,centerY-pointerY);
        const intensity=idle ? 0 : ease(1.56-3.55*d);
        f.hover=mix(f.hover,intensity,a*.7);
        f.breeze=mix(f.breeze,motion,a);
        motion*=Math.exp(-3.55*dt);
      }
      if(stage){
        try {
          trace(stage.render(f,width,height),f,width,height);
          if(!loaded){loaded=true;onStatus("ready");}
        } catch(error) {
          console.warn("Using the illustrated landscape",error);
          fail();
        }
      }
      if(!paused && (stage || glide || f.page!==previous))request();
    }
    if(window.location.hash)hash();
    resize();
    // The small viewport unit can settle after window.resize on rotation.
    const sizes=new ResizeObserver(resize);
    sizes.observe(main);
    sizes.observe(screen);
    window.addEventListener("scroll",scroll,{passive:true,signal});
    window.addEventListener("voyage",navigate,{signal});
    main.addEventListener("animationend",e=>{
      if(e.animationName==="wind-pass")stopWind();
    },{signal});
    window.addEventListener("hashchange",hash,{signal});
    for(const input of ["wheel","touchstart","pointerdown","keydown"]){
      window.addEventListener(input,interrupt,{passive:true,signal});
    }
    window.addEventListener("scrollend",settleSwipe,{signal});
    window.addEventListener("pointermove",move,{passive:true,signal});
    window.addEventListener("pointerdown",down,{passive:true,signal});
    window.addEventListener("pointerup",up,{signal});
    window.addEventListener("pointercancel",up,{signal});
    document.addEventListener("pointerleave",leave,{signal});
    window.addEventListener("blur",leave,{signal});
    window.addEventListener("keydown",key,{signal});
    document.addEventListener("visibilitychange",request,{signal});
    screen.addEventListener("webglcontextlost",fail,{signal});
    async function load(){
      const context=screen.getContext("webgl2",{alpha:false,antialias:false,powerPreference:"high-performance"});
      if(!context)return fail();
      const [mod,field]=await Promise.all([
        import("../world/stage"),
        loadField(signal,n=>{
          if(!signal.aborted)meter.textContent=`${Math.round(n*100).toString().padStart(3,"0")}%`;
        }),
      ]);
      // Give geometry construction and the first shader uploads separate frames.
      await new Promise(requestAnimationFrame);
      if(signal.aborted || loaded){
        field.forEach(closePainting);
        return;
      }
      stage=mod.createStage(context,field,request,target);
      meter.textContent="100%";
      request();
    }
    load().catch(fail);
    return ()=>{
      abort.abort();
      stopWind();
      sizes.disconnect();
      cancelAnimationFrame(tick);
      stage?.dispose();
    };
  },[onChapter,onProject,onStatus,root]);

  return (
    <div className="cinema" aria-hidden="true">
      <canvas ref={canvas}/>
      <svg ref={svg} className="trace">
        <path fill="none" stroke="currentColor" strokeWidth=".65" opacity=".69"/>
        {[0,1,2].map(i=>
          <g key={i}>
            <path d="M-4 0h8M0-4v8" fill="none" stroke="currentColor" strokeWidth="1.2"/>
            <text x="7" y="-7" fill="currentColor"/>
          </g>)}
      </svg>
      <div className="exposure"/>
      <div className="margin-wash"/>
    </div>
  );
}

import { ArrowLeft, ArrowRight, Image, Play, X, ZoomIn, ZoomOut } from "lucide-react";
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { Button } from "@/registry/actions/button";
import { Alert, AlertAction, AlertTitle } from "@/registry/feedback/alert-callout";
import { Skeleton, SkeletonGroup } from "@/registry/feedback/skeleton-layouts";
import { PresenceSwap } from "@/registry/motion/presence-transition";
import { number, type Project } from "../projects";

function ProjectImage({ src, caption, zoom }: { src: string; caption: string; zoom: boolean }) {
  const [state, setState] = useState<"pending" | "loading" | "ready" | "error">("pending");
  const viewport = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const el = viewport.current;
    if (!el || !zoom || state !== "ready") return;
    el.scrollLeft = (el.scrollWidth - el.clientWidth) / 2;
    el.scrollTop = (el.scrollHeight - el.clientHeight) / 2;
  }, [zoom, state]);
  useEffect(() => {
    if (state !== "pending") return;
    const timer = window.setTimeout(() => setState(current => current === "pending" ? "loading" : current), 350);
    return () => window.clearTimeout(timer);
  }, [state]);

  if (state === "error") {
    return (
      <Alert variant="warning" className="max-w-sm">
        <AlertTitle>This screenshot couldn’t load.</AlertTitle>
        <AlertAction>
          <Button size="sm" variant="outline" onClick={event => {
            // The retry button unmounts. Keep keyboard events inside the viewer.
            event.currentTarget.closest("dialog")?.focus({ preventScroll: true });
            setState("pending");
          }}>Retry image</Button>
        </AlertAction>
      </Alert>
    );
  }
  return (
    <>
      {state === "loading" && (
        <SkeletonGroup className="absolute inset-0" label="Loading project screenshot">
          <Skeleton className="h-full w-full rounded-none" />
        </SkeletonGroup>
      )}
      <div className="image-pan" data-zoom={zoom} ref={viewport} tabIndex={zoom ? 0 : undefined}
        onKeyDown={event => { if (zoom) event.stopPropagation(); }}
        onPointerDown={e => {
          if (zoom && e.pointerType === "mouse" && e.button === 0) e.currentTarget.setPointerCapture(e.pointerId);
        }}
        onPointerMove={e => {
          if (zoom && e.pointerType === "mouse" && e.currentTarget.hasPointerCapture(e.pointerId)) {
            e.currentTarget.scrollBy(-e.movementX, -e.movementY);
          }
        }}>
        <img src={src} alt={caption} draggable={false} onLoad={() => setState("ready")} onError={() => setState("error")} />
      </div>
    </>
  );
}

function Clip({ src, caption }: { src: string; caption: string }) {
  const [failed, setFailed] = useState(false);
  return failed ?
    <p role="alert">Can’t play this clip here. <a className="ink-link" href={src} download>Download clip</a></p> :
    <video aria-label={caption} src={src} autoPlay muted controls playsInline
      onError={() => setFailed(true)} onKeyDown={event => event.stopPropagation()} />;
}

export function Dialog({ title, className, close, children, step }: {
  title: string; className: string; close: () => void; children: ReactNode;
  step?: (direction: number) => void;
}) {
  const viewer = useRef<HTMLDialogElement>(null);
  // Back or a new deep link must also dismiss the viewer and stop any clip.
  useEffect(() => {
    window.addEventListener("hashchange", close);
    return () => window.removeEventListener("hashchange", close);
  }, [close]);
  // Close before React detaches the dialog so native focus restoration runs.
  useLayoutEffect(() => {
    const el = viewer.current!;
    el.showModal();
    el.querySelector<HTMLInputElement>("input[type=search]")?.focus();
    return () => el.close();
  }, []);

  return (
    <dialog className={className} ref={viewer} aria-label={title}
      onCancel={close}
      onClick={e => { if (e.target === viewer.current) close(); }}
      onKeyDown={e => {
        if (e.key === "ArrowLeft") step?.(-1);
        if (e.key === "ArrowRight") step?.(1);
      }}>
      <div className="viewer">
        <header className="viewer-head">
          <h2>{title}</h2>
          <button type="button" className="dismiss technical" aria-label={`Close ${title}`} onClick={close}>
            Close <X size={20} strokeWidth={1.45} aria-hidden="true" />
          </button>
        </header>
        {children}
      </div>
    </dialog>
  );
}

export function Gallery({project,close,first=0}: {project:Project; close:()=>void; first?:number}) {
  const [slide, setSlide] = useState(first);
  const [view, setView] = useState<"still" | "zoom" | "clip">("still");
  const count = project.slides.length;
  const { src: image, caption, video } = project.slides[slide];
  const zoom = view === "zoom";
  const playing = view === "clip";

  function step(direction: number) {
    setView("still");
    setSlide(index => (index + count + direction) % count);
  }
  return (
    <Dialog title={project.title} className="gallery" close={close} step={step}>
      <div className="large-plate" data-zoom={zoom}>
        {playing && video ? <Clip src={video} caption={caption}/> :
          <PresenceSwap swapKey={image} className="plate" mode="popLayout" preset="fade">
            <ProjectImage src={image} caption={caption} zoom={zoom}/>
          </PresenceSwap>}
      </div>
      <div className="viewer-foot">
        <span aria-live="polite">{caption}</span>
        <div className="slide-controls technical">
          {video && <button type="button" className="clip-toggle" onClick={() => setView(playing ? "still" : "clip")}>
            {playing ? <><Image size={16} /> Still</> : <><Play size={15} fill="currentColor" /> Play clip</>}
          </button>}
          {!playing && <button type="button" className="zoom-toggle" aria-label={zoom ? "Zoom out" : "Zoom in"}
            onClick={() => setView(zoom ? "still" : "zoom")}>
            {zoom ? <ZoomOut size={19} /> : <ZoomIn size={19} />}
          </button>}
          {count > 1 && <>
            <Button variant="ghost" size="icon-lg" onClick={() => step(-1)} aria-label="Previous screenshot">
              <ArrowLeft />
            </Button>
            <span>{number(slide+1)} / {number(count)}</span>
            <Button variant="ghost" size="icon-lg" onClick={() => step(1)} aria-label="Next screenshot">
              <ArrowRight />
            </Button>
          </>}
        </div>
      </div>
    </Dialog>
  );
}

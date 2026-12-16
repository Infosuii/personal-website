import { ArrowLeft, ArrowRight, X } from "lucide-react";
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { Button } from "@/registry/actions/button";
import { Alert, AlertAction, AlertTitle } from "@/registry/feedback/alert-callout";
import { Skeleton, SkeletonGroup } from "@/registry/feedback/skeleton-layouts";
import { PresenceSwap } from "@/registry/motion/presence-transition";
import { number, type Project } from "../projects";

function ProjectImage({ src, caption }: { src: string; caption: string }) {
  const [state, setState] = useState<"pending" | "loading" | "ready" | "error">("pending");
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
      <img src={src} alt={caption} onLoad={() => setState("ready")} onError={() => setState("error")} />
    </>
  );
}

export function Dialog({ title, className, close, children, step }: {
  title: string; className: string; close: () => void; children: ReactNode;
  step?: (direction: number) => void;
}) {
  const viewer = useRef<HTMLDialogElement>(null);
  // Close before React detaches the dialog so native focus restoration runs.
  useLayoutEffect(() => {
    const el = viewer.current!;
    el.showModal();
    el.querySelector("input")?.focus();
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

export function Gallery({project,close}: {project:Project; close:()=>void}) {
  const [slide, setSlide] = useState(0);
  const count = project.slides.length;
  const { src: image, caption } = project.slides[slide];

  function step(direction: number) {
    setSlide(index => (index + count + direction) % count);
  }
  return (
    <Dialog title={project.title} className="gallery" close={close} step={step}>
      <div className="large-plate">
        <PresenceSwap swapKey={image} className="plate" mode="popLayout" preset="fade">
          <ProjectImage src={image} caption={caption}/>
        </PresenceSwap>
      </div>
      <div className="viewer-foot">
        <span aria-live="polite">{caption}</span>
        {count>1 && (
          <div className="slide-controls technical">
            <Button variant="ghost" size="icon-lg" onClick={() => step(-1)} aria-label="Previous screenshot">
              <ArrowLeft />
            </Button>
            <span>{number(slide+1)} / {number(count)}</span>
            <Button variant="ghost" size="icon-lg" onClick={() => step(1)} aria-label="Next screenshot">
              <ArrowRight />
            </Button>
          </div>
        )}
      </div>
    </Dialog>
  );
}

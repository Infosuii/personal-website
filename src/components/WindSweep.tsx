import { preload } from "react-dom";

// The leaves ride the same curves as the wisps, at slightly different speeds.
const high = "M1310 173 C978 88 876 322 538 190 S107 116 -110 159";
const crest = "M1310 248 C1025 472 799 322 588 224 S182 119 -110 278";
const low = "M1310 355 C999 473 804 364 565 277 S93 201 -110 374";
const leaves = [
  [high, 12, 0, 640],
  [crest, 23, 36, 540],
  [low, 16, 99, 610],
  [crest, 10, 155, 650],
  [high, 19, 218, 580],
  [low, 29, 263, 530],
  [crest, 14, 298, 626],
] as const;

// Only snapshot the scenery. A document-wide transition would prevent clicks
// on the navigation until the whole landscape had finished changing.
type Scenery = HTMLElement & { startViewTransition?: Document["startViewTransition"] };

export function startWind(main: HTMLElement, direction: "forward" | "back", arrive: () => void) {
  const scene = main.querySelector<Scenery>(".scenery")!;
  const text = main.querySelector<HTMLElement>("section:not([inert]) > :is(.copy, .book)")!;
  const fade = { duration: 90, easing: "ease-in", fill: "forwards" } as const;
  const exit = text.animate({ opacity: 0 }, fade);
  let wash: Animation | undefined;
  if (scene.startViewTransition) {
    preload("/scene/ink-wash.webp", { as: "image", crossOrigin: "anonymous" });
  } else {
    // Hold the old scene at half opacity until the new one has rendered.
    wash = scene.animate({ opacity: .5 }, fade);
  }
  let view: ViewTransition | undefined;
  let cancelled = false;
  function reveal() {
    if (cancelled) return;
    exit.cancel();
    main.dataset.wind = direction;
    arrive();
  }
  exit.onfinish = () => {
    if (cancelled) return;
    if (!scene.startViewTransition) {
      reveal();
      wash?.reverse();
      wash?.updatePlaybackRate(-.35);
      return;
    }
    view = scene.startViewTransition(reveal);
    view.ready.catch(() => {}); // Skipping an in-flight capture rejects ready.
  };
  return () => {
    cancelled = true;
    exit.cancel();
    wash?.cancel();
    view?.skipTransition();
    delete main.dataset.wind;
  };
}

export function WindSweep() {
  return (
    <div className="wind-sweep" aria-hidden="true">
      <svg className="wind-strands" viewBox="0 0 1200 520" preserveAspectRatio="none">
        <path className="wind-wisp" fill="currentColor"
          d={`${crest} C174 102 380 137 590 212 S1034 478 1310 248Z`} />
        <g fill="none" stroke="currentColor">
          <path d={high} opacity=".52" />
          <path d={crest} strokeWidth="1.7" />
          <path d="M1310 205 C1046 468 800 330 586 235 S182 114 -110 292" opacity=".6" />
          <path d={low} opacity=".7" />
        </g>
      </svg>
      <svg viewBox="0 0 1200 520" preserveAspectRatio="none">
        {leaves.map(([path, size, delay, duration], i) => (
          <g key={i} className="wind-leaf" style={{
            offsetPath: `path("${path}")`, animationDelay: `${delay}ms`, animationDuration: `${duration}ms`,
          }}>
            <image href="/world/leaf.webp" crossOrigin="anonymous" width={size} height={size} x={-size/2} y={-size/2}
              style={{animationDelay:`${-137*i}ms`}} />
          </g>
        ))}
      </svg>
    </div>
  );
}

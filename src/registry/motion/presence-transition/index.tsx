// Presence / PresenceSwap — adapted from Magic UI BlurFade (MIT, https://github.com/magicuidesign/magicui,
// apps/www/registry/magicui/blur-fade.tsx). Changes: split into a show/hide wrapper and a keyed swap,
// direction presets that travel at most 8px, separate (faster) exit timing on the exit ease,
// lib/motion tokens, and reduced motion that keeps only a short opacity fade.
import * as React from "react";
import { AnimatePresence, motion, useReducedMotionConfig, type TargetAndTransition } from "motion/react";
import { distance, duration, ease } from "@/lib/motion";

type PresencePreset = "fade" | "up" | "down" | "left" | "right" | "scale" | "blur";

function hiddenFor(preset: PresencePreset, offset: number): TargetAndTransition {
  switch (preset) {
    case "up":
      return { opacity: 0, y: offset };
    case "down":
      return { opacity: 0, y: -offset };
    case "left":
      return { opacity: 0, x: offset };
    case "right":
      return { opacity: 0, x: -offset };
    case "scale":
      return { opacity: 0, scale: 0.96 };
    case "blur":
      return { opacity: 0, filter: "blur(6px)" };
    default:
      return { opacity: 0 };
  }
}

const shown: TargetAndTransition = { opacity: 1, x: 0, y: 0, scale: 1, filter: "blur(0px)" };

function usePresenceMotion(preset: PresencePreset, offset: number, delay: number) {
  const reduced = useReducedMotionConfig();
  const hidden = reduced ? { opacity: 0 } : hiddenFor(preset, offset);
  return {
    initial: hidden,
    animate: { ...(reduced ? { opacity: 1 } : shown), transition: { duration: reduced ? duration.fast : duration.base, ease: ease.emphasized, delay } },
    exit: { ...hidden, transition: { duration: duration.fast, ease: ease.exit } },
  };
}

type PresenceProps = {
  /** Mount (true) or unmount (false) the children with an enter or exit animation. */
  show: boolean;
  children: React.ReactNode;
  preset?: PresencePreset;
  /** Travel in px for the directional presets. Default 8. */
  offset?: number;
  delay?: number;
  /** Animate on first render too. Default false: content already on screen at load does not move. */
  initial?: boolean;
  className?: string;
  as?: "div" | "span" | "li" | "section";
  onExitComplete?: () => void;
};

function Presence({
  show,
  children,
  preset = "up",
  offset = distance.small,
  delay = 0,
  initial = false,
  className,
  as = "div",
  onExitComplete,
}: PresenceProps) {
  const m = usePresenceMotion(preset, offset, delay);
  const Comp = motion[as];
  return (
    <AnimatePresence initial={initial} onExitComplete={onExitComplete}>
      {show && (
        <Comp key="presence" className={className} {...m}>
          {children}
        </Comp>
      )}
    </AnimatePresence>
  );
}

type PresenceSwapProps = {
  /** Change this to swap the content: the old node exits, then the new one enters. */
  swapKey: React.Key;
  children: React.ReactNode;
  preset?: PresencePreset;
  offset?: number;
  /** "wait" finishes the exit first (labels, panels); "popLayout" overlaps them (stacked cards). */
  mode?: "wait" | "popLayout" | "sync";
  className?: string;
  as?: "div" | "span";
};

function PresenceSwap({ swapKey, children, preset = "up", offset = distance.nudge, mode = "wait", className, as = "div" }: PresenceSwapProps) {
  const m = usePresenceMotion(preset, offset, 0);
  const Comp = motion[as];
  return (
    <AnimatePresence initial={false} mode={mode}>
      <Comp key={swapKey} className={className} {...m}>
        {children}
      </Comp>
    </AnimatePresence>
  );
}

export { Presence, PresenceSwap, type PresenceProps, type PresenceSwapProps, type PresencePreset };

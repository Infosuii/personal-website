// InViewReveal — adapted from motion-primitives InView (MIT, https://github.com/ibelick/motion-primitives,
// components/core/in-view.tsx). Changes: whileInView with a viewport config instead of useInView + state,
// a scroll-container root option, once by default, token presets (8-16px rise), reduced motion = fade only.
import * as React from "react";
import { motion, useReducedMotionConfig, type Variants } from "motion/react";
import { distance, duration, ease } from "@/lib/motion";

type RevealPreset = "fade" | "rise" | "rise-blur" | "scale";

const presets: Record<RevealPreset, Variants> = {
  fade: { hidden: { opacity: 0 }, visible: { opacity: 1 } },
  rise: { hidden: { opacity: 0, y: distance.medium }, visible: { opacity: 1, y: 0 } },
  "rise-blur": { hidden: { opacity: 0, y: distance.medium, filter: "blur(6px)" }, visible: { opacity: 1, y: 0, filter: "blur(0px)" } },
  scale: { hidden: { opacity: 0, scale: 0.96 }, visible: { opacity: 1, scale: 1 } },
};

type InViewRevealProps = {
  children: React.ReactNode;
  className?: string;
  preset?: RevealPreset;
  variants?: Variants;
  /** Reveal once (default) or every time it re-enters. */
  once?: boolean;
  /** How much must be visible: 0-1 or "some" | "all". Default 0.3. */
  amount?: number | "some" | "all";
  /** Seconds. Use small steps (0.06) to cascade siblings. */
  delay?: number;
  /** Scrollable ancestor if the page itself is not what scrolls. */
  root?: React.RefObject<Element | null>;
  as?: "div" | "section" | "li" | "article" | "figure";
};

function InViewReveal({ children, className, preset = "rise", variants, once = true, amount = 0.3, delay = 0, root, as = "div" }: InViewRevealProps) {
  const reduced = useReducedMotionConfig();
  const Comp = motion[as];
  return (
    <Comp
      className={className}
      initial="hidden"
      whileInView="visible"
      viewport={{ once, amount, root: root as React.RefObject<Element> | undefined }}
      variants={reduced ? presets.fade : (variants ?? presets[preset])}
      transition={{ duration: reduced ? duration.fast : duration.deliberate, ease: ease.emphasized, delay: reduced ? 0 : delay }}
    >
      {children}
    </Comp>
  );
}

export { InViewReveal, type InViewRevealProps, type RevealPreset };

// Skeleton, adapted from shadcn/ui (MIT, https://github.com/shadcn-ui/ui,
// apps/v4/registry/new-york-v4/ui/skeleton.tsx). Changes: a token-driven shimmer sweep instead of a
// pulse (both stop under reduced motion), a SkeletonGroup that announces loading once with
// role=status + aria-busy, and layout presets (table rows, stat card, list rows, text) sized to match
// the real content so nothing jumps when data arrives.
import * as React from "react";
import { cn } from "@/lib/utils";

/** One placeholder block. Size it with the same height and width the loaded content will have. */
function Skeleton({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="skeleton"
      aria-hidden
      className={cn(
        "rounded-md bg-foreground/[0.07] bg-[linear-gradient(90deg,transparent_0%,color-mix(in_oklab,var(--foreground)_8%,transparent)_50%,transparent_100%)] bg-[length:200%_100%] bg-no-repeat",
        "animate-shimmer motion-reduce:animate-none",
        className,
      )}
      {...props}
    />
  );
}

/**
 * Wrap a whole loading region. Announces `label` once to screen readers (role=status, polite) and
 * marks the region busy; the blocks inside are hidden from assistive tech.
 */
function SkeletonGroup({ label = "Loading", className, children, ...props }: React.ComponentProps<"div"> & { label?: string }) {
  return (
    <div role="status" aria-busy="true" data-slot="skeleton-group" className={className} {...props}>
      <span className="sr-only">{label}</span>
      {children}
    </div>
  );
}

/** Paragraph placeholder. The last line is shorter, like real text. */
function SkeletonText({ lines = 3, className }: { lines?: number; className?: string }) {
  return (
    <div className={cn("flex flex-col gap-2", className)}>
      {Array.from({ length: lines }, (_, i) => (
        <Skeleton key={i} className="h-3.5" style={{ width: i === lines - 1 && lines > 1 ? "62%" : "100%" }} />
      ))}
    </div>
  );
}

/** Circle or rounded square, for avatars and logos. */
function SkeletonAvatar({ className }: { className?: string }) {
  return <Skeleton className={cn("size-9 shrink-0 rounded-full", className)} />;
}

/** List rows with an avatar, two text lines and a trailing value, 56px tall like the loaded rows. */
function SkeletonList({ rows = 4, className }: { rows?: number; className?: string }) {
  return (
    <div className={cn("divide-y divide-border", className)}>
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="flex h-14 items-center gap-3 px-4">
          <SkeletonAvatar />
          <div className="flex flex-1 flex-col gap-1.5">
            <Skeleton className="h-3.5 w-2/5" />
            <Skeleton className="h-3 w-3/5" />
          </div>
          <Skeleton className="h-3.5 w-14" />
        </div>
      ))}
    </div>
  );
}

/** Table body rows. Pass the column widths (any CSS width) so the shapes follow the real columns. */
function SkeletonTable({ rows = 5, columns = ["28%", "34%", "16%", "12%"], className }: { rows?: number; columns?: string[]; className?: string }) {
  return (
    <div className={cn("divide-y divide-border", className)}>
      {Array.from({ length: rows }, (_, r) => (
        <div key={r} className="flex h-11 items-center gap-4 px-4">
          {columns.map((w, c) => (
            <Skeleton key={c} className="h-3.5" style={{ width: w, opacity: 1 - ((r + c) % 3) * 0.12 }} />
          ))}
        </div>
      ))}
    </div>
  );
}

/** A KPI card: label, big number, small trend line. */
function SkeletonStat({ className }: { className?: string }) {
  return (
    <div className={cn("flex flex-col gap-3 rounded-lg border bg-card p-4", className)}>
      <Skeleton className="h-3 w-24" />
      <Skeleton className="h-7 w-32" />
      <Skeleton className="h-3 w-20" />
    </div>
  );
}

export { Skeleton, SkeletonGroup, SkeletonText, SkeletonAvatar, SkeletonList, SkeletonTable, SkeletonStat };

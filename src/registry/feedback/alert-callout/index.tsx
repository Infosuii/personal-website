// Alert / callout, adapted from shadcn/ui (MIT, https://github.com/shadcn-ui/ui,
// apps/v4/registry/new-york-v4/ui/alert.tsx). Changes: info / success / warning / danger variants on
// the soft status tokens, an icon per variant, a role that matches urgency (alert vs status), an
// optional action slot and an optional dismiss button.
import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { CircleCheckIcon, InfoIcon, OctagonXIcon, TriangleAlertIcon, XIcon } from "lucide-react";
import { cn } from "@/lib/utils";

const alertVariants = cva(
  "relative grid w-full grid-cols-[1rem_1fr] items-start gap-x-3 gap-y-1 rounded-lg border px-4 py-3 text-sm text-foreground",
  {
    variants: {
      variant: {
        info: "border-info/25 bg-info-soft [--alert-accent:var(--info)]",
        success: "border-success/25 bg-success-soft [--alert-accent:var(--success)]",
        warning: "border-warning/30 bg-warning-soft [--alert-accent:var(--warning)]",
        danger: "border-destructive/25 bg-destructive-soft [--alert-accent:var(--destructive)]",
      },
    },
    defaultVariants: { variant: "info" },
  },
);

type AlertVariant = NonNullable<VariantProps<typeof alertVariants>["variant"]>;

const icons: Record<AlertVariant, React.ComponentType<{ className?: string }>> = {
  info: InfoIcon,
  success: CircleCheckIcon,
  warning: TriangleAlertIcon,
  danger: OctagonXIcon,
};

type AlertProps = Omit<React.ComponentProps<"div">, "role"> &
  VariantProps<typeof alertVariants> & {
    /** Replace the default icon, or pass null to hide it. */
    icon?: React.ReactNode | null;
    /** Shows a dismiss button. Do not use for alerts the user must resolve. */
    onDismiss?: () => void;
    /**
     * Override the live-region role. Default: "alert" (assertive) for warning and danger, "status"
     * (polite) for info and success. Pass "none" for content that is present on load and static.
     */
    role?: "alert" | "status" | "none";
  };

function Alert({ className, variant = "info", icon, onDismiss, role, children, ...props }: AlertProps) {
  const v = variant ?? "info";
  const Icon = icons[v];
  const resolvedRole = role ?? (v === "danger" || v === "warning" ? "alert" : "status");
  return (
    <div
      data-slot="alert"
      data-variant={v}
      role={resolvedRole === "none" ? undefined : resolvedRole}
      className={cn(alertVariants({ variant: v }), onDismiss && "pr-11", className)}
      {...props}
    >
      {icon === null ? (
        <span aria-hidden />
      ) : (
        <span className="mt-0.5 text-(--alert-accent) [&_svg]:size-4" aria-hidden>
          {icon ?? <Icon />}
        </span>
      )}
      {children}
      {onDismiss && (
        <button
          type="button"
          onClick={onDismiss}
          aria-label="Dismiss"
          className="absolute top-2 right-2 inline-flex size-7 items-center justify-center rounded-md text-foreground/70 outline-none transition-colors duration-150 ease-standard hover:bg-foreground/10 hover:text-foreground focus-visible:outline-solid focus-visible:outline-2 focus-visible:outline-ring"
        >
          <XIcon className="size-4" aria-hidden />
        </button>
      )}
    </div>
  );
}

function AlertTitle({ className, ...props }: React.ComponentProps<"div">) {
  return <div data-slot="alert-title" className={cn("col-start-2 font-medium leading-5 tracking-tight", className)} {...props} />;
}

function AlertDescription({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="alert-description"
      className={cn("col-start-2 text-sm leading-relaxed text-foreground/80 [&_p]:leading-relaxed", className)}
      {...props}
    />
  );
}

/** Recovery action beside the message. Use a Button size="sm" variant="outline" inside. */
function AlertAction({ className, ...props }: React.ComponentProps<"div">) {
  return <div data-slot="alert-action" className={cn("col-start-2 mt-2 flex flex-wrap items-center gap-2", className)} {...props} />;
}

export { Alert, AlertTitle, AlertDescription, AlertAction, alertVariants };
export type { AlertVariant };

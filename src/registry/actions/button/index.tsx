// Button — adapted from shadcn/ui (MIT, https://github.com/shadcn-ui/ui,
// apps/v4/registry/new-york-v4/ui/button.tsx). Changes: theme tokens only (no raw white),
// self-contained focus outline, a `loading` state with spinner + aria-busy, and a 1px press.
import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { LoaderCircleIcon } from "lucide-react";
import { Slot } from "radix-ui";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  [
    "relative inline-flex shrink-0 cursor-pointer select-none items-center justify-center gap-2 rounded-md text-sm font-medium whitespace-nowrap",
    "transition-[color,background-color,border-color,box-shadow,transform] duration-150 ease-standard",
    "outline-none focus-visible:outline-solid focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring",
    "active:translate-y-px disabled:pointer-events-none disabled:opacity-50 aria-disabled:pointer-events-none",
    "aria-invalid:outline-solid aria-invalid:outline-2 aria-invalid:outline-destructive",
    "[&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-4",
    // While loading, the spinner takes the place of any leading icon so the width barely moves.
    "data-[loading=true]:[&>svg:not([data-spinner])]:hidden",
  ].join(" "),
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground shadow-raised hover:bg-primary/90",
        secondary: "bg-secondary text-secondary-foreground hover:bg-secondary/75",
        outline:
          "border border-input bg-background shadow-raised hover:bg-accent hover:text-accent-foreground",
        ghost: "hover:bg-accent hover:text-accent-foreground",
        destructive:
          "bg-destructive text-destructive-foreground shadow-raised hover:bg-destructive/90 focus-visible:outline-destructive",
        link: "h-auto px-0 text-primary underline decoration-primary/30 underline-offset-4 hover:decoration-primary active:translate-y-0",
      },
      size: {
        xs: "h-6 gap-1 rounded-sm px-2 text-xs has-[>svg]:px-1.5 [&_svg:not([class*='size-'])]:size-3",
        sm: "h-8 gap-1.5 px-3 has-[>svg]:px-2.5",
        default: "h-9 px-4 has-[>svg]:px-3",
        lg: "h-10 px-6 text-[0.9375rem] has-[>svg]:px-4",
        icon: "size-9",
        "icon-xs": "size-6 rounded-sm [&_svg:not([class*='size-'])]:size-3",
        "icon-sm": "size-8",
        "icon-lg": "size-10",
      },
    },
    defaultVariants: { variant: "default", size: "default" },
  },
);

type ButtonProps = React.ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    /** Render the single child element (e.g. a router Link) with button styles. */
    asChild?: boolean;
    /** Shows a spinner, sets aria-busy and blocks clicks. Keep the label; optionally change it. */
    loading?: boolean;
    /** Label to show while loading, e.g. "Saving…". Defaults to the normal children. */
    loadingText?: React.ReactNode;
  };

function Button({
  className,
  variant = "default",
  size = "default",
  asChild = false,
  loading = false,
  loadingText,
  disabled,
  children,
  onClick,
  ...props
}: ButtonProps) {
  const Comp = asChild ? Slot.Root : "button";
  const isIcon = typeof size === "string" && size.startsWith("icon");
  const content = loading && loadingText !== undefined && !isIcon ? loadingText : children;

  return (
    <Comp
      data-slot="button"
      data-variant={variant}
      data-size={size}
      data-loading={loading || undefined}
      aria-busy={loading || undefined}
      aria-disabled={asChild && (disabled || loading) ? true : undefined}
      disabled={asChild ? undefined : disabled || loading}
      onClick={loading ? (event: React.MouseEvent<HTMLButtonElement>) => event.preventDefault() : onClick}
      className={cn(buttonVariants({ variant, size }), loading && "cursor-progress", className)}
      {...props}
    >
      {loading && <LoaderCircleIcon data-spinner aria-hidden="true" className="animate-spin" />}
      <Slot.Slottable>{content}</Slot.Slottable>
    </Comp>
  );
}

export { Button, buttonVariants, type ButtonProps };

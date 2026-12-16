import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

/** Merge Tailwind classes; later classes win. Same helper shadcn/ui uses. */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

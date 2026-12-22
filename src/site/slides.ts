import type { State } from "./journey";

/** What the page needs from whatever is behind it. */
export type Driver = {
  go(to: number, cut?: boolean): void; next(): void; previous(): void;
  read(open: boolean, x?: number, y?: number): void; setInk(ink: boolean, x?: number, y?: number): void;
  setStill(still: boolean): void; setBusy(busy: boolean): void; focus(strip: number): void; gust(): void; dispose(): void;
};

/** Stands in where WebGL isn't available: the same stops as pictures. */
export class Slides implements Driver {
  private busy = false;
  private last = 0;
  constructor(private state: State, private readonly count: number, private readonly onState: (s: State) => void) { this.set({ ready: true }); }
  private set(next: Partial<State>) { this.state = { ...this.state, ...next }; this.onState(this.state); }
  go(to: number) { this.set({ stop: Math.min(this.count - 1, Math.max(0, to)), read: false }); }
  next() { this.go(this.state.stop + 1); }
  previous() { this.go(this.state.stop - 1); }
  read(open: boolean) { this.set({ read: open }); }
  setInk(ink: boolean) { this.set({ ink }); }
  setStill() {}
  setBusy(busy: boolean) { this.busy = busy; }
  focus() {}
  gust() {}
  onWheel(e: WheelEvent) {
    if (this.busy || this.state.read || Math.abs(e.deltaY) < 20 || e.timeStamp - this.last < 700) return;
    this.last = e.timeStamp;
    if (e.deltaY > 0) this.next(); else this.previous();
  }
  dispose() {}
}

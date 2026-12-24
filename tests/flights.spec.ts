import { expect, test } from "@playwright/test";
import { anywhere, flights } from "../src/island/flights";
import { stops as all } from "../src/site/stops";
import shores from "../src/shores.json" with { type: "json" };

/** The island that is drawn live, `npm run dev:island`. It has no scene for a place that was only ever filmed. */
const stops = all.filter(s => !s.project || "scene" in shores[s.shore as keyof typeof shores]);

// Lively, but never rough. Metres, degrees and seconds.
const most = { turn: 60, accel: 32, speed: 32 }, least = { speed: 11, climb: 5 };
type Bench = { plot(o: { from: number; to: number; seconds?: number; turnAt?: number }): string };

test("every flight moves, never jolts and keeps its guide in the picture", async ({ page }) => {
  test.setTimeout(240000);
  await page.goto(`http://127.0.0.1:5174/lab.html?stops=${stops.map(s => s.shore)}`);
  await page.waitForFunction(() => "ready" in window, null, { timeout: 120000 });
  const measure = async (o: Parameters<Bench["plot"]>[0]) => {
    const text = await page.evaluate(o => (window as unknown as Bench).plot(o), o);
    const [speed, turn, accel, climb] = text.match(/^peak ([\d.]+) m\/s, ([\d.]+) deg\/s, ([\d.]+) m\/s2 at [\d.]+s, climb ([\d.]+) m/)!.slice(1).map(Number);
    return { speed, turn, accel, climb, rows: text.split("\n").slice(1) };
  };
  for (let k = 0; k < stops.length - 1; k++) for (const [from, to] of [[k, k + 1], [k + 1, k]]) {
    const name = `${stops[from].name} to ${stops[to].name}`, { speed, turn, accel, climb, rows } = await measure({ from, to });
    expect.soft(turn, `${name}: turning`).toBeLessThan(most.turn);
    expect.soft(accel, `${name}: jolt`).toBeLessThan(most.accel);
    expect.soft(speed, `${name}: speed`).toBeLessThan(most.speed);
    expect.soft(speed, `${name}: speed`).toBeGreaterThan(least.speed);
    expect.soft(climb, `${name}: climb`).toBeGreaterThan(least.climb);
    // Once the guide has taken the lead it stays where you can follow it.
    const route = flights[`${stops[k].shore}>${stops[k + 1].shore}`] ?? anywhere, { lead } = to > from ? route.there : route.back;
    for (const row of rows) {
      const p = +row.match(/p([\d.]+)/)![1] - k, share = to > from ? p : 1 - p;
      if (share < lead.from + .14 || share > lead.to - .04) continue;
      const spot = row.match(/guide x(-?[\d.]+) y(-?[\d.]+)/);
      expect.soft(spot, `${name}: guide behind the camera, ${row}`).toBeTruthy();
      if (spot) { expect.soft(Math.abs(+spot[1]), `${name}: ${row}`).toBeLessThan(.9); expect.soft(Math.abs(+spot[2]), `${name}: ${row}`).toBeLessThan(.95); }
    }
  }
  // Changing your mind halfway is a banked turn, so it may pull harder, but it never snaps.
  for (const turnAt of [1.5, 3, 5, 8]) {
    const { turn, accel } = await measure({ from: 0, to: 1, turnAt, seconds: 20 });
    expect.soft(turn, `turning round at ${turnAt}s`).toBeLessThan(110);
    expect.soft(accel, `turning round at ${turnAt}s`).toBeLessThan(60);
  }
});

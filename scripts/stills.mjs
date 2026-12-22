// Photographs every stop for browsers without WebGL, plus the picture used in link previews.
// Needs a graphics card and the dev server: npm run dev, then npm run stills.
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { chromium } from "@playwright/test";

const root = join(import.meta.dirname, ".."), base = process.env.BASE_URL ?? "http://127.0.0.1:5173";
mkdirSync(join(root, "public/stills"), { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH, args: ["--use-angle=gl", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
await page.goto(`${base}/`);
await page.waitForFunction(() => document.querySelector("[data-ready=true]"), null, { timeout: 120000 });
await page.waitForTimeout(6000);
await page.addStyleTag({ content: ".site .bar, .site .acts { display: none !important } .site .opening { align-items: center !important; padding: 0 !important }" });
await page.waitForTimeout(300);
await page.screenshot({ path: join(root, "public/social.jpg"), type: "jpeg", quality: 88 });

await page.setViewportSize({ width: 1920, height: 1200 });
const shores = ["home", "beacons", "scaffold", "capital", "terraces", "riders", "college", "about"];
await page.goto(`${base}/lab.html?stops=${shores}`);
await page.waitForFunction(() => window.ready, null, { timeout: 120000 });
for (const ink of [false, true]) for (const [i, shore] of shores.entries()) {
  const data = await page.evaluate(([i, ink]) => {
    window.look({ page: i, w: 1920, h: 1200, warm: 200, ink });
    return document.querySelector("canvas").toDataURL("image/webp", .8);
  }, [i, ink]);
  const file = join(root, "public/stills", `${shore}${ink ? "-ink" : ""}.webp`), bytes = Buffer.from(data.split(",")[1], "base64");
  writeFileSync(file, bytes);
  console.log(shore, ink ? "ink" : "colour", Math.round(bytes.length / 1024), "KB");
}
await browser.close();

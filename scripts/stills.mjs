// Photographs every stop for browsers without WebGL, in colour and in ink, plus the picture used in link previews.
// Needs a graphics card and the dev server: npm run dev, then npm run stills. Names after it, as in npm run stills -- home about, photograph only those shores.
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { chromium } from "@playwright/test";

const root = join(import.meta.dirname, ".."), base = process.env.BASE_URL ?? "http://localhost:5173", only = process.argv.slice(2);
mkdirSync(join(root, "public/stills"), { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH, args: ["--use-angle=gl", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
/** Opens a stop and waits until its words, and the mist behind them, have come in. */
const open = async id => {
  await page.goto("about:blank");
  await page.goto(`${base}/#${id}`);
  await page.waitForFunction(() => document.querySelector("[data-ready=true]"), null, { timeout: 120000 });
  await page.waitForTimeout(6000);
};

await open("home");
await page.addStyleTag({ content: ".site .bar, .site .acts { display: none !important } .site .opening { align-items: center !important; padding: 0 !important }" });
await page.waitForTimeout(300);
await page.screenshot({ path: join(root, "public/social.jpg"), type: "jpeg", quality: 90 });

await page.setViewportSize({ width: 1920, height: 1080 });
const stops = await page.evaluate(() => import("/src/site/stops.ts").then(m => m.stops.map(({ id, shore }) => ({ id, shore }))));
for (const { id, shore } of stops) {
  if (only.length && !only.includes(shore)) continue;
  await open(id);
  for (const ink of [false, true]) {
    if (ink) { await page.getByText("Ink", { exact: true }).click(); await page.waitForTimeout(3000); }
    const words = await page.addStyleTag({ content: ".site > :not(canvas) { visibility: hidden !important }" });
    const photo = (await page.screenshot({ type: "png" })).toString("base64");
    await words.evaluate(style => style.remove());
    const data = await page.evaluate(async photo => {
      const picture = await createImageBitmap(await (await fetch(`data:image/png;base64,${photo}`)).blob()), sheet = new OffscreenCanvas(picture.width, picture.height);
      sheet.getContext("2d").drawImage(picture, 0, 0);
      return Array.from(new Uint8Array(await (await sheet.convertToBlob({ type: "image/webp", quality: .84 })).arrayBuffer()));
    }, photo);
    writeFileSync(join(root, "public/stills", `${shore}${ink ? "-ink" : ""}.webp`), Buffer.from(data));
    console.log(shore, ink ? "ink" : "colour", Math.round(data.length / 1024), "KB");
  }
  await page.evaluate(() => localStorage.clear());
}
await browser.close();

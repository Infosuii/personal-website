import { chromium, expect } from "@playwright/test";
import { mkdir, readFile } from "node:fs/promises";
import { join } from "node:path";

const root = join(import.meta.dirname, "..");
const catalogue = JSON.parse(await readFile(join(root, "content/projects.json"), "utf8"));
const projects = process.argv.slice(2).map(id => {
  const project = catalogue.find(p => p.id === id);
  if (!project?.shore) throw new Error(`Expected a project with an assigned shore: ${id}`);
  return project;
});
if (!projects.length) throw new Error("Usage: npm run art:review -- PROJECT_ID [...]");

const baseURL = "http://127.0.0.1:5173";
const folder = join(root, ".preview/art/review");
await mkdir(folder, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH });

async function capture(project, variant, width, height) {
  const page = await browser.newPage({ baseURL, viewport: { width, height }, reducedMotion: "reduce" });
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("console", m => {
    if (m.type() === "error" || m.text().includes("Missing painting:")) errors.push(m.text());
  });
  const fallback = variant === "static";
  if (fallback) {
    await page.addInitScript(() => {
      const get = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, ...args) {
        return type === "webgl2" ? null : get.call(this, type, ...args);
      };
    });
  }
  const painting = page.waitForResponse(response =>
    new URL(response.url()).pathname.endsWith(`/${project.shore}.webp`) &&
    response.request().resourceType() !== "script" && response.ok());
  await Promise.all([page.goto(`/#${project.id}`), painting]);
  await expect(page.locator("main")).toHaveAttribute("data-mode", fallback ? "fallback" : "ready");
  await expect(page.locator(".project-title")).toHaveText(project.title);
  await expect(page.locator(".book")).toHaveCSS("opacity", "1");
  await expect(page.locator(".loader")).toBeHidden();
  await expect(page.locator(".project-links a").first()).toBeInViewport();
  await page.waitForLoadState("networkidle");
  await page.evaluate(async () => {
    await document.fonts.ready;
    await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
  });
  const path = join(folder, `${project.id}-${variant}.jpg`);
  await page.screenshot({ path, quality: 94 });
  console.log(path);
  expect(errors).toEqual([]);
  await page.close();
}

try {
  for (const project of projects) {
    await capture(project, "desktop", 1920, 1080);
    await capture(project, "static", 1366, 768);
    await capture(project, "phone", 390, 844);
  }
} finally {
  await browser.close();
}

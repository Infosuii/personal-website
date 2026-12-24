import { existsSync } from "node:fs";
import { expect, test, type Page } from "@playwright/test";
import { projects } from "../src/projects";
import { address, grove, main, others, spot, stops } from "../src/site/stops";

const cv = "/Om-Dhande-CV.pdf";
const last = stops.length - 1;

async function ready(page: Page) {
  await expect(page.locator("main.site")).toHaveAttribute("data-ready", "true", { timeout: 60000 });
}
async function at(page: Page, id: string) {
  await expect(page.locator("main.site")).toHaveAttribute("data-moving", "false", { timeout: 25000 });
  // Somebody who sets off before the film of the way is here waits for it first.
  await expect(page.locator(`section.page[data-shown="true"] #${id}-title`)).toHaveCount(1, { timeout: 40000 });
  await expect(page.locator(`#${id}-title`)).toBeVisible();
}
/** Whether flights run here. Without a graphics card the site shows still scenes. */
const flies = (page: Page) => page.getByRole("button", { name: "Pause motion" }).count().then(Boolean);
const errors = (page: Page) => {
  const list: string[] = [];
  page.on("pageerror", e => list.push(e.message));
  page.on("console", m => { if (m.type() === "error") list.push(m.text()); });
  return list;
};

test("travels from the opening to the first project and back", async ({ page }) => {
  test.setTimeout(90000);
  const problems = errors(page);
  await page.goto("/");
  await ready(page);
  await at(page, "home");
  await page.getByRole("button", { name: "See my work" }).click();
  await at(page, main[0].id);
  await expect(page).toHaveURL(new RegExp(`#${main[0].id}$`));
  await expect(page.getByRole("listitem").getByRole("link", { name: main[0].title })).toHaveAttribute("aria-current", "step");
  await page.keyboard.press("ArrowUp");
  await at(page, "home");
  expect(problems).toEqual([]);
});

test("a flight can be turned round, or skipped by pressing on", async ({ page }) => {
  test.setTimeout(90000);
  await page.goto("/");
  await ready(page);
  test.skip(!await flies(page), "Still scenes");
  const site = page.locator("main.site");
  await page.keyboard.press("ArrowDown");
  await expect(site).toHaveAttribute("data-moving", "true");
  await page.waitForTimeout(3000);
  await page.keyboard.press("ArrowUp");
  await at(page, "home");
  await page.keyboard.press("ArrowDown");
  await page.waitForTimeout(1800);
  await page.keyboard.press("ArrowDown");
  await expect(site).toHaveAttribute("data-moving", "false", { timeout: 1500 });
  await at(page, main[0].id);
});

test("one push of the wheel moves one stop, however long it coasts", async ({ page }) => {
  test.setTimeout(90000);
  await page.goto("/");
  await ready(page);
  await page.mouse.move(900, 500);
  // The tail of a trackpad flick: dozens of shrinking events with no pause.
  for (let d = 120; d > 1; d *= .86) { await page.mouse.wheel(0, d); await page.waitForTimeout(12); }
  await at(page, main[0].id);
  await page.waitForTimeout(800);
  await expect(page).toHaveURL(new RegExp(`#${main[0].id}$`));
});

test("whoever keeps scrolling stops at a place only for a moment", async ({ page }) => {
  test.setTimeout(90000);
  await page.goto("/");
  await ready(page);
  test.skip(!await flies(page), "Still scenes");
  // A notch every tenth of a second, without ever letting go.
  await page.evaluate(() => { setInterval(() => dispatchEvent(new WheelEvent("wheel", { deltaY: 100, bubbles: true, cancelable: true })), 100); });
  await at(page, main[0].id);
  await expect(page.locator("main.site")).toHaveAttribute("data-moving", "true", { timeout: 6000 });
  await at(page, main[1].id);
});

test("a flight follows the scrolling, forwards and back", async ({ page }) => {
  test.setTimeout(90000);
  await page.goto("/");
  await ready(page);
  test.skip(!await flies(page), "Still scenes");
  await page.waitForFunction(() => (window as unknown as { world: { flies(from: number, to: number): boolean } }).world.flies(0, 1), null, { timeout: 30000 });
  await page.mouse.move(900, 500);
  const along = () => page.locator(".trail").evaluate(el => +getComputedStyle(el).getPropertyValue("--page"));
  const scroll = async (notches: number, by: number) => { for (let i = 0; i < notches; i++) { await page.mouse.wheel(0, by); await page.waitForTimeout(90); } };
  await scroll(6, 100);
  // Once the camera has caught up with the wheel it only drifts, somewhere on the way.
  await expect.poll(() => page.evaluate(() => (window as unknown as { journey: { ride?: { speed: number } } }).journey.ride?.speed), { timeout: 20000 }).toBeLessThan(.2);
  expect(await along()).toBeGreaterThan(.03);
  expect(await along()).toBeLessThan(.8);
  await scroll(12, -100);
  await at(page, "home");
  await scroll(30, 100);
  await at(page, main[0].id);
  await page.waitForTimeout(800);
  await expect(page).toHaveURL(new RegExp(`#${main[0].id}$`));
});

test("on an ordinary line a place opens with the full film", async ({ page }) => {
  test.setTimeout(60000);
  test.skip(!existsSync("src/film/full/capital.0"), "The full film isn't here");
  type Shown = { world?: { player: { top?: { fine: boolean; video?: unknown } } } };
  const shown = () => page.evaluate(() => { const top = (window as unknown as Shown).world?.player.top; return top?.video ? top.fine ? "full" : "light" : "still"; });
  await (await page.context().newCDPSession(page)).send("Network.emulateNetworkConditions", { offline: false, latency: 20, downloadThroughput: 4e6, uploadThroughput: -1 });
  // Not localhost, which always gets the full film.
  await page.goto("http://visitor.localhost:5173/#gambit");
  await ready(page);
  test.skip(!await flies(page), "Still scenes");
  test.skip(!await page.evaluate(async () => (await navigator.mediaCapabilities.decodingInfo({ type: "file", video: { contentType: 'video/mp4; codecs="av01.0.12M.10"', width: 2560, height: 1440, bitrate: 5e7, framerate: 60 } })).smooth), "Too much for this graphics card");
  // It may still be the picture dissolving into the film, but never the light copy.
  await expect.poll(shown, { timeout: 5000 }).not.toBe("still");
  expect(await shown()).toBe("full");
});

test("search opens any project, moves focus to it, and Back returns", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  await page.keyboard.press("/");
  const dialog = page.getByRole("dialog", { name: "All projects" }), field = dialog.getByRole("searchbox");
  await expect(field).toBeFocused();
  await expect(dialog.getByRole("link")).toHaveCount(projects.length);
  await field.fill("no-such-project-123");
  await expect(dialog.getByText("No projects match that.")).toBeVisible();
  await dialog.getByRole("button", { name: "Clear search" }).click();
  const target = others[0] ?? main[0];
  await field.fill(target.title);
  await field.press("Enter");
  await expect(dialog).toHaveCount(0);
  await at(page, target.id);
  await expect(page.locator(`#${target.id}-title`)).toBeFocused();
  await expect(page).toHaveURL(new RegExp(`#${target.id}$`));
  await page.goBack();
  await at(page, "home");
  await page.getByRole("button", { name: "Projects", exact: true }).click();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: "Projects", exact: true })).toBeFocused();
});

test("Look closer opens a write-up with its own address", async ({ page }) => {
  const project = main.find(p => p.technical)!;
  await page.goto(`/#${project.id}`);
  await ready(page);
  await at(page, project.id);
  await page.getByRole("button", { name: "Look closer" }).click();
  const sheet = page.getByRole("article", { name: `How ${project.title} works` });
  await expect(sheet).toBeVisible();
  await expect.poll(() => sheet.evaluate(el => el.contains(document.activeElement))).toBe(true);
  await expect(page).toHaveURL(new RegExp(`#${project.id}/notes$`));
  for (const s of project.technical!.sections) await expect(sheet.getByRole("heading", { name: s.title })).toBeAttached();
  await page.keyboard.press("Escape");
  await at(page, project.id);
  await expect(page.locator(`#${project.id}-title`)).toBeFocused();
  await page.goBack();
  await expect(sheet).toBeVisible();
  await page.reload();
  await ready(page);
  await expect(sheet).toBeVisible();
});

test("every other project can be read in the grove", async ({ page }) => {
  test.skip(!others.length, "Nothing beyond the main projects");
  await page.goto("/#more");
  await ready(page);
  await at(page, "more");
  const list = page.locator(".strips");
  await expect(list.getByRole("link")).toHaveCount(others.length);
  await list.getByRole("link", { name: others[0].title }).click();
  await at(page, others[0].id);
  await expect(page.getByRole("link", { name: /GitHub|Visit/ }).first()).toBeVisible();
  await page.keyboard.press("Escape");
  await at(page, "more");
  await expect(page).toHaveURL(/#more$/);
});

test("the gallery retries, plays clips on request and gives focus back", async ({ page }) => {
  const project = projects.find(p => p.slides.length > 1 && p.slides[0].video)!, [first, second] = project.slides, clips: string[] = [];
  page.on("request", r => { if (r.resourceType() === "media") clips.push(r.url()); });
  await page.route(`**${second.src}`, r => r.abort(), { times: 1 });
  await page.goto(`/#${project.id}`);
  await ready(page);
  await at(page, project.id);
  const open = page.locator('section.page[data-shown="true"]').getByRole("button", { name: "Gallery" });
  await open.click();
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByAltText(first.caption)).toBeVisible();
  expect(clips).toEqual([]);
  await dialog.getByRole("button", { name: "Play clip" }).click();
  await expect.poll(() => dialog.locator("video").evaluate((v: HTMLVideoElement) => v.muted && v.currentTime > 0)).toBe(true);
  await page.mouse.wheel(0, 400);
  await dialog.getByRole("button", { name: "Next screenshot" }).click();
  await dialog.getByRole("button", { name: "Retry image" }).click();
  await expect(dialog.getByAltText(second.caption)).toBeVisible();
  await dialog.getByRole("button", { name: "Zoom in" }).click();
  await expect.poll(() => dialog.locator('.image-pan[data-zoom="true"]').evaluate(el => el.scrollWidth > el.clientWidth)).toBe(true);
  await page.keyboard.press("Escape");
  await expect(dialog).toHaveCount(0);
  await expect(open).toBeFocused();
  await at(page, project.id);
});

test("About has the CV, the links and an address that can be copied", async ({ page }) => {
  await page.goto("/#about");
  await ready(page);
  await at(page, "about");
  const pdf = await page.request.get(cv);
  expect((await pdf.body()).subarray(0, 5).toString()).toBe("%PDF-");
  await expect(page.locator(`header a[href="${cv}"]`)).toBeVisible();
  await page.evaluate(() => Object.defineProperty(navigator, "clipboard", { value: undefined }));
  const shown = page.locator('section.page[data-shown="true"]');
  await shown.getByRole("button", { name: "Copy email address" }).click();
  expect(await page.evaluate(() => getSelection()?.toString())).toBe("omdhande@outlook.com");
  await shown.getByRole("button", { name: "Read more" }).click();
  const sheet = page.getByRole("article", { name: "A bit more about me" });
  await expect(sheet).toBeVisible();
  await sheet.getByRole("link", { name: main[0].title }).click();
  await at(page, main[0].id);
});

test("the look is remembered", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  const ink = page.getByRole("button", { name: "Ink" });
  await ink.click();
  await expect(ink).toHaveAttribute("aria-pressed", "true");
  await page.reload();
  await ready(page);
  await expect(ink).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator("html")).toHaveAttribute("data-look", "ink");
});

test("reduced motion keeps every stop but never flies, and rests when idle", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await ready(page);
  await expect(page.getByRole("button", { name: "Pause motion" })).toHaveCount(0);
  await page.keyboard.press("ArrowDown");
  await expect(page.locator(`#${main[0].id}-title`)).toBeVisible({ timeout: 4000 });
  await page.keyboard.press("End");
  await at(page, "about");
  await page.waitForTimeout(400);
  const frames = await page.evaluate(() => new Promise<number>(done => {
    const world = (window as unknown as { world: { render(v: unknown): void } }).world, draw = world.render.bind(world);
    let n = 0;
    world.render = v => { n++; draw(v); };
    setTimeout(() => done(n), 900);
  }));
  expect(frames).toBe(0);
});

test("phones get a short note and none of the scene", async ({ browser }) => {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const page = await context.newPage(), heavy: string[] = [];
  page.on("request", r => { if (/island|three|webp/.test(r.url())) heavy.push(r.url()); });
  await page.goto("/");
  await expect(page.getByText("isn’t designed for phones")).toBeVisible();
  await expect(page.getByRole("link", { name: "View CV" })).toHaveAttribute("href", cv);
  expect(heavy).toEqual([]);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await context.close();
});

test.describe("without WebGL", () => {
  test.beforeEach(({ page }) => page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = new Proxy(HTMLCanvasElement.prototype.getContext, {
      apply: (target, canvas, args) => args[0] === "webgl2" ? null : Reflect.apply(target, canvas, args),
    });
  }));

  /** Vite serves the catalogue as a module. Swap it inside this page only, never on disk. */
  async function withRows(page: Page, count: number, hash: string) {
    const rows = Array.from({ length: count }, (_, i) => ({ id: `sample-${i}`, title: `Sample ${i}`, url: `https://example.org/${i}`, category: "Software", summary: `A short description for sample ${i}.` }));
    await page.route("**/content/projects.json*", r => r.fulfill({ contentType: "text/javascript", body: `export default ${JSON.stringify(rows)}` }));
    await page.goto(`/${hash}`);
    await ready(page);
  }

  test("still pictures stand in for the scenes", async ({ page }) => {
    await page.goto("/");
    await ready(page);
    const picture = page.locator("img.still");
    await expect.poll(() => picture.evaluate((i: HTMLImageElement) => i.naturalWidth)).toBeGreaterThan(1000);
    for (let i = 1; i <= last; i++) {
      await page.keyboard.press("ArrowDown");
      await at(page, stops[i].id);
      await expect(picture).toHaveAttribute("src", `/stills/${stops[i].shore}.webp`);
      await expect.poll(() => picture.evaluate((i: HTMLImageElement) => i.naturalWidth)).toBeGreaterThan(1000);
    }
    await page.getByRole("button", { name: "Ink" }).click();
    await expect(picture).toHaveAttribute("src", /-ink\.webp$/);
  });

  test("150 projects fit in the grove and in search", async ({ page }) => {
    await withRows(page, 150, "#more");
    await expect(page.locator(".strips").getByRole("link")).toHaveCount(150);
    await page.keyboard.press("/");
    await page.getByRole("searchbox").fill("Sample 149");
    await page.keyboard.press("Enter");
    await at(page, "sample-149");
    await expect(page.locator('section.page[data-shown="true"]').getByRole("link", { name: "Visit" })).toHaveAttribute("href", "https://example.org/149");
  });

  test("an empty catalogue still leads to About", async ({ page }) => {
    await withRows(page, 0, "");
    await page.getByRole("button", { name: "See my work" }).click();
    await at(page, "about");
  });
});

test("addresses and stops agree with each other", () => {
  for (const [i, s] of stops.entries()) expect(spot(`#${s.id}`)).toEqual({ stop: i, pick: null, read: false });
  for (const p of others) {
    expect(spot(`#${p.id}`)).toMatchObject({ stop: grove, pick: p });
    expect(address(spot(`#${p.id}`))).toBe(`#${p.id}`);
  }
  expect(spot("#nowhere").stop).toBe(0);
  expect(spot("#work").stop).toBe(1);
  expect(main.length + others.length).toBe(projects.length);
});

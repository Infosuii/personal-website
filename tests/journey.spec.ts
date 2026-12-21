import { expect, test, type Locator, type Page } from "@playwright/test";
import { projects as catalogue } from "../src/projects";
import { crossingTime } from "../src/route";

async function atChapter(page: Page, chapter: string) {
  const main = page.locator("main");
  await expect(main).not.toHaveAttribute("data-mode", "loading");
  await expect(main).toHaveAttribute("data-chapter", chapter, {timeout: 12000});
  await expect(page.locator(`#${chapter} .copy, #${chapter} .book`)).toHaveCSS("opacity", "1", {timeout: 10000});
}

async function expectInBook(control: Locator) {
  await expect.poll(() => control.evaluate(el => {
    const frame = el.closest(".book")!.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    return r.top >= frame.top - 1 && r.bottom <= frame.bottom + 1 &&
      r.left >= 0 && r.right <= innerWidth && el.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2));
  })).toBe(true);
}

test("sail from the field, read one project at a time, and return from About", async ({ page }) => {
  // The opening, two project crossings and landing can exceed Playwright's 30s default.
  test.setTimeout(45000);
  const errors: string[] = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
  await page.goto("/");
  await atChapter(page, "home");
  await page.getByRole("link", { name: "Scroll to view work" }).click();
  await atChapter(page, "work");
  await expect(page.locator("audio, video")).toHaveCount(0);
  if (catalogue.length > 1) {
    const title = page.locator(".project-title");
    await expect(page.getByRole("article")).toHaveCount(1);
    await expect(title).toHaveText(catalogue[0].title);
    await page.getByRole("button", { name: "Next project" }).click();
    await expect(title).toHaveText(catalogue[1].title);
    await expect(page).toHaveURL(new RegExp(`#${catalogue[1].id}$`));
    await expectInBook(title);
    await page.keyboard.press("ArrowLeft");
    await expect(title).toHaveText(catalogue[0].title);
    await expect(page).toHaveURL(new RegExp(`#${catalogue[0].id}$`));
    await expectInBook(title);
    await page.getByRole("button", { name: "Project index" }).click();
    const index = page.getByRole("dialog");
    await expect(index.getByRole("link")).toHaveCount(catalogue.length);
    await expect(index.getByRole("link").locator("span:nth-child(2)")).toHaveText(catalogue.map(p => p.title));
    await index.getByRole("link").last().click();
    await expect(page.locator(".wind-sweep")).toBeVisible();
    await expect(title).toHaveText(catalogue.at(-1)!.title);
    await expect(page.getByRole("slider")).toHaveValue(String(catalogue.length));
  }
  await page.getByRole("button", { name: "Monochrome" }).click();
  await expect(page.locator(".cinema")).toHaveCSS("filter", /grayscale/);
  await page.getByRole("link", { name: "About", exact: true }).click();
  await atChapter(page, "about");
  await page.getByRole("link", { name: "Back to the field" }).click();
  await atChapter(page, "home");
  expect(errors).toEqual([]);
});

test("a second shortcut can reverse the wind without blocking navigation or replaying it on Back", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  await atChapter(page, "home");
  const main = page.locator("main");
  const home = page.getByRole("link", { name: "Om Dhande, home" });
  await page.getByRole("link", { name: "Get in touch" }).click();
  await expect(main).toHaveAttribute("data-wind", "forward");
  // An ordinary click can silently wait for a blocking transition to finish.
  expect(await home.evaluate(el => {
    const r = el.getBoundingClientRect();
    return el.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2));
  })).toBe(true);
  await home.click();
  await expect(main).toHaveAttribute("data-wind", "back");
  await atChapter(page, "home");
  await expect(page.locator(".wind-sweep")).toBeHidden();
  await expect(page).toHaveURL(/#home$/);
  await page.goBack();
  await atChapter(page, "about");
  await expect(main).not.toHaveAttribute("data-wind");
  await page.goForward();
  await atChapter(page, "home");
  await expect(main).not.toHaveAttribute("data-wind");
});

test("search from the field without loading the lake, then read a project on a small phone", async ({ page }) => {
  const project = catalogue.find(entry => entry.note && entry.slides.length);
  test.skip(!project, "No illustrated project with notes");
  await page.setViewportSize({ width: 320, height: 568 });
  await page.emulateMedia({ reducedMotion: "no-preference" });
  const paintings: string[] = [];
  page.on("request", request => {
    if (request.resourceType() !== "script" && /\/(ink|prints)\/.*\.webp/.test(request.url())) {
      paintings.push(request.url());
    }
  });
  await page.goto("/");
  await atChapter(page, "home");
  await page.getByRole("button", { name: "Projects", exact: true }).click();
  const index = page.getByRole("dialog", { name: "Project index" });
  await expect(index.locator("[aria-current]")).toHaveCount(0);
  const search = index.getByRole("searchbox");
  await search.fill(project!.title);
  expect(paintings).toEqual([]);
  await search.press("Enter");
  await expect(page.locator("main")).toHaveAttribute("data-wind", "forward");
  await expect(page.locator(".project-title:focus")).toHaveText(project!.title);
  await atChapter(page, "work");
  await expect(page).toHaveURL(new RegExp(`#${project!.id}$`));
  await page.getByRole("button", { name: "Read more" }).click();
  await expect(page.locator(".project-note")).toBeInViewport();
  await expectInBook(page.locator(".project-links a").first());
  await expectInBook(page.getByRole("button", { name: "Gallery" }));
  await page.getByRole("button", { name: "Less" }).click();
  await expectInBook(page.locator(".project-title"));
  await page.goBack();
  await atChapter(page, "home");
  await expect(page.locator("main")).not.toHaveAttribute("data-wind");
});

test("releasing the wheel partway through a crossing leaves one readable project", async ({ page }) => {
  test.skip(catalogue.length < 2, "No second stop");
  await page.goto("/#work");
  await atChapter(page, "work");
  test.skip(await page.locator("main").getAttribute("data-still") === "true", "Static navigation");
  const { width, height } = page.viewportSize()!;
  await page.mouse.move(width * .8, height * .6);
  // The field spans two project legs. Scroll 60% of one, then reverse.
  const leg = await page.locator("#home").evaluate(el => el.clientHeight / 2);
  const distance = Math.round(leg * .6);
  for (const direction of [1, -1]) {
    await page.mouse.wheel(0, direction * distance);
    await expect(page.locator(".book[data-washing]")).toBeVisible();
    const project = catalogue[direction === 1 ? 1 : 0];
    await expect(page.locator(".project-title")).toHaveText(project.title);
    await expect(page.getByRole("article")).toHaveCount(1);
    await expectInBook(page.locator(".project-links a").first());
    await expect(page).toHaveURL(new RegExp(`#${project.id}$`));
  }
});

test("a fast wheel flick can be braked before it turns the first page", async ({ page }) => {
  test.skip(catalogue.length < 3, "No projects to skip");
  await page.goto("/#work");
  await atChapter(page, "work");
  test.skip(await page.locator("main").getAttribute("data-still") === "true", "Static navigation");
  const { width, height } = page.viewportSize()!;
  await page.mouse.move(width * .8, height * .6);
  const washing = page.locator(".book[data-washing]");
  const start = performance.now();
  await page.mouse.wheel(0, height * 18);
  await expect(washing).toBeVisible();
  const crossingMs = crossingTime(1, 2) * 1000;
  expect(performance.now() - start).toBeGreaterThan(crossingMs * .2);
  await page.mouse.wheel(0, -height * .6);
  await expect(washing).toHaveCount(0);
  await expect(page.locator(".project-title")).toHaveText(catalogue[0].title);
  await expectInBook(page.locator(".project-links a").first());
});

test("pausing, rotating and resuming keep the boat at About", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/#about");
  await atChapter(page, "about");
  const pause = page.getByRole("button", { name: "Pause motion" });
  test.skip(!await pause.count(), "Static navigation");
  await pause.click();
  await expect(page.locator("main")).toHaveAttribute("data-still", "true");
  await expect(page).toHaveURL(/#about$/);
  await page.setViewportSize({ width: 844, height: 390 });
  await expect.poll(() => page.locator(".cinema canvas").evaluate((canvas: HTMLCanvasElement) =>
    canvas.width > canvas.height)).toBe(true);
  await page.getByRole("button", { name: "Play motion" }).click();
  await expect.poll(() => page.locator("#about").evaluate(el => Math.abs(el.getBoundingClientRect().top))).toBeLessThan(2);
  await expect(page).toHaveURL(/#about$/);
  await expect(page.getByRole("heading", { name: "About me" })).toBeVisible();
});

test("contact and CV stay accessible while reading About on a phone", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await atChapter(page, "home");
  const cv = page.getByRole("link", { name: "View CV" });
  const path = await cv.getAttribute("href");
  const pdf = await page.request.get(path!);
  expect(pdf.headers()["content-type"]).toContain("application/pdf");
  expect((await pdf.body()).subarray(0, 5).toString()).toBe("%PDF-");

  await page.getByRole("link", { name: "Get in touch" }).click();
  await atChapter(page, "about");
  await expect(page.locator("main")).not.toHaveAttribute("data-wind");
  const profile = page.getByRole("tabpanel", { name: "Profile" });
  await page.getByRole("button", { name: "More of this tab" }).click();
  await expect.poll(() => profile.evaluate(el => el.scrollTop)).toBeGreaterThan(0);
  await expect(page.getByRole("link", { name: "Download CV" })).toBeInViewport();
  await expect(page).toHaveURL(/#about$/);
  await page.getByRole("tab", { name: "Profile" }).focus();
  await page.keyboard.press("ArrowRight");
  await expect(page.getByRole("tabpanel", { name: "Highlights" })).toContainText("Cambridge Battlecode");
  await page.keyboard.press("ArrowRight");
  await expect(page.getByRole("tabpanel", { name: "Beyond code" })).toContainText("Ghost of Tsushima");
  await expect(page).toHaveURL(/#about$/);

  const address = page.getByRole("link", { name: "omdhande@outlook.com" });
  await expect(address).toHaveAttribute("href", "mailto:omdhande@outlook.com");
  // A visitor without clipboard permission should still be able to copy the selected address.
  await page.evaluate(() => {
    Object.defineProperty(navigator, "clipboard", { value: undefined });
  });
  await page.getByRole("button", { name: "Copy email address" }).click();
  expect(await page.evaluate(() => window.getSelection()?.toString())).toBe(await address.innerText());

  await page.setViewportSize({ width: 320, height: 568 });
  const download = page.getByRole("link", { name: "Download CV" });
  await expect(download).toHaveAttribute("href", path!);
  const downloading = page.waitForEvent("download");
  await download.click();
  const file = await downloading;
  expect(await file.failure()).toBeNull();
  await page.getByRole("link", { name: "Back to the field" }).click();
  await atChapter(page, "home");
});

test("gallery retry, slide changes and Escape return focus to the triggering project", async ({ page }) => {
  const project = catalogue.find(entry => entry.slides.length >= 2);
  test.skip(!project, "No multi-image gallery in this catalogue");
  const [first, second] = project!.slides;
  await page.route(`**${first.src}`, route => route.abort(), { times: 1 });
  await page.goto(`/#${project!.id}`);
  await atChapter(page, "work");
  const open = page.getByRole("button", { name: "Gallery" });
  await expectInBook(open);
  await open.click();
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("button", { name: "Retry image" }).click();
  await expect(dialog.getByAltText(first.caption)).toBeVisible();
  await page.keyboard.press("ArrowRight");
  await expect(dialog.getByAltText(second.caption)).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(dialog).toHaveCount(0);
  await expect(open).toBeFocused();
});

test("gallery loads clips on demand and resets playback and zoom when changing slides", async ({ page }) => {
  const project = catalogue.find(p => p.slides.length > 1 && p.slides[0].video);
  test.skip(!project, "No multi-slide gallery with a clip");
  const [poster, next] = project!.slides;
  const videos: string[] = [];
  page.on("request", r => { if (r.resourceType() === "media") videos.push(r.url()); });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto(`/#${project!.id}`);
  await atChapter(page, "work");
  await page.getByRole("button", { name: "Gallery" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByAltText(poster.caption)).toBeVisible();
  expect(videos).toEqual([]);
  await dialog.getByRole("button", { name: "Play clip" }).click();
  const video = dialog.locator("video");
  await expect(video).toHaveAttribute("src", poster.video!);
  await expect.poll(() => video.evaluate(v => v instanceof HTMLVideoElement && v.muted && v.currentTime > 0)).toBe(true);
  await dialog.getByRole("button", { name: "Next screenshot" }).click();
  await expect(video).toHaveCount(0);
  await expect(dialog.getByAltText(next.caption)).toBeVisible();
  await dialog.getByRole("button", { name: "Zoom in" }).click();
  const enlarged = dialog.locator('.image-pan[data-zoom="true"]');
  await expect.poll(() => enlarged.evaluate(el => el.scrollWidth > el.clientWidth)).toBe(true);
  await dialog.getByRole("button", { name: "Previous screenshot" }).click();
  await expect(dialog.getByAltText(poster.caption)).toBeVisible();
  await expect(enlarged).toHaveCount(0);
  await expect(video).toHaveCount(0);
  await dialog.getByRole("button", { name: "Play clip" }).click();
  await page.goto("/#about");
  await expect(dialog).toHaveCount(0);
  await atChapter(page, "about");
});

test("About compares scene layers without moving the camera or preloading the comparison", async ({ page }) => {
  const layers: string[] = [];
  page.on("request", r => { if (/-(before|after)\.webp$/.test(r.url())) layers.push(r.url()); });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/#about");
  await atChapter(page, "about");
  const trigger = page.getByRole("button", { name: "Behind this website" });
  expect(layers).toEqual([]);
  await trigger.click();
  const viewer = page.getByRole("dialog", { name: "Behind this website" });
  for (const tab of ["Maple", "Water", "Shore"]) {
    await viewer.getByRole("tab", { name: tab }).click();
    const pair = viewer.getByRole("tabpanel", { name: tab }).getByRole("img");
    await expect(pair).toHaveCount(2);
    await pair.evaluateAll(images => Promise.all(images.map(img => (img as HTMLImageElement).decode())));
    const slider = viewer.getByRole("slider");
    await slider.press("Home");
    await expect(slider).toHaveValue("0");
    await slider.press("ArrowRight");
    await expect(slider).toHaveValue("1");
    await expect(page).toHaveURL(/#about$/);
  }
  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
  await atChapter(page, "about");
});

test("reduced motion keeps search, keyboard browsing and direct links usable after rotation", async ({ page }) => {
  const last = catalogue.at(-1);
  test.skip(!last, "Empty catalogue");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto(`/#${last!.id}`);
  await atChapter(page, "work");
  await expect(page.locator(".leaf-trail, .stir")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Pause motion" })).toHaveCount(0);
  await page.setViewportSize({ width: 390, height: 844 });
  const title = page.locator(`#${last!.id} .project-title`);
  await expect(title).toHaveText(last!.title);
  await expectInBook(title);
  await page.keyboard.press("/");
  const field = page.getByRole("searchbox");
  await field.fill("no-such-project-123456789");
  await expect(page.getByText("No projects match your search.")).toBeVisible();
  await page.getByRole("button", { name: "Clear search" }).click();
  await field.fill(catalogue[0].title);
  await field.press("Enter");
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(page.locator(".project-title:focus")).toHaveText(catalogue[0].title);
  await expect(page.locator("[data-washing]")).toHaveCount(0);
  await expect(page).toHaveURL(new RegExp(`#${catalogue[0].id}$`));
  const index = page.getByRole("button", { name: "Projects", exact: true });
  await index.click();
  await page.keyboard.press("Escape");
  await expect(index).toBeFocused();
  await page.goBack();
  await expect(page.locator(".project-title")).toHaveText(last!.title);
});

test.describe("without WebGL", () => {
  test.beforeEach(async ({ page }) => {
    // Fail just the WebGL context request, leaving canvas images and other pages alone.
    await page.addInitScript(() => {
      HTMLCanvasElement.prototype.getContext = new Proxy(HTMLCanvasElement.prototype.getContext, {
        apply(target, canvas, args) {
          return args[0] === "webgl2" ? null : Reflect.apply(target, canvas, args);
        },
      });
    });
  });

  // Vite serves the catalogue as a JSON module. Swap it only inside this page,
  // never on disk, to exercise both boundary cases in a real browser.
  async function withRows(page: Page, count: number) {
    const rows = Array.from({ length: count }, (_, i) => ({
      id: `sample-${i}`, title: `Sample ${i}`, url: `https://example.org/${i}`,
      category: "Software", summary: `A short description for sample ${i}.`,
    }));
    await page.route("**/content/projects.json*", route => route.fulfill({
      contentType: "text/javascript", body: `export default ${JSON.stringify(rows)}`,
    }));
    await page.goto("/#work");
    await atChapter(page, "work");
    await expect(page.locator("main")).toHaveAttribute("data-mode", "fallback");
  }

  test("the index jumps to entry 150 without mounting 150 sheets or requiring new artwork", async ({ page }) => {
    await withRows(page, 150);
    await page.getByRole("button", { name: "Project index" }).click();
    await page.getByRole("searchbox").fill("Sample 149");
    await page.getByRole("link", { name: /Sample 149/ }).click();
    await expect(page.getByRole("heading", { name: "Sample 149" })).toBeVisible();
    await expect(page.locator("#work article")).toHaveCount(1);
    await expectInBook(page.getByRole("link", { name: "View project" }));
    await expect.poll(() => page.locator(".still-town").evaluate((img: HTMLImageElement) => img.naturalWidth)).toBeGreaterThan(0);
    await expect(page.getByRole("button", { name: "Gallery" })).toHaveCount(0);
    await page.keyboard.press("Home");
    await atChapter(page, "home");
    await expect(page.locator(".landscape")).toBeVisible();
  });

  test("empty collection still offers a route to About", async ({ page }) => {
    await withRows(page, 0);
    await expect(page.getByText("No projects published yet.")).toBeVisible();
    await page.locator("#work .empty a").click();
    await atChapter(page, "about");
  });
});

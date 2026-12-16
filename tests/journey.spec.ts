import { expect, test, type Locator, type Page } from "@playwright/test";
import { projects as catalogue } from "../src/projects";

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

test("releasing the wheel partway through a crossing leaves one readable project", async ({ page }) => {
  test.skip(catalogue.length < 2, "No second stop");
  await page.goto("/#work");
  await atChapter(page, "work");
  test.skip(await page.locator("main").getAttribute("data-still") === "true", "Static navigation");
  const { width, height } = page.viewportSize()!;
  await page.mouse.move(width * .8, height * .6);
  // Scroll just past halfway, then reverse before reaching the second stop.
  const distance = Math.round(height * 1.25);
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
  const index = page.getByRole("button", { name: "Project index" });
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

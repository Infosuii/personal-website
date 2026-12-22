import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";

const slide = { src: "/work/sample.webp", caption: "The first screen." };
const item = { id: "one", title: "One", category: "Game AI", url: "https://example.org/one", summary: "Play." };
const rich = { ...item, note: "A note.", status: "Fork", demo: "https://example.org/play", slides: [slide] };

function scratch(t, entries) {
  // Run a copy of the actual CLI; even its script-relative paths are isolated.
  const root = mkdtempSync(join(tmpdir(), "portfolio-projects-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  for (const dir of ["content", "scripts", "src", "public/work"]) mkdirSync(join(root, dir), { recursive: true });
  const cli = join(root, "scripts/projects.mjs");
  const file = join(root, "content/projects.json");
  const image = join(root, "public", slide.src);
  copyFileSync(new URL("../scripts/projects.mjs", import.meta.url), cli);
  writeFileSync(file, JSON.stringify(entries));
  writeFileSync(image, "fixture");
  writeFileSync(join(root, "src/shores.json"), JSON.stringify({ clocktower: { name: "The lookout" }, beacons: { name: "Signal fires", scene: true } }));
  const read = () => readFileSync(file, "utf8");
  const run = (...args) => spawnSync(process.execPath, [cli, ...args], { cwd: root, encoding: "utf8" });
  function ok(...args) {
    const result = run(...args);
    assert.equal(result.status, 0, result.stderr);
    return result.stdout;
  }
  function reject(...args) {
    const before = read();
    const result = run(...args);
    assert.equal(result.status, 1, `Expected failure: ${args.join(" ")}`);
    assert.match(result.stderr, /^projects: /);
    assert.equal(read(), before, `Unexpected write: ${args.join(" ")}`);
  }
  return { file, image, read, ok, reject };
}

test("add, edit, move and remove preserve other fields, records and images", t => {
  const { image, read, ok } = scratch(t, []);
  const two = { ...item, id: "two", title: "Two", url: "https://example.org/two" };
  assert.deepEqual(JSON.parse(ok("list", "--json")), []);
  ok("add", "--json", JSON.stringify(rich));
  ok("add", "two", "--title", two.title, "--category", two.category, "--url", two.url, "--summary", two.summary);
  ok("edit", "one", "--description", "Updated.");
  const updated = { ...rich, summary: "Updated." };
  assert.deepEqual(JSON.parse(ok("show", "one")), updated);
  ok("move", "two", "1");
  assert.deepEqual(JSON.parse(read()), [two, updated]);
  ok("move", "two", "2");
  ok("edit", "two", "--json", '{"demo":"https://example.org/try","description":"Try it."}');
  ok("edit", "two", "--clear", "demo");
  assert.deepEqual(JSON.parse(read()), [updated, { ...two, summary: "Try it." }]);
  ok("delete", "two");
  ok("remove", "one");
  assert.deepEqual(JSON.parse(read()), []);
  assert.equal(readFileSync(image, "utf8"), "fixture");
  ok("check");
});

test("a shore is optional, reusable and has to exist", t => {
  const { ok, read, reject } = scratch(t, [item]);
  assert.equal(ok("shores").trim(), "clocktower\tThe lookout\tno scene yet\nbeacons\tSignal fires\tscene");
  for (const shore of ["hills", "toString", "../work/sample", "https://example.org/ink"]) {
    reject("edit", "one", "--shore", shore);
  }
  ok("edit", "one", "--shore", "clocktower");
  ok("add", "--json", JSON.stringify({ ...item, id: "two", shore: "clocktower" }));
  ok("move", "two", "1");
  ok("edit", "one", "--clear", "shore");
  assert.deepEqual(JSON.parse(read()), [{ ...item, id: "two", shore: "clocktower" }, item]);
});

test("clips require a local poster and a separate, existing video file", t => {
  const { ok, reject, image, read } = scratch(t, [item]);
  const clip = { ...slide, video: "/work/replay.webm" };
  const patch = { linkLabel: "Public archive", slides: [clip] };
  reject("edit", "one", "--json", JSON.stringify(patch));
  writeFileSync(join(dirname(image), "replay.webm"), "video fixture");
  ok("edit", "one", "--json", JSON.stringify(patch));
  assert.deepEqual(JSON.parse(read()), [{ ...item, ...patch }]);
  reject("edit", "one", "--slides", JSON.stringify([{ video: clip.video, caption: "No still" }]));
  for (const video of [slide.src, null, "/work/../work/replay.webm", "https://example.org/clip.webm"]) {
    reject("edit", "one", "--slides", JSON.stringify([{ ...slide, video }]));
  }
});

test("a line, a result and a technical write-up are optional but must be complete", t => {
  const { ok, reject, read } = scratch(t, [item]);
  const result = { value: "41st in the world", label: "at its peak" };
  const technical = { intro: "It has a budget.", flow: [{ title: "Look", text: "It looks." }], sections: [{ title: "Fuel", text: "Enough." }], facts: [{ value: "240", label: "maps" }], stack: "C++20" };
  ok("edit", "one", "--line", "It plays by itself.", "--result", JSON.stringify(result), "--technical", JSON.stringify(technical));
  assert.deepEqual(JSON.parse(read()), [{ ...item, line: "It plays by itself.", result, technical }]);
  for (const bad of [{ value: "41st" }, { ...result, colour: "red" }, "41st", null]) reject("edit", "one", "--json", JSON.stringify({ result: bad }));
  for (const bad of [null, {}, { ...technical, flow: [] }, { ...technical, facts: [{ value: "240" }] }, { ...technical, stack: " " }, { ...technical, extra: 1 }]) reject("edit", "one", "--json", JSON.stringify({ technical: bad }));
  reject("edit", "one", "--line", " ");
  ok("edit", "one", "--clear", "technical");
  ok("check");
});

test("dry runs never write; positions can exceed two digits", t => {
  const many = Array.from({ length: 150 }, (_, i) => ({ ...item, id: `item-${i}` }));
  const { ok, read } = scratch(t, many);
  const before = read();
  ok("add", "--json", JSON.stringify(rich), "--dry-run");
  ok("add", "--id", item.id, "--title", item.title, "--category", item.category,
    "--url", item.url, "--description", item.summary, "--dry-run");
  ok("edit", "item-2", "--slides", JSON.stringify([slide]), "--dry-run");
  ok("move", "item-0", "150", "--dry-run");
  ok("delete", "item-2", "--dry-run");
  assert.equal(read(), before);
  ok("move", "item-0", "150");
  assert.deepEqual(JSON.parse(read()), [...many.slice(1), many[0]]);
});

test("invalid commands and payloads leave the catalogue byte-for-byte unchanged", t => {
  const { reject } = scratch(t, [rich]);
  for (const id of ["one", "home", "work", "about", "projects", "name", "project-search", "viewer", "Bad ID", "a--b"]) {
    reject("add", "--json", JSON.stringify({ ...item, id }));
  }
  reject("add", "two", "--title", "Missing fields");
  reject("move", "one", "0");
  reject("move", "one", "2");
  reject("remove", "unknown");
  reject("delete", "one", "extra");
  reject("remove", "one", "--dryrun");
  reject("edit", "one");
  reject("edit", "one", "--summry", "Oops");
  reject("edit", "one", "--clear", "title");
  reject("edit", "one", "--title", "This", "--title", "That");
  reject("edit", "one", "--summary", "This", "--description", "That");
  reject("edit", "one", "--summary", "This", "--json", '{"title":"That"}');
  reject("edit", "one", "--json", "{");
  for (const patch of [
    [], null, { id: "new" }, { summry: "Typo" }, { status: "Active" }, { summary: " " },
    { url: "javascript:alert(1)" }, { url: "https:///example.org" }, { url: "" }, { demo: "//example.org" },
    { url: "http://example.org" }, { url: "https://example.org/a b" }, { url: "https://bad..host" },
    { demo: "https://user@example.org" }, { slides: null }, { slides: [slide, slide] },
    { slides: [{ ...slide, caption: "" }] }, { slides: [{ ...slide, src: "/work/missing.webp" }] },
    { slides: [{ ...slide, src: "/work/../work/sample.webp" }] }, { slides: [{ ...slide, typo: true }] },
  ]) reject("edit", "one", "--json", JSON.stringify(patch));
});

test("bad manual edits block both check and writes", t => {
  const { reject, file } = scratch(t, []);
  for (const malformed of ["{", "{}", JSON.stringify([item, item]), JSON.stringify([{ ...item, url: null }])]) {
    writeFileSync(file, malformed);
    reject("check");
    reject("remove", "one");
  }
});

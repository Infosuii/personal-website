// npm run live -- ADDRESS [--all]: compares every file in dist/ with what that address serves. For right after a deployment.
// Of the film it only asks for the sizes, because it is almost two gigabytes. With --all it downloads that as well and compares every byte.
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";

const dist = join(import.meta.dirname, "../dist"), [given, all] = process.argv.slice(2), address = given?.replace(/\/+$/, "");
if (!/^https?:\/\/[^/]+$/.test(address ?? "") || !existsSync(join(dist, "index.html"))) {
  console.error(address ? "Build the site first: npm run build" : "npm run live -- https://omdhande.pages.dev");
  process.exit(1);
}
const files = readdirSync(dist, { recursive: true, withFileTypes: true }).filter(f => f.isFile() && f.name !== "_headers").map(f => relative(dist, join(f.parentPath, f.name)).split(sep).join("/")).sort();
const hash = data => createHash("sha256").update(data).digest("hex"), scripts = readFileSync(join(dist, "index.html"), "utf8").match(/\/assets\/[\w.-]+/g) ?? [], wrong = [], forgotten = [];
let done = 0, sized = 0;

/** What is wrong with one file, or nothing. Hosts add their own lines to a page, so a page only has to load the scripts of this build. */
async function compare(file) {
  const url = `${address}/${file === "index.html" ? "" : encodeURI(file)}`, { size } = statSync(join(dist, file));
  if (size > 2e6 && all !== "--all") {
    const { ok, headers } = await fetch(url, { method: "HEAD" }), length = headers.get("content-length");
    if (ok && +length === size) { sized++; return; }
  }
  const answer = await fetch(url), theirs = Buffer.from(await answer.arrayBuffer()), mine = readFileSync(join(dist, file));
  if (!answer.ok) return `answers ${answer.status}`;
  if (file === "index.html") return scripts.every(s => theirs.includes(s)) ? undefined : "is an older build";
  if (hash(theirs) !== hash(mine)) return theirs.includes('<div id="root">') ? "is missing, the start page comes instead" : `differs: ${theirs.length} bytes instead of ${mine.length}`;
  if (file.startsWith("assets/") && !answer.headers.get("cache-control")?.includes("immutable")) forgotten.push(file);
}
async function check(file) {
  let problem;
  // A line can drop, so a file gets three tries.
  for (let i = 0; i < 3; i++) { problem = await compare(file).catch(error => String(error.cause ?? error)); if (!problem) break; await new Promise(r => setTimeout(r, 1000)); }
  if (problem) wrong.push(`${file} ${problem}`);
  if (++done % 50 === 0) console.log(`${done} of ${files.length}`);
}
const waiting = [...files];
await Promise.all(Array.from({ length: 6 }, async () => { for (let f; (f = waiting.shift());) await check(f); }));
if (forgotten.length) console.log(`Browsers won't keep ${forgotten.length} files in assets/, so public/_headers isn't in use there.`);
console.log(wrong.length ? `${wrong.length} of ${files.length} files are wrong at ${address}:\n${wrong.sort().join("\n")}` : `All ${files.length} files are at ${address}: ${files.length - sized} compared byte for byte${sized ? `, ${sized} large ones by their size` : ""}.`);
process.exitCode = wrong.length ? 1 : 0;

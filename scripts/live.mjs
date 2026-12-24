// npm run live -- ADDRESS [--all]: compares every file in dist/ with what that address serves. For right after a deployment.
// Of the film it only looks at the size and the beginning of every part, because it is almost two gigabytes. With --all it downloads that as well and compares every byte.
import { createHash } from "node:crypto";
import { closeSync, existsSync, openSync, readdirSync, readFileSync, readSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";

const dist = join(import.meta.dirname, "../dist"), [given, all] = process.argv.slice(2), address = given?.replace(/\/+$/, "");
if (!/^https?:\/\/[^/]+$/.test(address ?? "") || !existsSync(join(dist, "index.html"))) {
  console.error(address ? "Build the site first: npm run build" : "npm run live -- https://omdhande.pages.dev");
  process.exit(1);
}
const start = await fetch(address, { signal: AbortSignal.timeout(20000) }).catch(error => ({ ok: false, status: error.cause ?? error }));
if (!start.ok) { console.error(`${address} doesn't answer: ${start.status}`); process.exit(1); }
const files = readdirSync(dist, { recursive: true, withFileTypes: true }).filter(f => f.isFile() && f.name !== "_headers").map(f => relative(dist, join(f.parentPath, f.name)).split(sep).join("/")).sort();
const hash = data => createHash("sha256").update(data).digest("hex"), scripts = readFileSync(join(dist, "index.html"), "utf8").match(/\/assets\/[\w.-]+/g) ?? [], wrong = [], forgotten = [];
let done = 0, brief = 0;

const kept = (file, answer) => { if (file.startsWith("assets/") && !answer.headers.get("cache-control")?.includes("immutable")) forgotten.push(file); };
/** Whether a large file has the right size and begins as it should. Cloudflare only tells the size with a real download, so that is broken off after its first piece. */
async function begins(url, file, size) {
  const stop = new AbortController(), answer = await fetch(url, { signal: stop.signal, headers: { "accept-encoding": "identity" } }), { value } = await answer.body.getReader().read(), mine = Buffer.alloc(value?.length ?? 0), open = openSync(join(dist, file));
  readSync(open, mine); closeSync(open); stop.abort();
  const right = answer.ok && +answer.headers.get("content-length") === size && mine.length > 0 && mine.equals(value);
  if (right) kept(file, answer);
  return right;
}
/** What is wrong with one file, or nothing. Hosts add their own lines to a page, so a page only has to load the scripts of this build. */
async function compare(file) {
  const url = `${address}/${file === "index.html" ? "" : encodeURI(file)}`, { size } = statSync(join(dist, file));
  if (size > 2e6 && all !== "--all" && await begins(url, file, size)) { brief++; return; }
  const answer = await fetch(url), theirs = Buffer.from(await answer.arrayBuffer()), mine = readFileSync(join(dist, file));
  if (!answer.ok) return `answers ${answer.status}`;
  if (file === "index.html") return scripts.every(s => theirs.includes(s)) ? undefined : "is an older build";
  if (hash(theirs) !== hash(mine)) return theirs.includes('<div id="root">') ? "is missing, the start page comes instead" : `differs: ${theirs.length} bytes instead of ${mine.length}`;
  kept(file, answer);
}
async function check(file) {
  let problem;
  // A line can drop, so a file that doesn't arrive gets three tries.
  for (let i = 0; i < 3; i++) {
    try { problem = await compare(file); break; } catch (error) { problem = `doesn't arrive: ${error.cause ?? error}`; await new Promise(r => setTimeout(r, 1000)); }
  }
  if (problem) wrong.push(`${file} ${problem}`);
  if (++done % 50 === 0) console.log(`${done} of ${files.length}`);
}
const waiting = [...files];
await Promise.all(Array.from({ length: 6 }, async () => { for (let f; (f = waiting.shift());) await check(f); }));
const nothing = await fetch(`${address}/assets/not-there.js`).catch(() => undefined);
if (nothing?.ok) console.log("A missing file gets the start page instead of a 404, so public/404.html isn't in use there. A browser could keep that page for a year.");
if (forgotten.length) console.log(`Browsers won't keep ${forgotten.length} files in assets/, so public/_headers isn't in use there.`);
console.log(wrong.length ? `${wrong.length} of ${files.length} files are wrong at ${address}:\n${wrong.sort().join("\n")}` : `All ${files.length} files are at ${address}: ${files.length - brief} compared byte for byte${brief ? `, ${brief} large ones by their size and beginning` : ""}.`);
process.exitCode = wrong.length ? 1 : 0;

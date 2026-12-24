// npm run film -- list | check | fetch: the film in full quality, in parts a host will take. It is far too large for git, so content/film.json says what belongs to it. fetch gets it from a release, if there is one.
import { createHash } from "node:crypto";
import { createReadStream, createWriteStream, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, statSync, writeFileSync } from "node:fs";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import { fileURLToPath } from "node:url";

const at = p => fileURLToPath(new URL(`../${p}`, import.meta.url)), folder = at("src/film/full/"), note = at("content/film.json");
const hash = async file => { const h = createHash("sha256"); for await (const part of createReadStream(file)) h.update(part); return h.digest("hex").slice(0, 16); };
const [what = "check", tag] = process.argv.slice(2), known = existsSync(note) ? JSON.parse(readFileSync(note, "utf8")) : { release: "", parts: {} };
const right = async (name, { bytes, sha }) => existsSync(folder + name) && statSync(folder + name).size === bytes && await hash(folder + name) === sha;

if (what === "list") {
  const parts = {};
  for (const name of readdirSync(folder).filter(n => /\.\d$/.test(n)).sort()) parts[name] = { bytes: statSync(folder + name).size, sha: await hash(folder + name) };
  writeFileSync(note, JSON.stringify({ release: tag ?? known.release, parts }, null, 1) + "\n");
  console.log(`${Object.keys(parts).length} parts, ${(Object.values(parts).reduce((n, p) => n + p.bytes, 0) / 1e6).toFixed(0)} MB, in content/film.json`);
} else if (what === "fetch" || what === "check") {
  const missing = [];
  for (const [name, p] of Object.entries(known.parts)) if (!await right(name, p)) missing.push([name, p]);
  if (!missing.length) console.log("The full film is here.");
  else if (what === "check") { console.log(`${missing.length} of ${Object.keys(known.parts).length} parts are missing. The site then shows the light copies.${known.release ? " npm run film -- fetch gets them." : ""}`); }
  else if (!known.release) { console.error("The full film isn't published anywhere. Without it the site shows the light copies."); process.exitCode = 1; }
  else {
    mkdirSync(folder, { recursive: true });
    const get = async ([name, p]) => {
      const answer = await fetch(`${known.release}/${name}`);
      if (!answer.ok) throw new Error(`${name}: ${answer.status}`);
      await pipeline(Readable.fromWeb(answer.body), createWriteStream(`${folder}${name}.new`));
      if (await hash(`${folder}${name}.new`) !== p.sha) throw new Error(`${name} did not arrive whole`);
      renameSync(`${folder}${name}.new`, folder + name);
    };
    for (let i = 0; i < missing.length; i += 4) { await Promise.all(missing.slice(i, i + 4).map(get)); console.log(`${Math.min(i + 4, missing.length)} of ${missing.length}`); }
  }
} else { console.error("npm run film -- list [RELEASE ADDRESS] | fetch | check"); process.exitCode = 1; }

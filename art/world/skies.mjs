// node skies.mjs: how bright the picture is behind the menu on every flight, left and right, four times a second. The page chooses light or dark words for its menu by it.
import { execFile } from "node:child_process";
import { readdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
const dir = process.env.CLIPS ?? fileURLToPath(new URL("../../src/film/clips/", import.meta.url)), W = 24, sides = [[1, 6], [16, 23]];
const linear = v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
const run = promisify(execFile), files = readdirSync(dir), flights = [...new Set(files.filter(f => /^\w+-\w+\.ivf\.\d$/.test(f)).map(f => f.slice(0, -6)))].sort();
const skies = Object.fromEntries(await Promise.all(flights.map(async f => {
  const { stdout: raw } = await run("ffmpeg", ["-v", "error", "-threads", "2", "-f", "ivf", "-i", `concat:${files.filter(p => p.startsWith(`${f}.ivf.`)).sort().map(p => dir + p).join("|")}`, "-vf", `fps=4,crop=iw:ih*.05:0:ih*.03,scale=${W}:1:flags=area,format=rgb24`, "-f", "rawvideo", "-"], { encoding: "buffer", maxBuffer: 1 << 24 });
  const at = (i, x) => { const o = (i * W + x) * 3; return .2126 * linear(raw[o]) + .7152 * linear(raw[o + 1]) + .0722 * linear(raw[o + 2]); };
  return [f, Array.from({ length: raw.length / 3 / W }, (_, i) => sides.map(([a, b]) => { let sum = 0; for (let x = a; x < b; x++) sum += at(i, x); return +(sum / (b - a)).toFixed(3); }))];
})));
writeFileSync(dir + "skies.json", `{\n${Object.entries(skies).map(([k, v]) => `  ${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(",\n")}\n}\n`);
console.log("skies", flights.length);

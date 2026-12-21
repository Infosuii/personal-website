import { cp, mkdir, mkdtemp } from "node:fs/promises";
import { join, resolve } from "node:path";
import { build, preview } from "vite";

const study = import.meta.dirname;
const project = resolve(study, "../..");
const scratch = join(project, ".preview");
await mkdir(scratch, { recursive: true });
const root = await mkdtemp(join(scratch, "ink-proof-"));

// Overlay the art before Vite fingerprints the compact, imported shorelines.
// Neither the normal dev server nor a release build sees these substitutions.
for (const path of ["src", "public", "content", "index.html", "package.json", "tsconfig.json", "vite.config.ts"]) {
  await cp(join(project, path), join(root, path), { recursive: true });
}
for (const path of ["src", "public"]) {
  await cp(join(study, path), join(root, path), { recursive: true });
}

await build({ root, logLevel: "warn" });
console.log("Study build:", join(root, "dist"));
const server = await preview({ root, preview: { host: "127.0.0.1", port: 4179 } });
server.printUrls();

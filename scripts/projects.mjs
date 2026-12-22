import { readFileSync, realpathSync, renameSync, statSync, unlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { parseArgs } from "node:util";

const root = join(import.meta.dirname, "..");
const file = join(root, "content", "projects.json");
const required = ["id", "title", "category", "url", "summary"];
const optional = ["line", "result", "technical", "note", "status", "slides", "demo", "shore", "linkLabel"];
const fields = [...required, ...optional];
const reserved = new Set([
  "root", "top", "main", "home", "name", "work", "work-heading", "about", "about-heading",
  "projects", "projects-heading", "projects-title", "project-count", "project-list", "project-search",
  "viewer", "viewer-title", "viewer-caption", "gallery", "gallery-title",
]);
const help = `Usage: npm run projects -- <command>
  list [--json]                 Show display order or the complete JSON array
  show ID                       Print one record as JSON
  shores                        List shores and whether each has a finished scene
  add ID --title T --category C --url URL --summary TEXT
  edit ID --description TEXT    Change only the supplied fields
  edit ID --clear FIELD         Remove an optional field
  move ID POSITION              Set final position, starting at 1
  remove ID | delete ID         Remove a record, never its files
  check                         Validate all records and local image paths
  help                          Show this guide

Add appends. Use --id ID instead of a positional ID on add if preferred.
Add/edit accept --description as --summary and optional --note, --status,
--shore, --linkLabel, --demo and --slides '[{"src":"/work/image.webp","caption":"..."}]'.
Slides may include a local "video" path (.webm or .mp4) alongside the still.
A main project's page also uses --line (one sentence) and --result '{"value":"..","label":".."}'.
--technical is the write-up behind Look closer, as JSON: intro, flow and sections
(lists of {"title","text"}), facts (a list of {"value","label"}) and stack.
Or pass --json '{...}' instead of field flags. IDs cannot be edited.
Append --dry-run to any write command to preview it without saving.`;

function ensure(ok, message) {
  if (!ok) throw new Error(message);
}

function parse(text, label) {
  try {
    return JSON.parse(text);
  } catch (error) {
    throw new Error(`${label}: invalid JSON: ${error.message}`);
  }
}

function checkKeys(record, allowed, label) {
  ensure(record && typeof record === "object" && !Array.isArray(record), `${label}: expected an object`);
  for (const key of Object.keys(record)) ensure(allowed.includes(key), `${label}: unknown field "${key}"`);
}

function text(value, label) {
  ensure(typeof value === "string" && value.trim(), `${label}: expected non-empty text`);
}

function words(record, keys, label) {
  checkKeys(record, keys, label);
  for (const key of keys) text(record[key], `${label}.${key}`);
}

function link(value, label) {
  const url = typeof value === "string" ? URL.parse(value) : null;
  // URL parsing alone repairs missing slashes, whitespace and backslashes.
  const valid = url && /^https:\/\/[^/?#@:]+(?::\d+)?(?:[/?#]|$)/i.test(value)
    && !/[\s\\\x00-\x1f\x7f]|%(?![\da-f]{2})/i.test(value)
    && url.hostname.includes(".")
    && url.hostname.split(".").every(part => /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(part));
  ensure(valid, `${label}: expected an absolute HTTPS URL without credentials`);
}

const shores = () => parse(readFileSync(join(root, "src", "shores.json"), "utf8"), "src/shores.json");

function gallery(slides, id) {
  ensure(Array.isArray(slides), `${id}.slides: expected an array`);
  const seen = new Set();
  for (const [i, slide] of slides.entries()) {
    const label = `${id}.slides[${i}]`;
    checkKeys(slide, ["src", "caption", "video"], label);
    text(slide.caption, `${label}.caption`);
    const { src } = slide;
    for (const key of ["src", "video"]) {
      if (key === "video" && !(key in slide)) continue;
      const asset = slide[key];
      const extension = key === "video" ? /\.(?:webm|mp4)$/i : /\.(?:avif|gif|jpe?g|png|webp)$/i;
      ensure(typeof asset === "string" && /^\/work\/(?:[\w-]+\/)*[\w-]+\.\w+$/.test(asset) && extension.test(asset),
        `${label}.${key}: expected a local ${key === "video" ? "video" : "image"} under /work/`);
      const path = join(root, "public", asset);
      const stat = statSync(path, { throwIfNoEntry: false });
      ensure(stat?.isFile() && stat.size && realpathSync(path) === path,
        `${label}.${key}: missing, empty or linked file public${asset}`);
    }
    ensure(!seen.has(src), `${label}: duplicate image ${src}`);
    seen.add(src);
  }
}

function validate(projects) {
  ensure(Array.isArray(projects), "content/projects.json must be an array");
  const ids = new Set();
  for (const [i, project] of projects.entries()) {
    const label = `projects[${i}]`;
    checkKeys(project, fields, label);
    for (const key of required) text(project[key], `${label}.${key}`);
    const { id, slides = [] } = project;
    ensure(/^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/.test(id), `${label}.id: use a lowercase slug starting with a letter`);
    ensure(!reserved.has(id), `${id} is reserved for site navigation`);
    ensure(!ids.has(id), `Duplicate project id: ${id}`);
    ids.add(id);
    link(project.url, `${id}.url`);
    if ("linkLabel" in project) text(project.linkLabel, `${id}.linkLabel`);
    if ("demo" in project) link(project.demo, `${id}.demo`);
    for (const key of ["note", "line"]) if (key in project) text(project[key], `${id}.${key}`);
    if ("result" in project) words(project.result, ["value", "label"], `${id}.result`);
    if ("technical" in project) {
      const label = `${id}.technical`, { intro, flow, sections, facts, stack } = project.technical ?? {};
      checkKeys(project.technical, ["intro", "flow", "sections", "facts", "stack"], label);
      text(intro, `${label}.intro`);
      text(stack, `${label}.stack`);
      for (const [name, list, keys] of [["flow", flow, ["title", "text"]], ["sections", sections, ["title", "text"]], ["facts", facts, ["value", "label"]]]) {
        ensure(Array.isArray(list) && list.length, `${label}.${name}: expected a list`);
        list.forEach((entry, n) => words(entry, keys, `${label}.${name}[${n}]`));
      }
    }
    if ("shore" in project) ensure(typeof project.shore === "string" && Object.hasOwn(shores(), project.shore), `${id}.shore: choose one from "projects -- shores"`);
    if ("status" in project) {
      ensure(["Fork", "Deprecated"].includes(project.status), `${id}.status: use Fork or Deprecated`);
    }
    gallery(slides, id);
  }
}

function payload(json, flags) {
  ensure(json === undefined || !Object.keys(flags).length, "Use --json or field flags, not both");
  for (const key of ["slides", "result", "technical"]) if (key in flags) flags[key] = parse(flags[key], `--${key}`);
  const data = json === undefined ? flags : parse(json, "--json");
  checkKeys(data, [...fields, "description"], "Input");
  if ("description" in data) {
    ensure(!("summary" in data), "Use summary or description, not both");
    data.summary = data.description;
    delete data.description;
  }
  return data;
}

const format = value => JSON.stringify(value, null, 2);

function save(projects, original) {
  // Exclusive staging file: do not overwrite another agent's in-flight edit.
  const staging = `${file}.tmp`;
  writeFileSync(staging, `${format(projects)}\n`, { flag: "wx" });
  try {
    ensure(readFileSync(file, "utf8") === original, "Catalogue changed; re-read it and retry");
    renameSync(staging, file);
  } catch (error) {
    unlinkSync(staging);
    throw error;
  }
}

function run([command = "help", ...args]) {
  if (command === "delete") command = "remove";
  if (command === "--help" || command === "-h") command = "help";
  const arity = { help: 0, list: 0, shores: 0, check: 0, show: 1, add: 0, edit: 1, move: 2, remove: 1 };
  ensure(Object.hasOwn(arity, command), `Unknown command "${command}". Run npm run projects -- help`);
  const options = {};
  if (["add", "edit", "move", "remove"].includes(command)) options["dry-run"] = { type: "boolean" };
  if (command === "list") options.json = { type: "boolean" };
  if (command === "edit") options.clear = { type: "string" };
  if (command === "add" || command === "edit") {
    for (const key of [...fields, "description", "json"]) options[key] = { type: "string" };
  }
  const { values, positionals, tokens } = parseArgs({ args, options, allowPositionals: true, tokens: true });
  ensure(tokens.filter(t => t.kind === "option").length === Object.keys(values).length, "Pass each option only once");
  ensure(positionals.length === arity[command] || (command === "add" && positionals.length === 1),
    `Wrong arguments for ${command}. Run npm run projects -- help`);
  if (command === "help") return help;
  if (command === "shores") {
    return Object.entries(shores()).map(([id, { name, scene }]) => `${id}\t${name}\t${scene ? "scene" : "no scene yet"}`).join("\n");
  }

  const original = readFileSync(file, "utf8");
  const projects = parse(original, "content/projects.json");
  validate(projects);
  const { "dry-run": dry, json, clear, ...flags } = values;
  const [id, position] = positionals;
  if (command === "check") return `OK: ${projects.length} projects validated.`;
  if (command === "list") {
    if (json) return format(projects);
    return projects.map((p, i) => `${i + 1}\t${p.id}\t${p.title}\t${p.category}`).join("\n") || "No projects.";
  }
  const index = projects.findIndex(p => p.id === id);
  ensure(command === "add" || index >= 0, `Unknown project "${id}"`);
  if (command === "show") return format(projects[index]);

  let result;
  if (command === "remove") {
    projects.splice(index, 1);
    result = `remove ${id}`;
  } else if (command === "move") {
    ensure(/^[1-9]\d*$/.test(position) && Number(position) <= projects.length, `Position must be 1–${projects.length}`);
    const [project] = projects.splice(index, 1);
    projects.splice(Number(position) - 1, 0, project);
    result = `move ${id} to ${position}`;
  } else {
    const data = payload(json, flags);
    if (command === "add") {
      ensure(id === undefined || !("id" in data), "Specify the id only once");
      projects.push(id === undefined ? data : { id, ...data });
    } else {
      ensure(!("id" in data), "Project ids cannot be edited");
      ensure(Object.keys(data).length || clear !== undefined, "Provide at least one field to edit");
      if (clear !== undefined) {
        ensure(optional.includes(clear) && !(clear in data), `--clear must name an unmodified optional field: ${optional.join(", ")}`);
        delete projects[index][clear];
      }
      projects[index] = { ...projects[index], ...data };
    }
    result = `${command} ${id ?? data.id}\n${format(command === "add" ? projects.at(-1) : projects[index])}`;
  }
  validate(projects);
  if (!dry) save(projects, original);
  return `${dry ? "Dry run (not saved)" : "Saved"}: ${result}`;
}

try {
  console.log(run(process.argv.slice(2)));
} catch (error) {
  console.error(`projects: ${error.message}`);
  process.exitCode = 1;
}

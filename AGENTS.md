# Editing the portfolio

`content/projects.json` is the only project catalogue. It is a JSON array in
display order. The site derives numbering and count from it. Never change React,
`src/projects.ts`, CSS, artwork or a generated build to update a project.

## From the project root

```sh
npm run projects -- help
npm run projects -- list
npm run projects -- show gambit
npm run projects -- shores
npm run projects -- edit gambit --description 'New project description.' --dry-run
```

Use `--dry-run` on any write to validate and preview it. Drop that flag to save.
For machine-readable output use `npm run --silent projects -- list --json` or
`npm run --silent projects -- show gambit`. Example lifecycle (replace sample data):

```sh
npm run projects -- add tide-clock --title 'Tide Clock' --category 'Data viz' \
  --url 'https://example.org/tide-clock' --summary 'Compare the next high tides at two ports.'
npm run projects -- edit tide-clock --description 'Compare high tides at three ports.'
npm run projects -- edit tide-clock --shore village
npm run projects -- edit tide-clock --json '{"note":"Uses local time.","demo":"https://example.org/tides"}'
npm run projects -- edit tide-clock --clear note
npm run projects -- move tide-clock 2
npm run projects -- remove tide-clock
npm run projects -- check
```

- `add` appends. `move` uses the final, 1-based position. `remove` (alias
  `delete`) removes only the record. Keep the repository and image files.
  An empty catalogue (`[]`) still lets visitors reach About.
- `add` and `edit` take field flags **or** `--json '{...}'`. For `add`, supply the
  ID positionally, via `--id`, or inside the JSON, once. `edit` takes a patch:
  omitted fields stay intact. `description` is a CLI alias for `summary`, not a
  second field. Use `--clear` for one optional field. If another edit is in
  progress, read the current record again before retrying.
- Required: stable `id` (unique lowercase slug starting with a letter, e.g.
  `tide-clock`; not a site anchor), `title`, short `category`, `url`, and a
  nonempty `summary`. IDs are deep links: don't rename them when changing titles.
  For example, Futures Trading keeps `#stealth` and Self Driving Car keeps `#freenove`.
- Optional: `note`, `status` (`Fork` or `Deprecated`), `demo`, `shore` and `slides`.
  Use absolute HTTPS links without credentials for `url` and `demo`. Validation
  is offline; confirm the actual destinations from the supplied project information.
- Omit `shore` to pick an illustration automatically from the project text or ID.
  Use a name from `npm run projects -- shores` to pin an illustration to a record,
  or `--clear shore` to restore automatic selection. Multiple projects can share
  a shore. A new project never needs its own scene.
- Galleries need no code. Put screenshots under `public/work/` first. Set the
  complete ordered array, e.g. `--slides '[{"src":"/work/tides.webp","caption":"High tides in Portsmouth."}]'`.
  Use simple filenames (letters, digits, `_`, `-`; WebP, PNG, JPEG, AVIF or GIF).
  Paths are explicit, not derived from the ID or index. Omit `slides` or use
  `[]` for no gallery. Never delete assets as a side effect.

## Check the result

For bulk edits, change the JSON directly and keep unrelated records in their
original order. Run `npm run projects -- check` after any edit. Check the diff
for unintended changes, then open `/#<id>` locally to check the title, links and
gallery. `npm run build` validates the catalogue before compiling the site.

`npm run test:projects` exercises the CLI in temporary directories without using
the real catalogue. `npm run test:journey` checks the browser flow, including
an empty catalogue and a 150-project fixture. See [README.md](README.md) for
Chromium setup.

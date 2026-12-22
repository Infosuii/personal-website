# Editing the portfolio

`content/projects.json` is the only project catalogue: a JSON array in display
order. To change a project, edit that file and nothing else.

- The **first six** projects are the main ones. Each gets its own stop once its
  `shore` has a finished 3D scene (`npm run projects -- shores` shows which).
- **Everything else** appears by itself in the bamboo grove ("More") and in search.
  A main project without a scene waits there too, so new projects are never lost.
- The top row of the grove is a placeholder for a new quant project: the `.kept` row in
  `src/site/Site.tsx` and the blank first entry of `strips` in `src/site/stops.ts`. When
  the project arrives, remove that row and that entry, keep the rest of `strips`, and
  drop the `+ 1` from the `focus` calls in `Site.tsx` that skip the blank.

## The project tool

```sh
npm run projects -- help
npm run projects -- list
npm run projects -- show gambit
npm run projects -- edit gambit --line 'One sentence for the main page.' --dry-run
npm run projects -- add tide-clock --title 'Tide Clock' --category 'Data viz' \
  --url 'https://example.org/tide-clock' --summary 'Compare the next high tides at two ports.'
npm run projects -- move tide-clock 2
npm run projects -- edit tide-clock --clear note
npm run projects -- remove tide-clock
npm run projects -- check
```

- `--dry-run` previews any write. For machine-readable output add `--silent` after
  `npm run`, then `list --json` or `show ID`.
- Required: `id` (a unique lowercase slug, used in links, so never rename one),
  `title`, a short `category`, `url` and `summary`.
- Optional: `line` (one sentence for the page), `result` (`{"value","label"}`, one
  big number or prize), `technical` (the write-up behind Look closer), `note`,
  `status` (`Fork` or `Deprecated`), `demo`, `shore`, `slides`, `linkLabel`.
- `technical` needs `intro`, `flow` and `sections` (lists of `{"title","text"}`),
  `facts` (`{"value","label"}`) and `stack`. Take every number from the project's own
  repository, and say what a test did and didn't show.
- `edit` changes only the fields you pass. `remove` never deletes images.
- Gallery images live in `public/work/`. Pass the full ordered `slides` array, e.g.
  `[{"src":"/work/tides.webp","caption":"High tides in Portsmouth."}]`. A slide can add
  `"video":"/work/clip.webm"`. Clips only load when someone presses play.
- Claudhino after v5, Hack Design and Hack Ideas are private. Describe them only as far
  as the public v5 README does.

Run `npm run projects -- check` after any edit, then open `/#<id>` to look at it.

## Adding a scene

A scene is one file in `src/island/places/`, listed in `places/index.ts`, plus
`"scene": true` in `src/shores.json` (`"dark": true` if the sky needs light words).
Copy the closest existing scene. `src/island/flights.ts` says how to fly there and
which guide to follow. Then:

1. `npm run dev` and open `/lab.html?stops=home,<shore>`. In the console,
   `look({page: 1, w: 1440, h: 900})` draws a frame and `plot({from: 0, to: 1})`
   prints how fast the camera moves and where the guide sits in the picture.
2. `npm run test:site` fails if a flight jolts, loses its guide, turns faster than 60
   degrees a second or barely moves. Om has turned down both extremes: nearly 200
   degrees a second felt violent and 25 felt lifeless.
3. Add the shore to `shores` in `scripts/stills.mjs`. Then, with the dev server running
   and `CHROME_PATH` set, `npm run stills` photographs every listed stop for browsers
   without WebGL.

Models and leaves come from Python scripts in `art/island/` that run in headless
Blender. See the README.

## Before you finish

`npm run build` checks the catalogue and types. `npm test` runs the tool's tests and
the browser tests. For the browser tests set `CHROME_PATH` to a Chromium with WebGL.
There is no phone version on purpose: phones get a short note with contact links.

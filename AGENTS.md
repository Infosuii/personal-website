# Editing the portfolio

`content/projects.json` is the only project catalogue: a JSON array in display
order. To change a project, edit that file and nothing else.

- The **first six** projects are the main ones. Each gets its own stop once its
  `shore` is filmed (`filmed` in `src/film/on.ts` lists those places).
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

## Adding a place

A place is modelled and filmed in Blender. `art/world/README.md` describes every step, and
`publish.sh` puts the finished clips in `src/film/clips/` and the place in `filmed`. Then:

1. `npm run dev` and scroll into the place and back out. The camera should stay calm and
   cinematic, and every flight follows something else or crosses over in another way.
   Home to DOOMSDAY sets the pace: about 13 metres and 20 degrees a second. Om has turned
   down both extremes: nearly 200 degrees a second felt violent and 25 felt lifeless.
2. With the dev server running and `CHROME_PATH` set, `npm run stills` photographs every
   stop in colour and in ink, for browsers without WebGL, and the picture for link previews.

`npm run dev:island` opens the version before the film, which was drawn live. It isn't on
the site any more, so leave `src/island/places/` and `scene` in `src/shores.json` alone.
The film still uses the ink and a few helpers from `src/island/`.

## Before you finish

`npm run build` checks the catalogue and types. `npm test` runs the tool's tests and
the browser tests. For the browser tests set `CHROME_PATH` to a Chromium with WebGL.
There is no phone version on purpose: phones are told that the site isn't designed for
them, and get the contact links. After a deployment, `npm run live -- ADDRESS` compares
what the address serves with `dist/`.

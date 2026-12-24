# Om Dhande

My portfolio, at [omdhande.pages.dev](https://omdhande.pages.dev/). It's one island
drawn in Three.js. You start under a red maple and scroll from project to project,
following something each time: an eagle, an ember, a letter, a koi, a swallow.

![Om Dhande's name beside a red maple in a field of silver grass](public/social.jpg)

Each main project has a scene that acts out what it does. DOOMSDAY's signal fires
stand at the heights of its ladder ranks, and Jane Avenue's river carries 2,000
lanterns for its 2,000 simulations. **Look closer** turns the scene into an ink
drawing beside a technical write-up. **Ink** at the top right redraws the whole site.

| Do this | To |
|---|---|
| Scroll, arrow keys or space | Fly to the next stop. Go the other way to turn round, or press on to skip the flight |
| `/` | Search every project |
| Escape | Close whatever is open |

## Run it

Node.js 22.12 or later.

```sh
npm ci
npm run dev
```

Every project has its own address, such as `/#gambit`. Add `/notes` for its write-up.

## Edit the projects

[content/projects.json](content/projects.json) holds all of them, in order. The first
six can have a scene of their own and the rest go to the bamboo grove.

```sh
npm run projects -- list
npm run projects -- edit gambit --line 'A new sentence.' --dry-run
npm run projects -- help
```

[AGENTS.md](AGENTS.md) covers every field, and how to add a scene. The About page is in
`src/site/about.tsx`. To update the CV, replace `public/Om-Dhande-CV.pdf`.

## How it works

- `src/site/` is the page: the words, search, keyboard and scrolling.
- `src/island/` is the world. `land.ts` raises the island on the graphics card,
  `grass.ts` grows it, `places/` dresses each stop and `guide.ts` plans the flights.
- `breeze.ts` turns gusts into springs on the graphics card. Grass, flowers, branches and
  lanterns lean from it and swing back, and `cloth.ts` hangs the banners as real cloth.
- `ink.ts` paints the Ink look in a few passes: it finds which way each form runs, lays
  strokes along it, then adds washes, brush line and paper.
- Each flight is worked out in advance as one smooth line, with a different one for the
  way back. A test measures them and fails if the camera jolts, loses its guide or
  barely moves.
- Everything loads, compiles and is drawn once behind the loading screen, which also
  times a few frames to choose a level of detail. File names contain a hash and
  `public/_headers` lets browsers keep them, so a second visit downloads very little.
- With reduced motion, or no graphics card, the scenes stand still. Without WebGL the
  pictures in `public/stills/` take over. Phones get a short note with contact links.

The grass follows Eric Wohllaib's 2021 GDC talk on *Ghost of Tsushima*, which is also
where the idea of following the wind comes from.

## Test and deploy

```sh
npm run test:projects
CHROME_PATH=/path/to/chromium npm run test:site
npm run build
```

Serve `dist/` from the root of any static host. It needs no server or keys.

## Artwork

I model everything in Python with headless Blender: buildings, birds, leaves, flowers.
[uv](https://docs.astral.sh/uv/) fetches Blender as a library, so there's nothing to install.

```sh
uv run --no-project --python 3.11 --with 'bpy==4.5.*' --with pillow python art/island/kit.py pagoda
uv run --no-project --python 3.11 --with 'bpy==4.5.*' --with pillow python art/island/foliage.py lily
CHROME_PATH=/path/to/chromium npm run stills
```

Leave the name off to rebuild all of them. The scripts expect an NVIDIA card.

I'm also rebuilding the island as filmed Blender scenes, in [`art/world`](art/world).
`npm run dev:film` runs the site with them. A stop is a looping clip, and a flight follows the
scrolling, forwards and back: [`src/film/unwind.ts`](src/film/unwind.ts) unpacks it in groups of 16
frames, and [`src/film/spool.ts`](src/film/spool.ts) shows the moment the scroll has reached. That
takes a browser with WebCodecs that can play AV1. Any other gets still pictures.
As a flight enters a place, the place's name comes up over the film. What it is made of (embers,
rain, frost) is set in [`src/film/matter.ts`](src/film/matter.ts), and when it comes and goes in
`names` in [`src/film/reels.ts`](src/film/reels.ts). [`src/film/title.ts`](src/film/title.ts) draws it.

## Gallery sources

The project descriptions draw on my public [GitHub profile](https://github.com/Infosuii)
and the project READMEs. Screenshots are local WebP conversions. I use
`public/work/<id>-<zero-based-index>.webp` for filenames, but each slide
specifies its own path.

- [GAMBIT](https://github.com/Infosuii/Mistral-Hackathon/tree/main/docs/screenshots):
  `campaign.jpg`, `one-berth.jpg`, `counterfactual.jpg`, `wiretap.jpg` and
  `war-room.jpg`. The timeline illustrates the decision in the replay.
  The captioned clip uses 01:52 to 02:35 of `docs/assets/gambit-gameplay.mp4`.
- [DOOMSDAY](https://github.com/Infosuii/Cambridge-Battlecode-bot---DOOMSDAY):
  architecture, evaluation and ladder figures from `docs/assets`. The animated
  score chart uses `teamTimelines` and `championTimelines` from ranked match
  `01a1a8ca-6d1d-7081-98aa-659cd893ad55` in `data/ladder/live_v107_20261104/summaries`.
  It is not footage of the separately benchmarked final build.
- [Claudhino v5](https://github.com/Infosuii/Claudhino-s_harnesses.LEGACY/tree/main/hackathon-team-v5):
  the public dashboard rendered with illustrative data and the five pairs of
  build trials from `GUIDE.md` section 7b. Later versions are closed source.
- [Futures Trading](https://github.com/Infosuii/stealth): schematic of
  walk-forward evaluation and a profile of the uploaded CPU model from
  `handoffs/results/06-results.md` and `06-metrics.json`. No live P&L is shown.
- [Self Driving Car](https://github.com/Infosuii/freenove-4wd-full-self-driving):
  `docs/assets/dashboard.png` uses simulated peripherals. `banner.svg`
  illustrates the laptop and Raspberry Pi control loop.
- [Frontline](https://github.com/Infosuii/oxford-finhack-26/tree/main/pitch/img):
  `street.png`, `console.png`, `phone.png`. The households are fictional.
- [Iris](https://github.com/Infosuii/RetailHack26/tree/main/demo/screens):
  `react-owner-top.png`, `react-4-basket-r2.png`, `react-6-forecast-covered.png`.
- [Chess960](https://github.com/Infosuii/Chess960-Finals-2026/tree/main/laptop/work/finals/conversion):
  diagrams drawn from position 27 in `positions.json` and all 440 records in
  `results.jsonl`. Each build played the winning side with one second per move
  against Stockfish at 0.1 seconds per move, with an 80 half-move limit.
  The separate replay uses the last nine half-moves of game 229 from
  `laptop/work/finals/confirm-calconv/games.jsonl`. Legal options are counted
  from each position, not inferred from the engine's search tree.
- [Jane Avenue](https://github.com/Infosuii/Jane-Avenue/tree/main/docs/assets/screenshots):
  `monte-carlo.png`, `parse-review.png`, `verification.png`.
- [Rush Threat Explorer](https://github.com/Infosuii/Rush-Threat-Explorer/tree/main/docs/images):
  `product-overview.jpg`, `play-replay.png`, `validation.jpg`.
- [Cysense](https://github.com/Infosuii/Cysense): desktop map and phone route.
- [Mandate](https://github.com/Infosuii/Mandate): portfolio, analyst decisions and trustee review.

The gallery viewer uses components from Hack Design. The four fonts are self-hosted via
Fontsource. See `public/` for licence notices.

# Om Dhande

My portfolio, at [omdhande.pages.dev](https://omdhande.pages.dev/). It's one island,
modelled in Blender and filmed. You start under a red maple and scroll from project to
project. The camera flies there as you scroll, and turns round when you do.

![Om Dhande's name in a field of silver grass, beside a red maple, a gate and a pagoda](public/social.jpg)

Each main project has a place that acts out what it does. DOOMSDAY's signal fires
stand at the heights of its ladder ranks, and Jane Avenue's river carries 2,000
lanterns for its 2,000 simulations. **Look closer** opens a technical write-up beside
the project's pictures. **Ink** at the top right repaints the whole film in brush strokes.

| Do this | To |
|---|---|
| Scroll | Fly along, forwards or back, as far as you scroll |
| Arrow keys or space | Fly to the next stop. The other way turns round, and pressing on skips the flight |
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
six can have a place of their own and the rest go to the bamboo grove.

```sh
npm run projects -- list
npm run projects -- edit gambit --line 'A new sentence.' --dry-run
npm run projects -- help
```

[AGENTS.md](AGENTS.md) covers every field. The About page is in
`src/site/about.tsx`. To update the CV, replace `public/Om-Dhande-CV.pdf`.

## How it works

- `src/site/` is the page: the words, search, keyboard and scrolling.
- `src/film/` plays the film. A stop is a looping clip. A flight is packed in groups of
  16 frames: [`unwind.ts`](src/film/unwind.ts) unpacks them away from the page, and
  [`spool.ts`](src/film/spool.ts) shows the moment the scroll has reached, at any speed
  and both ways.
- Every stop comes with a picture of how far away everything is. With it
  [`picture.ts`](src/film/picture.ts) leans the scene as your pointer moves, nearer things
  more than distant ones, and paints the Ink look.
- As a flight enters a place, the place's name comes up over the film. What it is made of
  (embers, rain, frost) is set in [`matter.ts`](src/film/matter.ts), when it comes and
  goes in `names` in [`reels.ts`](src/film/reels.ts), and [`title.ts`](src/film/title.ts)
  draws it.
- There are two copies of the film. The light one is in this repository. The full one, at
  2560 by 1440, takes 1.5 GB, which is too much for git, so without its files the site
  only has the light one. The first place is painted in ink while its film loads, and opens
  in full quality as soon as that will play to its end ([`player.ts`](src/film/player.ts)). A
  flight sets off once the rest of it will get here in time. On a line below about 40 Mbit/s
  the light copy comes first and the full one takes over later, and a weak graphics card
  keeps the light one ([`quality.ts`](src/film/quality.ts)). `?film=light` and `?film=full` pick one.
- A browser that can't play AV1, or has no WebCodecs, gets still pictures and turns the
  page between them. Without WebGL the pictures in `public/stills/` take over. With
  reduced motion nothing flies. Phones get a short note with contact links.

[`art/world`](art/world) has the scripts that build and film the island. `src/island/` is
the version before that, drawn live in Three.js. `npm run dev:island` still opens it. Its
grass follows Eric Wohllaib's 2021 GDC talk on *Ghost of Tsushima*, which is also where
the idea of following something from place to place comes from.

## Test and deploy

```sh
npm run test:projects
CHROME_PATH=/path/to/chromium npm run test:site
npm run build
```

Serve `dist/` from the root of any static host. It needs no server or keys, and no file
is larger than 25 MB. Afterwards `npm run live -- https://omdhande.pages.dev` checks that
the address serves exactly what was built. `404.html` matters there: without it Cloudflare
Pages answers a missing file with the start page, and `_headers` has browsers keep that.

## Artwork

I model everything in Python with headless Blender, from the castle down to the fishing
rods in the boats. The film's scripts are in [`art/world`](art/world), with their own notes.
While the dev server runs, this photographs every stop for browsers without WebGL and for
link previews:

```sh
CHROME_PATH=/path/to/chromium npm run stills
```

The models of the island drawn live have separate scripts.
[uv](https://docs.astral.sh/uv/) fetches Blender as a library for them, so there's nothing
to install. Leave the name off to rebuild all of them. They expect an NVIDIA card.

```sh
uv run --no-project --python 3.11 --with 'bpy==4.5.*' --with pillow python art/island/kit.py pagoda
uv run --no-project --python 3.11 --with 'bpy==4.5.*' --with pillow python art/island/foliage.py lily
```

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

# Om Dhande / The Guiding Wind

Move the pointer through the silver grass to stir the leaves, then scroll
under the maple to the docks. Follow the red sail through my projects or open
the project index from the top of the page. Press `/` to search from anywhere.
The left and right arrow keys move between stops.

![A red maple above a field of silver grass](design/impact/ours-1280.png)

## Run locally

Use Node.js 22.12 or later and npm.

```sh
npm ci
npm run dev
```

Open the URL Vite prints. Try `/#work` for the first project, `/#claudhino`
for a specific stop or `/#about` for the far shore. In a gallery, use the
arrow keys to change images and Escape to return to the project. Zoom in to
read a screenshot or choose Play clip to load a recording. Clips start muted.
In About, open **Behind this website** and drag the divider or use its arrow
keys to compare the WebGL scene with and without a rendering layer.

## Edit the portfolio

[content/projects.json](content/projects.json) holds project descriptions,
links and slide captions in reading order. `src/projects.ts` imports that
catalogue. To preview an edit or a new stop without saving it:

```sh
npm run projects -- list
npm run projects -- show gambit
npm run projects -- edit gambit --description 'New project description.' --dry-run
npm run projects -- add tide-clock --title 'Tide Clock' --category 'Data viz' \
  --url 'https://example.org/tide-clock' --summary 'Compare the next high tides at two ports.' --dry-run
```

Remove `--dry-run` to save. Run `npm run projects -- check` to validate the
catalogue and local images. [AGENTS.md](AGENTS.md) covers reordering, removing
entries, adding screenshots and choosing the artwork on the bank.

The name, navigation and introduction live in `src/App.tsx`. Edit the profile,
highlights, interests and contact details in `src/components/About.tsx`.
To update the CV, replace `public/Om-Dhande-CV.pdf`. The homepage preview and
the download link in About use the same file.

`src/components/Journey.tsx`
uses the scroll position to drive the camera and the ink wash between titles.
`src/world/` contains the Three.js scene, including the boat and water simulation.
Pick a project from the index to skip the camera ride. A gust of leaves covers
the jump and reverses on the way back. The slider scrubs through stops instantly.
Pausing or turning on reduced motion skips both the gust and the camera ride.
Browsers without WebGL 2 show still illustrations with the same project controls.

## Test and deploy

```sh
npm run test:projects
npx playwright install chromium
npm run test:journey
npm run build
npm run preview
```

If Chromium is already installed, skip the download and set `CHROME_PATH` to
its executable for the browser tests. Playwright starts Vite on `127.0.0.1:5173`
or reuses the local server. `npm test` runs both suites.

The build validates the catalogue and type-checks the app. Serve `dist/` at
the root of a static site. Asset paths start at `/`, and the project links use
URL fragments. The site needs no credentials, external runtime services or image server.

## Artwork

For a new project's background, follow the [shoreline guide](art/README.md).
`npm run art -- brief ID` prepares a prompt and a reference for any image tool.
`npm run art -- generate ID --assign` uses Codex image generation and pins the
new illustration to an existing project. Neither command is part of the build.

The field and the original lake scenery use procedural illustrations.
The browser uses the checked-in WebPs. To repaint them, run the relevant
scripts from the project root with `uv` and Cairo installed:

```sh
for layer in ridges maple meadow fieldwork ink gorge village landing lookouts markets trails scholars prints; do
  uv run --no-project --python 3.12 --with numpy==2.5.5 --with pillow==13.0.0 \
    --with pycairo==1.29.2 --with scipy==1.18.1 python "art/$layer.py" || break
done
```

Run `art/prints.py` after repainting the lake. It makes smaller textures for
phones and software rendering. The boat's reflection comes from the live scene,
so those textures omit the painted water. The full prints in `public/ink/`
still work on their own.

Frontline, Iris and Chess960 use transparent illustrations made with GPT
Image through Codex. The source metadata says `gpt-image` without a version.
Their [motifs](art/motifs/) share the castle reference. The fitter adds the
static reflections and exports both WebP sizes. Running the procedural scripts
does not regenerate the source paintings.

To update the fallback sunset, start the site and capture the About view with
Chromium on your `PATH`. Pass a different local URL after the script if needed.

```sh
uv run --no-project --python 3.12 --with playwright==1.66.0 --with pillow==13.0.0 python art/stills.py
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

The opening adapts Hack Design's `story-landing` shell and `depth-theatre`
component. The three fonts are self-hosted via Fontsource. See `public/` for
licence notices. The reference and review captures in `design/` stay out of
the deployed site.

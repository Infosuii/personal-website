# Om Dhande / The Guiding Wind

Move the pointer through the silver grass to stir the leaves, then scroll
under the maple to the docks. Follow the red sail through my projects or
press `/` to search the index. The left and right arrow keys move between stops.

![A red maple above a field of silver grass](design/impact/ours-1280.png)

## Run locally

Use Node.js 22.12 or later and npm.

```sh
npm ci
npm run dev
```

Open the URL Vite prints. Try `/#work` for the first project, `/#claudhino`
for a specific stop or `/#about` for the far shore. In a gallery, use the
arrow keys to change images and Escape to return to the project.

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

The name, navigation and introduction live in `src/App.tsx`. `src/components/Journey.tsx`
uses the scroll position to drive the camera and the ink wash between titles.
`src/world/` contains the Three.js scene, including the boat and water simulation.
The index and slider jump straight to a stop. Reduced motion skips camera travel.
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

The grass, trees, mountain ridges and lake scenery are original artwork.
The browser uses the checked-in WebPs. To repaint them, run the relevant
scripts from the project root with `uv` and Cairo installed:

```sh
for layer in ridges maple meadow fieldwork ink gorge village landing lookouts markets trails scholars; do
  uv run --no-project --python 3.12 --with numpy==2.5.5 --with pillow==13.0.0 \
    --with pycairo==1.29.2 --with scipy==1.18.1 python "art/$layer.py" || break
done
```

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
  `campaign.jpg`, `one-berth.jpg`, `counterfactual.jpg`.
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

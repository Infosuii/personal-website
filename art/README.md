# A new stretch of shoreline

The boat sails past one transparent painting per stop. The site supplies
the mountains, sun, mist and moving water. A new stop needs no camera code.
If an existing illustration fits, use `npm run projects -- shores` instead.

Run these commands from the repository root with Node and [uv](https://docs.astral.sh/uv/).
The first run installs the Python image tools. Nothing runs on the visitor's
machine except the existing site. `npm run test:art` exercises the fitter
and catalogue integration without an image service.

## Choose a subject

Read the project and check what the author actually built. Pick one object
that would tell a traveller what happens here. A clockmaker's tower suits
a scheduling tool. For a stock forecast, try a working mill with a quay full
of provisions. Keep the main silhouette clear of the sail at lower left.

For a project already in the catalogue:

```sh
npm run art -- generate tide-clock --assign
```

This sends the shared [style brief](shore.txt) and a cropped reference from
the castle to the signed-in Codex CLI's built-in image generator. The subject
comes from `--motif`, then `art/motifs/<shore>.txt`, then the project's title,
category and summary, in that order. Only use the automatic option for public
copy. Generation uses the account's allowance and stops on failure. It never
switches to a paid API. `--assign` calls the existing project editor after
both prints pass validation. Omit it to install the art without editing a record.

## Review before installing

```sh
npm run art -- generate tide-clock --motif 'A tidal observatory with a timber clock tower' --preview
npm run art -- generate tide-clock --source "PATH/TO/source.png" --assign
```

The first command writes to a new folder under `.preview/art/`. Check
`proof.jpg` on paper, then use the printed folder's `source.png` in the
second command. Reusing the file costs no generations. Keep the raw file
and prompt if you want to reproduce a painting. Only the two WebPs ship.
For a project you haven't added yet, supply a motif, omit `--assign`,
and pass `--shore tide-clock` to `npm run projects -- add tide-clock ...`.

To use another tool, run `npm run art -- brief tide-clock --motif '...'`.
Give it the resulting `prompt.txt` and `reference.png`, then pass its
cut-out to `--source`. For automation, `--generator /path/to/executable`
calls your adapter once with three absolute paths: prompt, reference PNG,
output PNG. It must write that output and exit zero. Neither path needs Codex.

## Fit and check

Supply a wide transparent still, ideally about 1800 x 900, with a flat base
and no reflection. Opaque skies and painted checkerboards cannot be cut out
reliably. Keep white highlights opaque. The fitter finds the lowest broad row
of ink. If that catches stray paint, pass `--line 820` to keep exactly the
first 820 source rows. `--height 640` lowers the maximum silhouette height
without stretching the drawing. Always use a new `--shore name-v2` to replace
a painting. Existing files are never overwritten.

For browsers without WebGL, the 1440 x 1440 master in `public/ink/` includes
a rippled reflection. On the live lake, the shader cuts it off at the waterline.
The 1080 x 720 print in `src/world/prints/` uses [prints.py](prints.py) for
the crop. Run `npm run projects -- shores` to see the new name.

```sh
npm run art -- check tide-clock
npm run projects -- check
npm run dev -- --host 127.0.0.1 --port 5173
# In a second terminal, using Playwright Chromium or CHROME_PATH:
npm run art:review -- tide-clock
npm run build
```

`check` takes the **shore name**. Omit it to check every master against its
compact print. `art:review` takes one or more **project IDs**.
Look at `.preview/art/review/` for the real desktop, static laptop and phone
views. Check the landmark at reading distance, the edge of the water, the
space behind the text and the transition to neighbouring stops. If you see
a seam or a floating bank, refit the source in preview mode before installing.

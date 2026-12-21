# Ink study

Run `node design/ink-study/preview.mjs` from the portfolio root and open the
URL it prints. The script builds a separate copy under `.preview/`. Normal
development and release builds keep the original artwork.

Scroll under the maple to see the new leaf and grass textures up close.
The mountains change in both the field and the lake. Four stops have new
shorelines: `#gambit`, `#doomsday`, `#claudhino` and `#tinyfish`. The other
seven keep their original illustrations.

Codex used the portfolio's own art as a guide for eight paintings. Their PNG
metadata identifies OpenAI's `gpt-image` generator without a version number.

Smaller screens and software WebGL use compact WebPs. Browsers without WebGL
show the reflections painted into each square shoreline print. On the live
lake, a second camera renders the reflections in real time.

The existing `depth-theatre` composition follows Resend's left/right balance
and Paper's navigation over the canvas. This study changes the artwork only.

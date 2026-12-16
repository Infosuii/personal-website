# The Guiding Wind / Om

## The task

- User and situation: A visitor lands on Om's personal site and wants to see what he makes.
- The one job they finish in the demo: Find a project without having to navigate a 3D world. Open GAMBIT's gallery and compare the incoming call with its delayed-call scenario.
- The key moment a judge should remember: Fly low through the grass, pass under the maple and follow the red sail out of the city docks.
- Main device and where it's shown: desktop, 1280 x 900.
- Comparison context: First visits to creative websites. What does the person or team make, and how do you see it in action?

## Directions

- A: Quiet and expansive. A full-window field, with Om in the pale air at left and a single red maple on the ridge. A pointer or arrow key stirs the grass. Normal scrolling carries leaves into a paper work index.
- B: Intimate, like a botanical print collection. A narrow column of titles beside a framed portrait of a maple branch. Hovering a title brings a detail under a moving lens.
- C: Restless, like leafing through a travel sketchbook. Narrow vertical mountain panels unroll to the side as the visitor scrubs a rail.
- Chosen: A. Resend's left/right balance gives the name and tree room to breathe. The other two hide work behind an unfamiliar gesture. The terrain-diary composition suits the idea; neither photo-kiara-1-dawn nor the stock field plates have a wind-shaped tree or separate layers of silver grass, so the artwork is original. Keep the horizon low and avoid game assets or fantasy elements.

The camera follows the example of [Igloo Inc.](https://www.igloo.inc/). It travels
through the field and looks out between the branches and the ground. At the
docks it turns alongside a boat. The sail catches the wind and the hull leaves
a wake in the reflection.

Each stop shows one project. The type stays flat while an ink wash clears it
back to the red rule and reveals the next title. The shore picks up details
from the work, like the scaffolding for Claudhino and the mountain road for
Self Driving Car. All projects share one camera path. New entries can reuse
any shore or let the site choose one.

## Picks

| Slot | Pick | Where it goes |
|---|---|---|
| Stage | desktop | Portfolio landing page |
| Shell | story-landing | A single opening, a scroll-showcase style fixed stage behind the work index, then About. |
| Theme | atelier | Ink on warm paper with a vermilion accent |
| Fonts | Cormorant Garamond, Instrument Sans, IBM Plex Mono | Headings, descriptions and navigation |
| Showpiece | depth-theatre | First screen, edge to edge. A Three.js camera travels through the field. Layered prints cover browsers without WebGL. |
| Motion | in-view-reveal, presence-transition | Reveal the empty search result and swap gallery screenshots |
| Signature touch | cursor-trail | Small maple leaves follow the pointer. Pausing and reduced motion both disable the trail. |
| Components | button, alert-callout, skeleton-layouts | Project gallery, navigation, retry and slow screenshot states |
| Outside piece | none, because the landscape, wind and leaf motion need shared coordinates and custom art | Opening |
| Proof number | none, because an interactive portfolio piece is its own demonstration | Work |
| Sponsor | none, because this is an independent portfolio | Whole site |

## References

- https://resend.com/ took: Balance a large left-aligned serif name against a single detailed object at right. Leave space around both. shot: design/refs/resend-1280.png
- https://paper.design/ took: A short line of navigation directly on the canvas and a paper surface leading into real work. shot: design/refs/paper-1280.png

## Visual direction

- The big idea: Let the motion of an original windswept hillside introduce Om. The maple is the red focal point. The controls stay still.
- Theme: atelier with a cooler ink, rice paper and a red stamp.
- Fonts: Cormorant Garamond for titles, Instrument Sans for prose and IBM Plex Mono for controls. Emil Kowalski's compact project descriptions informed the copy.
- Showpiece: depth-theatre on the first screen.
- Signature touch: cursor-trail on the landscape, disabled with reduced motion.
- Dark mode: none, because the composition uses a daylight sky for negative space and a fixed ink-on-paper palette. A separate monochrome control preserves the light values.

## LOOK

Reviewed the 1280 x 900 field, the crossing, the project index and the gallery. The light and dark system preferences show the same daylight composition. Reduced motion keeps the still landscape and omits the pause control.

1. Primary action: yes, "Scroll to view work" leads to the first project. Each project links to its repository.
2. Hierarchy: yes, the name and project titles lead. Descriptions sit above smaller notes and controls.
3. Spacing and legibility: yes, the name clears the tree, and the project and About text share a left margin.
4. One accent colour: yes, the maple, seal, sail and selected project use red.
5. Real copy and project evidence: yes, the catalogue links to public repositories and five projects have captioned screenshots.
6. Empty, loading and error states: yes, an empty catalogue links to About. The gallery reserves image space and offers a retry.
7. Key moment: yes, the camera passes beneath the maple and follows the red sail out of the harbour.
8. Showpiece at full size: yes, the landscape fills the viewport without a surrounding card.
9. Icons label things: yes, the arrow buttons name their destinations. The motion and monochrome controls have accessible names and tooltips.

## Unslop pass

- [x] Identity: wind crest, original maple, ink lettering and a red seal.
- [x] Content: the personal introduction and real projects replace the sample.
- [x] Layout: one project at a time on the left, with the searchable index available on demand.
- [x] States: static fallback, gallery loading, success, retry and empty state.
- [x] Motion: reduced motion, off-screen suspension and optional pause.
- [x] Accessibility: keyboard gallery navigation and focus restoration checked. Both system colour preferences retain the same contrast.

## Impact

- Compared: design/impact/ours-1280.png, design/refs/resend-1280.png, design/refs/paper-1280.png
- Remembered: ours
- Why: B is the most memorable: a painterly red tree over wind-swept grass and misty mountains, paired with a serif name, gives a distinct identity you would recall the next day. It also states plainly what the person makes (games and simulations). Its weakness is that no work appears in the first viewport, so the 'see it in action' part of the job is left to a small scroll hint. A best fits the job of showing the product in action: a real app screenshot with an agent/MCP terminal overlay shows exactly how Paper works, and its two clear CTAs (download / open in browser) make the next action instantly obvious. Its restrained typography and paper texture read as polished and credible. C has a clear headline and CTA, but the dark gradient, abstract glossy cube, high-contrast serif-plus-gradient text and dense dropdown nav follow a very familiar dev-tool template. It shows nothing of the product working, so it reads as the most generic/generated.
- Bolder change: none
- Round: 1/2
- Visual: 80/100
- Demo: 70/100. The project index search finds GAMBIT directly, and the gallery's captioned, numbered slides (01/03 to 03/03) make the call-then-replay comparison easy to follow. The main weakness is that this route isn't offered upfront: the hero shows only WORK/ABOUT/GITHUB and 'Scroll to view work', and the 'Project index' link appears only after scrolling through the 3D scenes. The payoff is also thin at 1280px. The incoming call and the delayed-call replay sit on separate slides, the in-game UI text is too small to read, and the 'What if I'd waited? 5 ticks later' difference is never called out. So the actual comparison relies on flipping back and forth and on the captions.

# The Guiding Wind / Om

## The task

- User and situation: A visitor lands on Om's personal site and wants to see what he makes.
- The one job they finish in the demo: Find a project without having to navigate a 3D world. Open GAMBIT's gallery and compare the incoming call with its delayed-call scenario.
- The key moment a judge should remember: Fly low through the grass, pass under the maple and follow the red sail out of the city docks.
- Main device and where it's shown: desktop, from a 1280 x 900 laptop to a 1920 x 1080 monitor. The 390 x 844 phone is a secondary check.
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

Visitors can open the project index from the field or press `/` to search.
Choosing a result takes them straight to the project. Scrolling still takes
them under the maple and down to the boat.

Each stop shows one project. The type stays flat while an ink wash clears it
back to the red rule and reveals the next title. The shore picks up details
from the work, like the scaffolding for Claudhino and the mountain road for
Self Driving Car. All projects share one camera path. New entries can reuse
any shore or let the site choose one.

The homepage offers a direct route to the CV and contact details. On the far
shore, Profile, Highlights and Beyond code share a reading area. Switching
between them leaves the email address and download link in place. The visible
email with a separate copy action comes from [Sanjiv Karthikeyan's portfolio](https://sanjiv.uk/).

Behind this website opens from About. Drag the divider across two matching
camera views to see what the foliage, reflection and shoreline add. These are
stills from the renderer, so the comparison also works without WebGL. The
gallery keeps a still on screen until the visitor asks to play a clip. The
controls to enlarge, pan or play a recording leave the boat at the current stop.

## Picks

| Slot | Pick | Where it goes |
|---|---|---|
| Stage | both | Desktop first. Check that project search and contact links still work on phones. |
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

Reviewed the field, crossing, project index, gallery and far shore at 1280 x 900. Checked desktop layouts from 1024 x 768 to 2560 x 1440 and the search and contact controls at 390 x 844. Both system colour preferences show the same daylight scene. Reduced motion keeps the scene still and omits the pause control.

1. Primary action: yes, "Project index" and `/` open search from the field. The index scrolls on shorter screens and the search box stays in place as the list shrinks. "Scroll to view work" takes the scenic route. "Get in touch" skips the voyage and "View CV" opens the PDF. Clicking the crest mid-sweep turns the leaves back towards home.
2. Hierarchy: yes, the name and project titles lead. Each project describes the product first, with smaller notes on its engineering and results. DOOMSDAY, Claudhino and GAMBIT open the index and the voyage.
3. Spacing and legibility: yes, the name clears the tree. At 1366 x 768 the full Profile fits alongside the boat, including the Battlecode result and the finance paragraph. At 1024 x 768, "More" scrolls the biography while the email and CV links stay put.
4. One accent colour: yes, the maple, seal, sail and selected project use red.
5. Real copy and project evidence: yes, the profile links directly to projects. Twelve galleries include screenshots, diagrams and recorded results. The Claudhino dashboard identifies its sample data. The DOOMSDAY score chart and Chess960 board replay recorded matches. GAMBIT has a captioned gameplay clip and a comparison of both call timings.
6. Empty, loading and error states: yes, an empty catalogue links to About. The gallery reserves image space and offers a retry. Failed clips offer a download. At 390px, the gallery needs zoom for small labels. Drag or scroll to pan an enlarged image.
7. Key moment: yes, the camera passes beneath the maple and follows the red sail out of the harbour.
8. Showpiece at full size: yes, the landscape fills the viewport without a surrounding card.
9. Icons label things: yes, the arrow buttons name their destinations. The motion and monochrome controls have accessible names and tooltips. The copy control announces the outcome and selects the address for manual copying if the browser blocks clipboard access.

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
- Why: B is the most memorable by far: the painterly red tree over wind-swept monochrome grass, the serif name and the om seal form a distinctive, personal image that sticks. It states clearly what the person makes, but the actual work sits behind 'Scroll to view work' and a small nav link, so 'see it in action' is deferred. A is the most professional and fastest to act on. A plain-language value prop sits directly above a real product screenshot showing the canvas, layers, inspector and an agent terminal log, so the visitor sees the product working immediately, and 'download Paper' is the unmistakable primary action. C is polished, but its dark-void hero, gradient serif headline and floating dark 3D cube are a very common template pattern. The cube shows nothing about email, so C reads as the most generated and the least demonstrative of the product in action.
- Bolder change: none
- Round: 1/2
- Visual: 83/100
- Demo: 70/100. The task flows cleanly at both widths: the project index works as a searchable non-3D route, GAMBIT is one search away, and the gallery steps through the call (02/06), the five-ticks-later replay (03/06) and the comparison (04/06), with captions that state the outcome. The payoff is weak at 390px. The 'One call, five ticks later' comparison is shown as a scaled-down image, so 'Send the tugs' vs 'Stay out', the deadline marker and the timeline labels are too small to read. Only the caption carries the result there. The 390px map slides have the same problem. At 1280 the comparison is legible and convincing. Other issues: the 'Gallery' entry link on the project page is understated, and the persistent red focus box around CLOSE draws the eye away from the content.

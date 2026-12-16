# Entry notes

The two shell-only entries for status badges and segmented controls were removed with the sample dashboard. The project index links directly to each stop. Independent controls toggle monochrome and motion. Demo paths are relative to the Hack Design checkout.

- [x] motion/depth-theatre (expressive: one per screen)
    applied: An independent camera moves scenery only. Arrow keys, a pause button, reduced motion and CSS fallback layers keep navigation available.
    avoid when: Never move text or controls with the camera
    states to keep: ready · interacting · unavailable
    a11y: Keyboard framing and an off switch. No travel under reduced motion.
    notes: Use cutouts or transparent illustrations above one wide photograph.
    demo: registry/motion/depth-theatre/demo.tsx

- [x] motion/in-view-reveal
    applied: An empty search fades in below the query. The search field and clear button stay in place.
    avoid when: App screens and dashboards: content must be there when the user looks; hidden-until-scrolled data feels broken · Above-the-fold content: it should be visible on first paint (no reveal at all) · Every paragraph on a page: reveal sections, not lines
    states to keep: hidden (below the fold) · revealed · re-hidden (once=false) · reduced motion (fade only)
    a11y: Content is in the DOM and readable by screen readers before it is revealed · Reduced motion: a 150ms opacity fade with no travel or blur · Keyboard users scrolling with Tab still trigger reveals (focus scroll-into-view)
    notes: 16px rise and 0.52s on ease-emphasized: calm, not floaty. Beyond 24px it reads as a template · once=true is the default for a reason: re-animating on scroll-up becomes noise · amount 0.3 means it starts when a third is visible, so the motion finishes while the reader looks · rise-blur is expressive; use it for hero follow-ups only
    demo: registry/motion/in-view-reveal/demo.tsx

- [x] motion/presence-transition
    applied: A fixed-ratio image slot swaps by source. A stable live caption sits outside it.
    avoid when: Content that is on screen at page load: keep initial={false} (the default) so nothing moves on arrival · Overlays with focus management: use a dialog, popover or sheet entry with its own motion · Lists where siblings must slide into the gap: use filter-grid (layout + popLayout)
    states to keep: shown · hidden · entering · exiting · swapping · reduced motion
    a11y: Reduced motion: opacity only, 150ms · Content leaves the DOM when hidden, so it is not focusable or read · Put aria-live on the parent of a PresenceSwap (not the swapped node) for status text
    notes: Exits are faster than entrances and use the exit ease: that asymmetry is what makes it feel responsive · Travel is 4-8px; anything over 16px reads as decoration · Give PresenceSwap a fixed-size slot so the swap never reflows the row · blur is the loud preset; keep it for hero copy
    demo: registry/motion/presence-transition/demo.tsx

- [x] actions/button
    applied: Labelled controls for gallery steps, retry and close. Plain links for navigation.
    avoid when: Navigation inside running text: use a plain link · Toggling a setting on and off: use a switch or toggle · More than one default (primary) button in the same view
    states to keep: default · hover · active (1px press) · focus-visible · disabled · loading · aria-invalid
    a11y: Native <button>; Enter and Space work · Visible focus outline in the ring token · loading sets aria-busy and disables the button (aria-disabled with asChild) · Icon-only sizes need an aria-label; icons are pointer-events-none
    notes: Restraint is the style: one primary per view, secondary or ghost for the rest · The 1px press and shadow-raised give it weight without gradients · Use a specific verb plus object (Approve invoice), never 'Submit' or 'Click here' · Gets loud with size lg plus a trailing arrow; keep that for hero CTAs
    demo: registry/actions/button/demo.tsx

- [x] data/status-badge (shell-only; omitted from this portfolio)
    avoid when: Clickable filters or removable tags: use filter-bar chips · System messages that need explanation: use an alert callout from feedback · Counts on icons (notification dots): build a small count badge, not a status pill
    states to keep: neutral · primary · success · warning · info · danger · outline · live · with icon · two sizes
    a11y: Status is the text; the dot is aria-hidden decoration · Soft backgrounds with matching foreground tokens keep contrast in every theme and in dark mode · The live pulse is hidden under prefers-reduced-motion · Not interactive: wrap it in a button or link yourself if it should be
    notes: Keep one word per status and one tone per word: statusTone maps the common ones · Soft fill with a dot beats solid fills: a column of solid badges shouts · Give badges in one column the same width (w-24 justify-center) so they align like a ledger · Do not use warning for 'important'; it means needs attention soon
    demo: registry/data/status-badge/demo.tsx

- [x] feedback/alert-callout
    applied: A failed image leaves its description, source and controls in place and offers a retry. Tested with an aborted request.
    avoid when: Transient confirmations that can vanish after a few seconds: use toast-sonner · Page-wide state such as offline or sample data: use banner · One field's validation message: use field-message · Anything that needs an explicit decision before continuing: use a dialog
    states to keep: info · success · warning · danger · with action · dismissible · title only · no icon
    a11y: danger and warning render role=alert (assertive); info and success render role=status (polite) · Override with the role prop; role=none for static content that is already on the page at load, because live regions only announce changes · Icon is aria-hidden: the title carries the meaning, colour is never the only signal · Dismiss is a real button with aria-label; nothing steals focus when an alert appears · Description text uses foreground at 80% so contrast holds on every soft background
    notes: A soft tinted surface plus a coloured icon, never coloured body text, keeps it readable in all six themes · Write the title as the fact and the description as the consequence and next step · Avoid stacking more than two alerts in one view; merge them or move one into notification-inbox · Danger plus a destructive Button is the loudest it gets; use an outline Button for most recoveries
    demo: registry/feedback/alert-callout/demo.tsx

- [x] feedback/skeleton-layouts
    applied: Only after 350 ms of waiting for a gallery image, replaced on success and failure.
    avoid when: Short waits under 300 ms: render nothing or keep the previous content · A background action with a known step or percentage: use progress-status · Unknown or highly variable layout: show a small spinner inside the region instead · The request failed or returned nothing: switch to empty-state
    states to keep: loading · shimmer · reduced motion (static) · table · cards · list · text
    a11y: SkeletonGroup sets role=status and aria-busy and announces its label once; individual blocks are aria-hidden · Shimmer stops under prefers-reduced-motion and the gallery's reduced-motion switch, leaving static muted blocks · Remove the group (do not leave aria-busy) when content arrives so the next announcement is the content · Placeholders are not focusable and never contain interactive controls
    notes: Match height, widths and gaps of the real content; a skeleton that is the wrong size is worse than a spinner · The shimmer is an 8% foreground sweep over a 7% foreground base, which reads on all six themes in light and dark · Vary the last text line and the table opacity slightly so it looks like content, not a grid · Gets noisy when many blocks shimmer in sync on a large screen: use the 4 to 6 rows the viewport really needs
    demo: registry/feedback/skeleton-layouts/demo.tsx

- [x] forms/segmented-control (shell-only; omitted from this portfolio)
    avoid when: Navigating between pages or panels with their own content: use tabs · Independent on/off options: use checkboxes or switches · More than ~5 options or long labels: use select
    states to keep: default · hover · focus-visible · selected · disabled item · sizes sm/default/lg · full width
    a11y: Built on Base UI RadioGroup: role=radiogroup with role=radio items and a hidden native input · Arrow keys move and select, Tab enters and leaves the group as one stop · Needs an aria-label (or aria-labelledby) because there is no visible legend · Pill movement uses a spring and is replaced by an instant switch under reduced motion; selection is also shown by text colour
    notes: The track is bg-muted with a border so it reads on card and page backgrounds · Keep labels to one or two words; icons are optional and should not replace text unless aria-label is set · The layoutId pill is scoped per instance so several controls on a page do not steal each other's pill · Quiet; do not colour the pill per option
    demo: registry/forms/segmented-control/demo.tsx

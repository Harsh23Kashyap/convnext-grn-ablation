# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md, read against the built page. Screenshots viewed as images: desktop-home.png and two crops of phone-text-250.png (top of page and a later section), 3 of the allowed 3.

## Signs checked

- Surfaces and color: one warm neutral ramp, one olive accent (#776600 light, #d2bc3c dark) on the GRN on series, the two primary buttons and focus rings. No gradients, glows, blobs or neon borders. Hairlines at 10% opacity.
- Type: headings at weight 400 and 500, no uppercase tracked labels, no italic emphasis, one number format with tabular mono figures.
- Icons: none; the chart legend uses the chart's own marks.
- Spacing: 4 px steps, one card padding, rows in the block ladder share one height.
- Copy: no exclamation marks, no hype words, labels without trailing periods, every figure carries its denominator.
- Components: one chart with two series and a muted grid; no badges or pills.
- Motion: one user-started, finite rung playback; nothing pulses or moves on load.

## Found and fixed

- At 250% text on a phone the headings were capped by viewport width and fell below the body size, so the hierarchy read upside down. Headings now keep at least 1.15 times (h1) and 1.05 times (h2) the body size while still fitting the longest word.
- At 250% text the page scrolled sideways by 82 px (472 px page on a 390 px viewport) because long heading words did not fit; fixed by the same heading sizes.
- The Play and Pause buttons stayed visible under reduced motion because the button display rule overrode the hidden attribute; a global hidden rule fixes it.
- The page shifted after load (Lighthouse CLS 0.25 mobile, 0.17 desktop) because the whole study was hidden until data arrived. The static text now renders at once and the data-filled boxes reserve their height.

## Left as is

- The status line "Saved results loaded" stays visible above the question: it is the live region for the loading and error states.
- Two accent buttons exist on the page, one per screen (Open the case viewer, Export case file).

## Not checked

- The 250% phone screenshot repeats its top section partway down (the capture is 29831 px tall); this looks like a capture limit, not page content, and was not investigated further.

# UI spec: GRN on and off in ConvNeXt V2 Atto

## Audience and job

A vision researcher, or a professor reading quickly, who wants three things: what the ConvNeXt V2 paper says GRN does, whether our small test agrees, and the raw per-block evidence for one image they pick. The page answers the question on the first screen and lets the reader check one case in under a minute.

## Direction

- Product: a one-page study of whether Global Response Normalization keeps channels from collapsing, with a case viewer over 50 real Imagenette images.
- Character: exact, quiet, a little warm.
- World: the optics bench. A ConvNeXt stage reads like a stack of lens elements; the accent is the olive brass of a microscope barrel, on warm bench paper.
- Moment: the block ladder chart, the only coloured element on screen.
- Signature: the twelve-rung block ladder. Each rung is one ConvNeXt block; the brass mark is GRN on, the grey ring is GRN off, and a hairline joins them so the gap is the reading.

## Type pairing

Hoefler Text (fallback Georgia, serif) for headings at weight 400 and 500. Avenir Next (fallback system sans) for body and labels. SF Mono (fallback Menlo) with tabular figures for every number. Sizes: 15, 17, 20, 26, 36 px at default text size; all sizes in rem so 200% and 250% text scale with them.

## Palette with contrast

Declared in palette.json and checked by `prt contrast`. Light: bench paper #f6f5ef, raised #fdfcf8, text #1d1c16, secondary #4d4a3f, muted #625f52, accent #776600 (text contrast above 4.5 to 1 on both surfaces), off-series grey #7d7a6c and hairline #8f8b7a as UI marks (3 to 1). Dark: #15140f, #1f1e17, text #ecebe3, accent #d2bc3c. One accent, used for the GRN on series, the primary button and focus rings.

## Spacing

4 px grid. Page edge 24 px (16 on phones), card padding 20, gaps 8 inside a group and 32 between sections. Controls at least 44 px tall.

## Layout archetype

Block-ladder split. First screen: question and the paper's claim on the left, our result with denominator, the control and one saved case on the right, one action (open the case viewer). Below, in order: the paper, the reproduction check, the extension, the case viewer, then disclosures for methods and limits, evidence, sources and licenses. Columns stack under 880 px wide and at enlarged text.

## Signature visualisation

The block ladder: 12 rows, one per block, an x axis of channel cosine distance from 0 to 0.5. For the selected image it draws the fc2-input distance with GRN on and with GRN off. A second view shows the GRN input and GRN output distance in the same pass with GRN on (the mechanism check). A pinned comparison image is drawn as outline marks on the same rungs. All values come from the validated run rows in data.json.

## Control states

Select (image), radio group (view), buttons (pin for comparison, play rungs, pause, export). Focus: 3 px accent outline with 2 px offset. Hover: surface step only. Disabled: muted text, no pointer. Selected radio: accent border and text.

## Motion

One user-started playback that steps the highlight down the 12 rungs at 450 ms each, stops at the last rung, pauses on a hidden tab and on the Pause button. Under reduced motion the Play control is hidden and every rung shows at once. No other animation.

## Copy tone

Plain statements with denominators. Headings name their own setting (paper, Atto development slice, Atto evaluation cohort). Labels in sentence case without trailing periods. The reproduction gap is described as a difference in setup, inside its own section, not on the first screen.

## References and the decision each informed

- Figure 4 of the paper (per-layer cosine distance curves): chose distance per block on a shared 0 to 0.5 axis, read left to right.
- Cleveland and McGill dot plots: a dot and ring per row with a joining line instead of paired bars, so the gap reads as a length.
- Unslop by Damir Sokolovsky (signs.md): one accent used rarely, weights 400 and 500, no uppercase tracked labels, no glows or gradients.
- Microscope and optics bench catalogues: warm paper neutrals and the brass accent.

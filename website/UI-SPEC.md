# UI spec: give-away words in SNLI hypotheses

## Audience and job

A reader who knows NLI or is about to learn it, such as a professor or a student in the lab. In under a minute the page answers one question: how much of a hypothesis-only model's SNLI accuracy rides on a short list of label-skewed words? Then it lets the reader inspect those words one at a time.

## Direction

- Product: a one-off study page that reports a reproduction of one 2018 paper and one measured extension, with a word inspector.
- Character: exact, dry, a little bookish.
- World: a crowdworker's annotation sheet marked up by a copy editor. Paper stock, olive pencil, words struck through.
- Moment: the measured chart of four accuracies, with only the give-away deletion bar in the accent.
- Signature: a proofreader strike line through each deleted give-away word, in the accent, used in the word lists and in the inspector.

## Type pairing

Seravek for headings and controls (weight 500, sentence case), Baskerville for body text (it reads like a printed proceedings page), Menlo for figures and words under test. All are system fonts on macOS, with Georgia, system-ui and ui-monospace fallbacks; nothing is downloaded. Sizes from a 1.25 scale: 14, 16, 20, 25, 32 px.

## Palette and contrast

Light: page #f6f5ef, panel #ecebe2, text #23261c (14.08:1), muted #555a48 (6.53:1), accent #5a6b2e (5.37:1), neutral bars #7d806e (3.71:1, ui). Dark: page #1b1d17, panel #25281f, text #e9e8de (13.82:1), muted #b3b4a3 (8.08:1), accent #b4c47e (9.02:1), neutral bars #8b8e7b (5.06:1). Every pair is declared in palette.json and checked by `prt contrast`. No gradients, no glows, no pure black.

## Spacing

4 px grid; steps 8, 16, 24, 32, 48. Panels pad 24; sections are 48 apart; headings sit 8 above their text.

## Layout archetype

Strike-sheet split. The first screen is a two-column split on wide screens: left, the question and the finding with its denominator and the control result; right, a saved example word card (the word "Nobody") and one action, "Inspect a word". Below: the paper, our extension with the chart, the inspector, then disclosures. One column under 48 rem and at enlarged text.

## Signature visualisation

Horizontal bars for four accuracies on the same 6,500 test rows: unmasked, control words deleted, give-away words deleted, majority. Neutral bars, the give-away bar in the accent, values in Menlo at the bar end, a text table beside it for screen readers. Drawn from the research object: the paper's whole point is the distance from majority, so majority stays on the axis.

## Control states

Buttons and selects are at least 44 px, with a 3 px outline on focus. Selected word chips use aria-pressed and a solid accent underline, not only color. Disabled is not used. The export button names the file it writes.

## Motion

One finite playback, user-started: "Step through the bars" highlights the four bars in order, once, at 900 ms a step, with Pause. It stops when the tab is hidden. Under reduced motion the button is hidden and all bars show at once. No load animation.

## Copy tone

Plain sentences with the number and its denominator. Setting names in headings (SNLI dev, SNLI test, refit on train). No hype, no exclamation marks, no dashes as punctuation.

## References used

1. The paper's Figure 3 (word, p(l given w), count, per label): the inspector shows the same three fields per word, in the same order.
2. Copy editors' strike-through marks on galley proofs: the signature strike line for deleted words.
3. Unslop by Damir Sokolovsky (signs.md): one accent used once or twice per screen, sentence-case labels, one chart with a single highlight.
4. The ACL Anthology proceedings page layout: Baskerville body text and a narrow reading measure of about 68 characters.

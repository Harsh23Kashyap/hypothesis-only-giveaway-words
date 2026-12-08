# Unslop review

Method: the signs list in unslop by Damir Sokolovsky (references/signs.md, CC BY 4.0, commit 620163e), checked against three QA screenshots: desktop-home.png, tablet-text-200.png and phone-text-250.png.

## Audit

- Surfaces and color: no gradients, glows or washes. One accent (olive #5a6b2e), used on the finding numbers, the give-away bar, the strike lines and the export button. Light slop at most.
- Type: headings at weight 500, sentence case, no tracked uppercase labels. Figures in Menlo with tabular digits in the chart.
- Icons: none used; no emoji.
- Spacing: 4 px steps (8, 16, 24, 32, 48). Panels share one padding.
- Copy: no greetings, hype or exclamation marks; labels have no trailing periods.
- Components: one chart, one highlighted series, neutral bars for the rest; no pills or badges.
- Motion: one user-started, finite playback; nothing pulses.

## Found and fixed

- Desktop body text hyphenated mid-word ("hy-potheses", "ex-pected") although the column had room. Hyphenation now applies only under 48 rem, where enlarged text needs it.
- First QA run: at 200% and 250% text, label and value columns in the fact lists squeezed values to a few characters, and the phone page overflowed to 477 px of a 390 px viewport. Fact lists now put each label above its value, long tokens may wrap, and headings and panel padding shrink under 40 rem.
- First QA run: showing the app after loading moved the footer (layout shift 0.78 to 0.84). The status line now overlays and main reserves the first screen.

## Not changed

- The value column in the chart sits at the right edge of a 0 to 100 scale. Kept: the scale has to start at zero so the distance to majority reads true.
- The phone 250% screenshot is 33,598 px tall and could not be read at a useful size in one view; for that width the evidence is the QA overflow and narrow-column checks, which pass.

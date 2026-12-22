# Can pulse shape pick a marked continuation over a nearby peak at nearly the same level?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory plan before scoring

Given two labelled pulses and two candidate cuts, can pulse similarity
distinguish the next mark from a real off-mark peak within 3 dB? Compare
level, roughness and displaced templates. Unlike the open search in [#283](https://github.com/DenisSergeevitch/whales2human/pull/283),
excess peaks in [#594](https://github.com/DenisSergeevitch/whales2human/pull/594) or two supplied tracks in [#636](https://github.com/DenisSergeevitch/whales2human/pull/636), this asks about
rejection at matched level.

Reuse [S04](../SOURCES.md#s04-may-recordings), including previously inspected
timings and sound. Use the 27 launch clips of 20 and 23 May, scoring dates
separately. Use first-sheet rows as anonymous tracks and round marks to 60
kHz samples. No fitting. Repeated clicks, paths and clips on one date cannot
supply independent encounters. This tests measurement. There is no secure
individual or recipient assignment, hearing test or behavior forecast.

From click three onward on each row, take the two preceding marks on that row
and the current mark. Each must be >6 ms from every other mark. At each
center use the largest absolute departure from the mean within ±2 ms (first
tie), then demean and normalize ±1 ms around that peak. Require nonzero
pulses at all three and at the two reference centers shifted 30 ms earlier.
No clipping screen for the primary analysis.

Find a rival centered 20 to 80 ms on either side of the target, every 5 ms.
Keep centers >6 ms from every mark with a nonzero pulse and peak height
within 3 dB of the target. Take the closest in dB, then nearest in time, then
earliest. Score every such contest, with a first-per-row check. At the end of
both cuts conceal times and target labels. This retrospective choice set uses
the known mark to match levels. An off-mark peak could be a real click or a
delayed copy.

Prefer the higher mean absolute normalized correlation to both reference
pulses, maximized separately over shifts ±15 samples with zero padding.
Compare choosing louder, nearer to references in mean absolute dB difference,
nearer in mean absolute roughness difference (sum of squared adjacent
differences of normalized samples), and correlations against the displaced
references. Ties within 1e-9 count half. Also check both candidates at ≥5
preceding SD (20 to 5 ms before each center), neither clipping at .999 full
scale within ±3 ms. Report reference displacement contamination by other
marks.

Seek at least 25 contests per date, otherwise inconclusive. Require shape
above 60% and ahead of every rival on both dates and pooled after each
recorder deletion. Retire that preference if missed. Stable path structure
could help, but the shape may be equally preserved in echoes.

Report losses, exclusions, file dependence and examples. Recount the primary
comparison separately with another decoder. Require new recordings before
generalizing.

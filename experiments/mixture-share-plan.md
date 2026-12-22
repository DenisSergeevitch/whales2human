# Can we recover the share of a second catalogue group?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

Use historical [S01](../SOURCES.md#s01-dominica-dialogues), keys
1–4930, and Hellenic [S782M](../SOURCES.md#s782m-mediterranean-dialects).
These are familiar archives. Counts confirmed several labels
with ≥6 calls on two dates. No mixture errors inspected.
[#203](https://github.com/DenisSergeevitch/whales2human/pull/203)
fitted a mixture to one archive distribution. Here create mixtures
with known proportions on different dates. We know the row labels,
not the identity or presence of any particular source.

Use positive intervals, complete dates, supplied unit codes in
Dominica and nonempty socunit excluding UNK strings, Zakpylos
and PylosVeneti in HEL. Drop later calls strictly within 2 ms
on every gap of a retained row of the same length and date.
Repeat with all copies. Use fives in S01, fours in HEL. Keep
untyped calls in the timing analysis. Convert each gap to its
share of total duration. Use dates having at least six calls of
a group, first six in source order. For each ordered group pair
remove dates shared by those two groups. Require ≥2 qualifying
dates per group. Use earliest to train and latest to test if
both training dates precede both tests.

The reference is the mean shape per group. On the line joining
those references project the mean test shape to estimate the
fraction of the second group, clipped to [0,1]. Abstain at equal
references. Use test mixtures with 0, 2, 3, 4 or 6 of the six
calls from the second group. Take first rows in each sample,
repeat taking last rows. Compare absolute error with the midpoint
(lengths convey no information) and the same projection using
summed durations instead of shape, using 1/2 if tied. Average
fractions then partners then first groups equally. Report spurious
mixture at pure endpoints. Require lower mean error than both
controls and endpoint error below .25 in both catalogues,
retaining gains after omitting each group from both sides.
Need ≥4 groups and ≥10 ordered pairs per catalogue.

**Label challenge in S01.** For every unit use the last date with
≥10 typed calls and at least one NOISE call, lengths 3–10. Compare
the nearest other unit on a different date by total variation of
its type proportions, breaking ties lexically. Compare three
treatments of NOISE — drop, pool, or retain length-specific noise
labels. Require ≥3 units on distinct dates. Test how often pooling
changes the nearest neighbour versus dropping. For a placebo on
each unit-day, start with the typed calls only and mark as unknown
as many labels per length as there were NOISE samples of that
length. Require enough typed calls at each length and positive
remaining total. Average over 499 random draws (seed 49). Predict
more neighbour changes than in the placebo and lower average
pair distance when pooling than dropping. Also report the pure
volume effect by assigning equal noise fraction to each unit.
Need ≥5 units and gains retaining both signs after any unit omission.
[#1125](https://github.com/DenisSergeevitch/whales2human/pull/1125)
replaced distinctive types, not uncertain records.

Show paired group uncertainty, dates, exceptions and an independent
calculation. Report the challenge separately. Low coverage is
unresolved. A supported miss retires the respective forecast.
Shared dates, recurring individuals and uncertain unit attribution
limit interpretation.

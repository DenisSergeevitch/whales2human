# Plan: do two whales dive in step only while they are close?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** If two whales keep one dive rhythm only side by side, sight, touch or a shared patch of prey could explain it.
If they keep it a kilometre or two apart, sound becomes a likelier link. #507 left open how far this pair really moved apart, because nobody knew whose clicks were whose.

**Range.** sw19_241a/b, Norway, 29 August 2019. #1338 names the maker of 45 stretches of clicks heard on both tags. The delay is then travel time plus one unknown clock line.
Keep every line within 1 s and 50 ppm of 4230 s (#505) on which each named maker is heard first and no sound beats the straight line between the two depths, give or take 20 ms.
Range is delay times 1500 m/s, made horizontal with the two depths. Take the median over the lines, and one value per block of stretches less than ten minutes apart.

**In step.** Correlation of the two whales' minute depths over the hour around the block. Depth comes from pressure sensors (S160W), not from clicks.

**Score.** Spearman correlation of horizontal range with being in step. Chance: every rotation and mirror image of the series of ranges along the day. One-sided, farther means less in step.

**Rule.** "Closer, more in step" if p ≤ .05 and the correlation is -.3 or lower. Otherwise "no such link shown".

**Power**, assuming hours that share noise with their neighbours: a true link of -.4, -.6 and -.8 passes in 55%, 93% and 100% of 1,000 tries. No link passes in 3%.

**Seen before writing this.** The ranges: 30 blocks, median 867 m, 199 to 2,379 m, 27 of them with an hour of both depths. A block's range moves by 374 m (median) across the clock lines.
The published note that the pair was logged "diving synchronously", and their whole-day depth correlation of +.53 (#401). Not seen: how range and step go together.

**Limits known now.** One pair, one day, part of it under sonar exposure. Ranges exist only when shared clicks were heard, which itself needs the whales to be near enough.
A link would not show which comes first. The maker names rest on #1338, which is checked on this same pair, and the clock is assumed to drift in a straight line.

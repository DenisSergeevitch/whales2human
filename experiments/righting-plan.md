# Does a changed opening predict a return toward upright?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory before scoring

[S19A](../SOURCES.md#s19a-retagged-deployment) has no received levels.
Use the magnitude of the log ratio of the first inter-click gap to
that of the previous series by the **same local nonwearer role**.
Predict a bigger decrease in absolute bank over two seconds after
hearing the second mark on the potential recipient's recorder.
Neither the source nor hearing is confirmed. Shared movement or
recording geometry could affect both measured gaps and posture.

[#525](https://github.com/DenisSergeevitch/whales2human/pull/525)
tested sustained banks, [#536](https://github.com/DenisSergeevitch/whales2human/pull/536)
pulse spacing and roll path, [#567](https://github.com/DenisSergeevitch/whales2human/pull/567)
simultaneous banking and turning, [#32](https://github.com/DenisSergeevitch/whales2human/pull/32)
redistribution over three gaps vs absolute angular change. This test
has a signed target. Moving from 30° to 10° gives +20°, from 10° to
30° gives −20°. It does not use heading or pitch as the outcome.

Use the ten repeat-wearer deployments in [#609](https://github.com/DenisSergeevitch/whales2human/pull/609)
(one per date, four names) and corresponding [S06](../SOURCES.md#s06-depth-and-posture)
v2. Times, names, pitch, depth and previous studies are known, not
these roll scores. No unspent dates. Take consecutive nonfocal starts
(Focal 0, Whale >1) within role 1–30 s apart. Require unique starts,
positive first gaps ≤1 s, second click of the previous row before
the new start and no competing marked click within 2 ms of either
opening mark in either row through decision. Use first sensor tick
at or after click two. Require complete finite samples from −5 to
+2 s (nearest sample, halves up), depth ≥5 m and |pitch| ≤60° at
decision, and 30 s release guard from W02. Greedily retain first
per nonoverlapping two-second future window per tag.

Compare zero change and ridge forecasts. Baseline includes present
absolute bank, change toward upright in the preceding two seconds,
preceding two-second roll path, pitch, depth, depth change, both log
gaps, log time between starts and counts of wearer and other starts
in the 10 s before current start. Add only absolute log ratio. Use
radians wrapped to ±180° for roll, degrees for output. Hold each
wearer out, train on other wearers, standardize in training, ridge
penalty 10 on slopes in summed squared error, free intercept. Score
mean square error giving dates equal weight.

Require ≥40 retained, ≥3 wearers and ≥5 dates else inconclusive.
Require ≥2% lower error vs baseline, lower than persistence, positive
cue slopes in each fold and gain above at least 95% of 499 refitted
within-date circular cue shifts (seed 652). Retire if any score gate
fails. Show per-date counts, examples and date-deletion refits.
Check the same forecast at −3 s for the already elapsed movement
to −1 s, retaining acoustic covariates as a temporal negative control.
Check strict agreement of both role assignments in S01, exclude
29 April's disputed credits, and separately remove steep pitch
through follow-up. Recount independently. No causal interpretation.

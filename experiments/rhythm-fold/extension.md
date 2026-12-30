# Follow-up defined after seeing the primary result

29 December 2026 · [#4950](https://github.com/DenisSergeevitch/whales2human/pull/4950)
· Exploratory reuse of both artificial panels

The W2 rule switched decisions on 1,941 P5 backgrounds. Does requiring
invariance for **both** orders within each family keep useful coverage?
Before computing this extension, take the union of edges from the original
plan and the three corresponding P5 moves (672 to 928, 1440 to 1760,
2272 to 2528) over the same w = 595…896. Project once. Score by the maximum
of the W2+ and P5+ three-slot energies after that common projection. Require
the two search templates within each family to agree on the projected data.
Keep all other choices and the two panels fixed, recalibrating the same
one-based 3,960th noise score for this changed screen.

Report both four-cell tables, paired hits by mode and background false
alarms. I expect fewer disagreements at the cost of fewer paired W2 hits.
A single discordance breaks exact decision agreement. Less than half the
pairs recovered in either family would limit this approach even if the
screen agreed perfectly. Descriptive only. No new sample or formal second
test. Run `python3 -IB experiments/rhythm-fold/both.py` from the root.

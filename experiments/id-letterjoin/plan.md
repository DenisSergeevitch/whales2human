# Can an exported spectral string flag a wrong continuation?

2026-12-27 · @alitsvin with Codex · exploratory follow-up to #3570 (next letter) and #694 (timing choice). Test a single presented join including intact controls. A two-way choice can hide false alarms. No training, no caller labels.

Use #3570 audit.data unchanged on its four pinned files. In each ocean take strings of at least five letters with first four gaps finite and >=15 ms. Group by date and exact string length. Sort by (sum of first two gaps, numeric row ID). Greedily pair adjacent rows without reuse, accepting if larger sum <=1.10 times smaller, otherwise advance one. Pairing never uses letters beyond availability. Day matching does not guarantee simultaneous calls or different sources.

Take letters 1–3 as prefix and 4–5 as continuation. For each pair present both intact joins and both exchanged joins. Alarm only if prefix majority differs from BOTH continuation letters. Comparator alarms on letter 3 differing from 4. Count per date and pool. Primary measure is mean across paired dates of swapped alarm rate minus intact alarm rate. Report every date omission range and sensitivity, false alarm rates. Require in EACH ocean >=5 paired dates, >=100 pairs, positive difference after every date omission, equal-date sensitivity >=25% and false alarm <=5%. Otherwise reject operational use here. No tuning. Report equal-date expected precision at 5% swap prevalence as a scenario only.

Independent recount, within-date paired randomization, local and tighter timing challenges are diagnostics. Reused annotations may encode whole-row processing, receiver and position. This is a retrospective row integrity benchmark, not an online detector, natural error rate or whale identification.

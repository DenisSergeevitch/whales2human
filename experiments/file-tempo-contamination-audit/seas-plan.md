# Plan: are the Balearic and Hellenic recordings shown to differ in file tempo?

@lebedevilya with an AI agent · 27 December 2026 · exploratory, added after the result was known · corrects the wording of [#3185](https://github.com/DenisSergeevitch/whales2human/pull/3185) · the [first plan](plan.md) stays as it was

## Why

The [audit of T-1882](../../theories/current/file-tempo-contamination-audit.md) says that its pooled signal is "driven entirely by a sharp dialect split" and "confined entirely to Balearic recordings". It compares each sea with 50%. It never compares the two seas with each other. One sea above a line and one sea not above it is no test of a difference.

[@sergey-nechaev said this in review](https://github.com/DenisSergeevitch/whales2human/pull/3185#issuecomment-8095428863) on 26 December 2026. For equal dates he found a gap of 18.5 points that comes up in 10% of random deals of the sea names. The page was not changed. The pooled measure was not tested there.

**Known before this plan.** All numbers of the audit page, his comment, and a rough run of ours for equal dates (+18.5 points, range about −3 to +39, p about .10). For the pooled measure we knew the two values, 62.63% and 49.55%, and no test of their difference.

## Rules

1. **Calls and scores.** As in sections 3 and 4 of the [first plan](plan.md): 3 to 10 clicks, valid date, all gaps above zero, every copy of an exact repeat on one date and in one area left out, then `codacontam` = clean and `codamax` ≥ 0.80. Files are compared inside one date, area and group. Each pair of coda types that two files share scores 1 (same file faster in both), 0 (opposite) or ½ (tie).
2. **Unit.** One date in one sea. It carries its mean over file pairs, its summed score and its number of comparisons.
3. **Two measures, difference = Balearic minus Hellenic.** *Equal dates:* the mean of the date means. *Pooled:* summed score divided by the number of comparisons.
4. **Range.** Draw dates again with replacement, separately inside each sea, as many as the sea has. 10,000 draws, sorted, values at index 250 and 9,750 counted from zero, as in the first plan. The same draws give a range for each sea alone.
5. **Test.** Shuffle the names of the seas over the units, keeping the number of units of each sea. 10,000 draws. Two-sided p = (1 + draws with an absolute difference at least as large) / 10,001.
6. **Second question, these dates only.** Shuffle the file medians inside each visit and coda type as the first plan does, in both seas, and take the difference again. 2,000 draws, two-sided p as above. It keeps the recorded dates fixed. It can say that these recordings differ. It cannot say that other dates would.
7. **Leave out each unit once** and give the smallest and largest difference.
8. Random numbers: Python `random.Random(20261227)`, started anew for rules 4, 5 and 6.

## Runs

- **Main:** both filters.
- Both filters, without any date that was recorded in both seas.
- Both filters, with only the second copy of each double row left out, by the list of [T-3340](../mediterranean-repeats/README.md).
- All calls, no filter.

## What decides the wording

A difference is **shown** for a measure if, in the main run, p of rule 5 is below .05 **and** the range of rule 4 leaves out zero. Otherwise it is **not shown**. Not shown does not mean that the seas are alike.

- Shown for both measures: "dialect split" may stay as a difference between the two sets of recordings, with its size and range.
- Shown for one: the page names the one.
- Shown for none: the page says that the difference is not shown.
- "Confined entirely" goes in every case. No clear signal in the Hellenic calls is not a proof that there is none.

Rule 6 and the other three runs are reported and decide nothing.

**Which measure is primary?** The first plan calls a *filter* primary and gives no such name to a measure. Its condition for the two seas (C4) uses equal dates only. T-1882 planned equal dates and added pooling afterwards. So equal dates come first here, and pooled is reported beside it.

The frozen verdict `PARTIAL_DIALECT_OR_WEIGHT` cannot change: its rule does not use the difference.

## Programs

`seas.py` takes the scoring from `score.py` and writes `seas.json`. `seas_check.py` imports neither, reads the table by itself and uses other random numbers. Counts and values must agree to 1e-9, p values within .02 (.03 for rule 6) and ends of ranges within 1.5 points.

Source: [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), Balearic and Hellenic survey teams, SHA-256 as in the first plan. No new recordings.

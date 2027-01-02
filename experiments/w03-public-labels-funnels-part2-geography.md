# W03/T02 part 2 (2026-12-22) · F2 baselines, margins and base rates

Owner: @kirillkoncha · [#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258) · exploratory

Companion to [part 1](w03-public-labels-funnels-part1.md). Same public S01
table, same corrected rules (regular-five gate on the previous calls, as W03
states it). These cells were written after the corrected part-1 counts were
seen. Development and already scored dates are pooled here;
[part 5](w03-part5-date-split.py) splits them.

## Run

```
python3 -I experiments/w03-part2-geography.py "$D/S01/sperm-whale-dialogues.csv"
```

Output:

```
== part-2: F2 geography, margins, base rates, T02 co-occurrence on n=907 (EXPLORATORY) ==
F2: n=907 close=324 far=583 obs_joint_close=29/324(0.090) obs_joint_far=21/583(0.036)
F2_independence: rate_a_split5=0.186 rate_b_split5=0.176 E_joint_close=10.65 E_joint_far=19.16 (obs 29 / 21)
F2_2x2_fisher_close_gt_far=0.0008 (exploratory, no multiplicity guard)
F2_margins: close_pairs=324 negative=0.843(273/324) le_minus50ms=0.750(243/324) | far_pairs=583 negative=0.142(83/583)
F0_strict: n=14 close=3 far=11 joint_close=2 joint_far=0 (W03 as written: prev regular-five; new >=2 clicks)
== population base rates ==
codas=3840 split5=541(0.1409) regular_opening=185(0.0482)
nClicks=5: 2949/3840 (0.768) of which split5 0.1835
RECs_two_labels_each_ge2_codas=114
== T02 co-occurrence check on F2 (EXPLORATORY, not a forecast: frozen rules; midrank ties; one-sided HIGH cue rotation) ==
cue_rows=907
n=907 cueA_earlier_split5 AUC=0.577 p_rot=0.260 | cueB_prev_ends_1s AUC=0.499 p_rot=0.260 | reading=no_clear_order
```

The rotation p values differ slightly from part 1 (0.247/0.248) because the
two scripts use different random seeds.

## Results

1. **Base rates.** Regular-opening codas are 4.8% of the table (185/3840) and
   split-five codas 14.1% (541). No coda is both, which is why gating the new
   calls on a regular opening returned zero joint switches in the first
   draft. That draft's 1.5% admission and 64-fold pruning claims are withdrawn.
2. **Close excess.** 29/324 close vs 21/583 farther joint, against 10.65 and
   19.16 expected if the two new calls were split-five independently. Pooled
   one-sided Fisher p=0.0008. Part 5 shows the excess sits on development
   dates, mostly 2015-03-02, and not on the already scored dates.
   *Corrected 28 December 2026 ([#4038](https://github.com/DenisSergeevitch/whales2human/pull/4038)):*
   the close share is higher there too, but an excess is not shown.
3. **Margin.** 84.3% of close pairs and 14.2% of farther pairs have a negative
   margin. A negative margin follows from a short lag plus a split-five first
   gap, so it adds no evidence beyond the lag ([#778](https://github.com/DenisSergeevitch/whales2human/pull/778)).
4. **Cue A.** A co-occurrence check, not a forecast: AUC 0.577 against 0.499
   for the bout-transition rival, neither beyond its shuffle null.

## Limits

REC-local labels, no voice check; direct paths assumed for the margin; dates
pooled in this file. Not a held test, not a transfer, no progress-bar change.

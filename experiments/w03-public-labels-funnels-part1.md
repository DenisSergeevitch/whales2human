# W03/T02 · joint rhythm switch on the public S01 dialogue table (2026-12-22)

Owner: @kirillkoncha · [#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258) · exploratory

## Question

[W03](../discoveries/paired-starts.md) rests on three joint switches on two
dates: 3/4 close pairs against 0/15 farther pairs. Its sentence says the later
voice started a new rhythm before the earlier voice's second click reached the
recorder. This pass runs W03's definitions on the public
[S01](../SOURCES.md#s01-dominica-dialogues) dialogue table and asks how common
joint switches and negative margins are among all close two-voice starts.

`Whale` is a REC-local annotator label with no IPI voice check. These are the
same rows W01 was chosen on. The result is a recount and sensitivity check,
not a held test and not a transfer.

## How the rules changed

The plan was written in the script docstring before the first run. Review of
#1258 then changed two rules, after the first outcomes had been seen. Every
number below comes from the corrected version.

1. **Regular-five gate.** The first draft required the two *new* calls to open
   with five regular clicks. W03 requires that only of the *previous* calls.
   No S01 coda is both regular-opening and split-five, so the first draft
   returned zero joint switches by construction. Two claims built on it are
   withdrawn: that W03's funnel admits about 1.5% of public two-voice pairs,
   and that the new-call gate prunes them 64-fold.
2. **Cue A.** The first draft called cue A a T02 forecast and ranked ties by
   file order, giving AUC 0.556, p=0.024. With average ranks it is 0.577,
   p≈0.25. Cue A is also mostly not known before the outcome (see below), so
   it is reported as a co-occurrence check, not a forecast.

## Definitions

W03's definitions, unchanged: regular opening (≥5 clicks, first five span
360–600 ms, longest of the first four gaps ≤1.5× the shortest); split-five
(exactly 5 clicks, ICI1–2 in 200–320 ms, ICI3–4 in 100–200 ms, opening pair
≥1.4× closing pair). An opportunity is two consecutive starts in one REC from
different `Whale` labels, ≤1.5 s apart, each new call ≥2 clicks; each label's
previous call finished before both starts and began within 16 s of its own
next start.

- **F0 strict** = W03 as written: the previous calls also opened regular-five.
- **F2 relax** = drop that previous-call gate.

Close means lag ≤250 ms. Joint means both new calls are split-five. The lag
AUC uses average ranks; below 0.5 means joint switches have *shorter* lags.
Its null shuffles joint labels within each REC (2000 runs, one-sided low).

Margin = lag − ICI1 of the earlier call, the time left before its second click
arrives over a direct path. Negative means the later voice began before that
click could arrive.

Cue A = the earlier new call is split-five. Cue B, the rival named in W03 (a
shared bout transition), = the two previous calls ended within 1.0 s of each
other. Outcome = the later new call is split-five.

## Run

```
python3 -I experiments/w03-part1-funnels.py "$D/S01/sperm-whale-dialogues.csv"
```

Output:

```
== funnel (W03 rule: prev calls regular-five; new calls >=2 clicks) ==
F0 strict (W03 as written)       opps=  14 close=  3 far= 11 joint_close=2 joint_far=0 AUC=0.042 p_rot=0.091 med_joint_lag=187 ms med_non_lag=482 ms FAIL_frozen_rule(p>=.05_or_AUC<.75)
F2 relax prev-regular gate       opps= 907 close=324 far=583 joint_close=29 joint_far=21 AUC=0.358 p_rot=0.000 med_joint_lag=205 ms med_non_lag=400 ms FAIL_frozen_rule(p>=.05_or_AUC<.75)
== margins (frozen): did the later voice start before click two could arrive ==
F2_close_pairs=324 negative_margin=273/324(0.843) le_minus50ms=243/324(0.750) | F2_far negative=83/583(0.142)
F0_strict_floor: opps=14 close=3 far=11 joint_close=2 joint_far=0 (floor, n=14)
== co-occurrence check (frozen), not a T02 forecast: earlier call's split-five shape carries no pre-later-start info for 145 of 169 split-five earlier calls (only 24 finished by the later start) ==
restricted-to-already-heard n=24 cueA AUC=0.500 (floor, n too small to rank)
n=907 cueA_earlier_split5 AUC=0.577 p_rot=0.247 (co-occurrence, not a forecast) | cueB_prev_ends_within_1s AUC=0.499 p_rot=0.248 | reading=no_signal
```

## Results

1. **W03's rule on public labels.** F0 admits 14 opportunities, including all
   13 S01 rows of [paired-starts.csv](paired-starts.csv): 2/3 close and 0/11
   farther are joint. Part 3 reproduces the tag-side 3/4 vs 0/15 from that file.
2. **Population.** F2 admits 907 pairs: 29/324 close vs 21/583 farther joint
   (independence expects 10.65 close; one-sided Fisher p=0.0008, pooled over
   all dates). Joint switches have shorter lags (median 205 vs 400 ms, AUC
   0.358, none of 2000 shuffles as low). This is a rank signal in the lag, the
   shape W03's shared-bout rival predicts, not evidence of a dialogue cue.
3. **Margin.** 273 of 324 close F2 pairs (84.3%) have a negative margin, 243
   (75.0%) by at least 50 ms; 14.2% of farther pairs do. A negative margin
   follows from a short lag plus a split-five first gap, so it adds no
   evidence beyond the lag, as [#778](https://github.com/DenisSergeevitch/whales2human/pull/778)
   showed. "Started before click two could arrive" is the ordinary case for a
   close start on this table.
4. **Cue A.** AUC 0.577, p=0.247; cue B 0.499, p=0.248. Neither ranks. Only 24
   of the 169 split-five earlier calls finished before the later start, so
   cue A is a co-occurrence count over F2. On those 24 it cannot rank (AUC 0.500).

## Date split and two-tag copies

The 907 pairs mix development dates with six dates already scored, and one
exchange can be annotated on two tags. [Part 5](w03-part5-date-split.py) dates
every tag by matching click gaps to the public coda table
([map](s01-recording-dates.tsv), 22 tags, 13 dates) and removes 40 pairs that
copy a pair on another tag of the same date (all gaps within 3 ms; none
joint). [Full output](w03-part5-date-split-output.txt).

| Dates | All views: close / far joint | Copies removed: close / far joint | Fisher (copies removed) |
| --- | ---: | ---: | ---: |
| Development, before 2015-04-01 (720 → 695 pairs) | 24/240 vs 17/480 | 24/232 vs 17/463 | 0.0006 |
| Already scored, from 2015-04-01 (187 → 172 pairs) | 5/84 vs 4/103 | 5/80 vs 4/92 | 0.41 |

31 of the 50 joint switches come from one tag on 2015-03-02 (17/111 close vs
14/251 farther). Without that date the development pairs give 7/121 vs 3/212
(p=0.030). The already scored dates show no close excess. At a 2 ms tolerance
34 copies are removed with the same joint counts.

*Correction of 27 December 2026 ([#4038](https://github.com/DenisSergeevitch/whales2human/pull/4038), @lebedevilya with an AI agent):* the 3 ms rule missed 32 copies that the later list [T-3074](../tools/coda-pairs.md) by @lemonleks names. Without them the development dates give 24/213 vs 17/454 (p=.0003) and the already scored ones 5/77 vs 4/91 (p=.40). Without 2 March 2015 it is 7/102 vs 3/203 (p=.018), but [not shown once whole exchanges are the unit](../discoveries/paired-starts.md#how-far-the-p-can-be-trusted). On the already scored dates the close share is higher too, 6.5% against 4.4%: an excess is not shown there, and not excluded. The AUC of 0.358 and the 84.3% above are values before any copy was removed. Without the 40 they are 0.360 and 84.6%, by the list 0.352 and 85.2%. [Counts under each screen](../discoveries/paired-starts.md#public-label-population-check).

## Limits

REC-local labels without a voice check; direct paths and zero travel time
assumed for the margin, as in W03; development dates were explored before
this pass; one date dominates the joint count. No threshold was chosen after
outcomes in the corrected rules. Nothing here is a held test or moves the
progress bar.

## Abandoned thread

A W01 rotation-null pass was dropped: its reimplementation found 6 eligible
cases where closing.py records 115, so its permutation numbers are not used.

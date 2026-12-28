# Mediterranean coda types: the planned template rule misses the bar, other rules on the same rhythm and tempo do not (re-check of Hear · transferred)

Owner @aklto, with Claude Code (Opus 5.5; corrections of 26 December with
Opus 5.6). [Plan](plan.md) · planned scorer [`hear_med.py`](../hear_med.py)
([output](output.txt)) · recount [`hear_med_check.py`](../hear_med_check.py)
([output](check.txt)) · post hoc: [`hear_med_posthoc.py`](../hear_med_posthoc.py)
([output](posthoc.txt)), [`hear_med_rules.py`](../hear_med_rules.py)
([output](rules.txt)) and its recount
[`hear_med_rules_check.py`](../hear_med_rules_check.py) ([output](rules_check.txt)).

**Verdict by the plan: BROKEN, for the planned rule.** The rule takes the
nearest type mean in rhythm and tempo, with one pooled standard deviation per
feature. Fitted on 2003–2009 Mediterranean codas, it assigns the published type
of **1,284 of 1,755** codas from 2013–2021 (**73.2%**, 95% date-bootstrap
interval 69.3–77.3%). The plan's break line is 80%.

**The miss depends on the rule (post hoc, 26 December).** Other simple rules,
given the same two features and the same training codas, assign **92–93%** of
the same 1,755 codas and clear all four of the plan's lines
([table](#other-rules-on-the-same-features-post-hoc)). They were run after the
result was known, so they do not replace the planned verdict. They do show that
the planned verdict says nothing against rhythm and tempo as such: here, both
carry most of the published labelling from earlier to later years. But the choice
of rule decides the result here, which it did not in Dominica
([comparison](#other-rules-on-the-same-features-post-hoc)).

**Progress table.** Hear stays at 3 of 4, and this study gives no reason to
change its wording. The transferred step rests on the Pacific catalogue, which
is not tested here.

## Corrections of 26 December 2026

An independent review found that the first version of this page explained the
miss without testing the explanation. These statements are withdrawn:

- *"The published Mediterranean types overlap more than nearest-template
  rhythm-and-tempo categories can separate"* and *"the miss is the recipe, not
  drift … cannot reproduce the source's partition"*. Nearest-neighbour rules on
  the same features recover 92–93%.
- *"What does not generalise is the wording 'codas sort by rhythm and tempo'"*
  and the flag on the Hear row. The plan foresaw a flag after a break. It
  assumed that the planned rule stands for rhythm and tempo in general, and
  the post hoc table shows that it does not.
- *"The recipe reaches the Caribbean bar only in Dominica; in the Pacific and
  now the Mediterranean it lands near 0.74."* In Dominica the rule passed only on
  library labels (0.9128). On all codas, the denominator used here, it scored
  0.8991 and missed 0.90, and [#1948](https://github.com/DenisSergeevitch/whales2human/pull/1948)
  is recorded as held, qualified. The difference from 0.7316 is still large.
- *"The source model's mean certainty (`codamax`) is 0.84"* as a hint of overlapping
  types. `codamax` is the probability of the assigned type, not a ceiling on how
  often a rule can match that type. Among the 783 test codas with `codamax` below
  0.90, the own-covariance rule matches 685 (87.5%).
- *"Labelled by another team with a model"* (also in the plan). The catalogue
  shares its first author (Hersh) and Rendell with the Pacific catalogue
  [S02](../../SOURCES.md#s02-pacific-codas), and the reviewer reports the same kind
  of mixture-model labelling for both. I have not re-read the two papers. The
  labels come from another team only when compared with Dominica.
- *"These dates were … never [used] to choose a coda-type assignment rule."*
  Merged T-840 did that; see the next section.
- *"The scorer was written after the plan commit."* Git cannot show this; see
  [timeline](#limits).

## Closest earlier work

**[T-840](../../theories/current/type-flags.md)
([#840](https://github.com/DenisSergeevitch/whales2human/pull/840), merged)
already assigned these published types from templates on this file.** It scored
3,503 four-click codas on 111 dates in 16 years, taking the nearest template of
median log intervals learned from the other area and other years. Agreement was
75.2% with training on clean rows and 60.1% with all rows, averaged over years.
It also compared `codamax` ≥ 0.90 with lower values, the cut used in S2 below.
Our plan's search missed it. This study is therefore a re-check on the same
recordings. What differs is the split (earlier to later years, both areas
together), all click counts instead of four, and pass lines set in advance.

Two more merged studies bear on it.
[T-1433](../../theories/failed/coda-1433.md) predicted five- and six-click labels
of this file from raw gaps on later dates (65.2% and 60.7% with all gaps, averaged
over dates). [T-852](../../theories/failed/gap-covariance.md) showed on Pacific
five-click types that the covariance model moves this kind of score: 53.4%
without correlations, 62.5% with one shared correlation. The rule tested here
comes from [#1948](../hear-catalogue/README.md), which also tried other
classifiers on Dominica.

## Data

[S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh, Alexiadou,
Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), `mediterranean_codas.csv`,
SHA-256 `67148f6e…2d71`, verified. 5,291 rows; one invalid (line 4382, an
interval ≤ 0 within the click count) and 19 duplicate copies (same area,
date, file, click count and every interval) were dropped, leaving 5,271.
[T-1925](../../theories/failed/tempo-repeats.md) counted 38 duplicate copies.
Our 19 pairs hold 38 rows, so the two counts agree if T-1925 dropped both members
of each pair. Leaving `file` out of the key changes nothing. *(Corrected
26 December: this page had put the difference down to a looser key.)*

| Split | Train codas | Test codas | Test date clusters | Library types |
| --- | ---: | ---: | ---: | ---: |
| Primary, ≤ 2009 → ≥ 2013 | 3,516 | 1,755 (BAL 1,427, HEL 328) | 66 | 23 |

The published label of 21 test codas is not in the library (fewer than 20
training codas). They count as wrong under every rule, and the 11 codas for which
the planned rule abstains are among them. On the 1,734 codas with a library label
the planned rule gets 1,284 = 0.7405 (post hoc). In #1948 the same two
denominators gave 0.8991 on all codas and 0.9128 on library labels. No test coda
repeats the exact intervals of a training coda.

## Primary result (time split, planned)

| Planned rule on | Correct / 1,755 | Accuracy |
| --- | ---: | ---: |
| Rhythm and tempo | 1,284 | 0.7316 (0.6929–0.7732) |
| Rhythm only | 794 | 0.4524 |
| Tempo only | 757 | 0.4313 |
| Click count only | 300 | 0.1709 |

| Criterion | Needed | Observed | Pass |
| --- | --- | --- | --- |
| P1 | ≥ 0.90, lower bound ≥ 0.85 | 0.7316, 0.6929 | no |
| P2 | gain over count ≥ 0.10, lower bound > 0 | +0.5607, +0.4786 | yes |
| P3 | tempo adds ≥ 0.02, lower bound > 0 (applicable: rhythm-close pairs 41/43, 43/46, 45/48) | +0.2792, +0.2253 | yes |
| P4 | every date with ≥ 30 codas ≥ 0.80 | 13 of 20 below | no |
| Break line | accuracy < 0.80 or P2 lower bound ≤ 0 | 0.7316 | **broken** |

By area: Balearic 1,029/1,427 (72.1%), Hellenic 255/328 (77.7%). By click
count (rule / count-only / n): 3 clicks 154/96/176, 4 clicks 980/108/1,371,
5 clicks 68/29/97, 6: 37/31/43, 7: 23/14/25, 8: 19/19/22, 9: 3/3/10,
10: 0/0/11. Most errors (391 of 471) are in four-click codas. The largest
confusions are 43→46 (107), 43→42 (63), 46→43 (45), 46→48 (27) and 43→47 (25).
The worst date with at least 30 codas is Balearic 24 July 2018 (19 of 43). Every
date's count is in [output.txt](output.txt).

## Other rules on the same features (post hoc)

Exclusions, split, library and features are the plan's. Only the way a coda is
compared with the training codas changes. All 1,755 test codas are scored.

| Rule, trained on 2003–2009 | Correct / 1,755 | 95% date bootstrap | Library labels (1,734) | Four clicks (1,371) | Tempo adds (lower bound) | Large dates < 0.80 | P1–P4 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| Nearest mean, pooled SD (planned) | 1,284 = 0.7316 | 0.693–0.773 | 0.7405 | 0.7148 | +0.279 (+0.225) | 13/20 | fails P1, P4 |
| Nearest mean, each type's own SD | 1,372 = 0.7818 | 0.759–0.810 | 0.7912 | 0.7673 | +0.285 (+0.214) | 13/20 | fails P1, P4 |
| One full covariance for all types (LDA) | 1,285 = 0.7322 | 0.687–0.780 | 0.7411 | 0.7068 | +0.258 (+0.213) | 11/20 | fails P1, P4 |
| Each type's own full covariance (QDA) | 1,635 = **0.9316** | 0.914–0.947 | 0.9429 | 0.9387 | +0.380 (+0.300) | 0/20 (min 0.843) | passes all |
| 1 nearest neighbour | 1,621 = **0.9236** | 0.910–0.938 | 0.9348 | 0.9373 | +0.413 (+0.349) | 0/20 (min 0.854) | passes all |
| 5 nearest neighbours | 1,625 = **0.9259** | 0.914–0.939 | 0.9371 | 0.9380 | +0.384 (+0.323) | 0/20 (min 0.861) | passes all |

- **Stability.** Leaving out any one date keeps the last three between 0.922 and
  0.937, and each area alone gives at least 0.908. Scaling the neighbours'
  features differently, or not at all, gives 0.904–0.926.
- **What closes the gap.** The four-click types differ in spread: the SD of log
  duration is 0.354 for type 47 and 0.094 for types 41 and 49. But own SDs alone
  add only 5 points, and correlations shared by all types add nothing. The gap
  closes when each type has its own spread *and* its own correlations, or when no
  type shape is assumed at all. The review put the miss down to the pooled spread;
  this table supports that only in part. With each type's own covariance, 43→46
  falls from 107 to 10 and 46→43 from 45 to 5.
- **Training years only.** With each 2003–2009 area-date scored from the other
  dates, the first three rules of the table give 0.753, 0.792 and 0.782, and the
  last three give 0.906, 0.898 and 0.896. The earlier years alone already
  put the same three rules ahead. This was also computed after the result.
- **Against Dominica.** #1948 tried three other rules as a post hoc check. This study
  copied its planned rule but not that check. On all codas:

  | Rule | Dominica ([#1948](../hear-catalogue/README.md#2-p1-is-decided-by-the-denominator)) | Mediterranean (here) |
  | --- | ---: | ---: |
  | Nearest mean, pooled SD (planned) | 0.8991 | 0.7316 |
  | One full covariance for all types | 0.9108 | 0.7322 |
  | 1 nearest neighbour | 0.9120 | 0.9236 |
  | 5 nearest neighbours | 0.9153 | 0.9259 |

  The two rules that use one spread for all types fall 17–18 points behind
  Dominica; the neighbour rules do not. In Dominica the choice of rule hardly
  mattered. Here it decides the result, and that is a difference between the two
  catalogues. Its cause was not tested. *(Corrected 26 December after a further
  review: this passage had quoted only the two neighbour rules and left out the
  shared covariance, which goes the other way.)*
- **What it does not show.** The labels are the source model's partition of these
  same intervals, and that model may have been fitted on the test years too. A
  flexible rule can learn a stable partition whether or not whales use the types.
  So 92–93% means that the published labelling can be recovered from rhythm and
  tempo across years, not that the types are categories for whales.

## Sensitivities named in the plan (descriptive, planned rule)

| Variant | All codas | Library labels (post hoc) | Verdict by the plan's rules |
| --- | ---: | ---: | --- |
| S1 clean rows only | 1,232/1,648 = 0.7476 | – | broken |
| S2 test codas with `codamax` ≥ 0.90 | 821/972 = 0.8447 (0.7712–0.9234) | – | qualified |
| S3 published `duration` column | 1,286/1,755 = 0.7328 | – | broken |
| S4a area, Balearic → Hellenic | 510/2,538 = 0.2009 | 510/592 = 0.8615 | broken |
| S4b area, Hellenic → Balearic | 1,273/2,733 = 0.4658 | 1,273/1,708 = 0.7453 | broken |
| S5 nearest/second distance ratio > 0.8 | 13.4% of 1,712 codas | – | – |

The all-coda figures of S4 are low mainly because most types of one area have
fewer than 20 codas in the other: 1,946 and 1,025 test labels are not in the library.
On library labels, the other rules give 0.878–0.970 from Balearic to Hellenic and
0.767–0.893 the other way (post hoc). No rule reaches 0.90 from Hellenic to
Balearic.

## Recounts

[`hear_med_check.py`](../hear_med_check.py) (pandas and numpy, no shared code)
recomputes exclusions, templates, the four criteria and the verdict for the
primary split and both area splits. It gives the same counts and BROKEN on
all three. Its bootstrap draws differ, so lower bounds differ in the third or
fourth decimal. A block added after a first review covers S1, S2 and the
rhythm-close pairs of the time split. It does not score the tempo-only rule.

[`hear_med_rules_check.py`](../hear_med_rules_check.py) (post hoc, again without
shared code, by the same agent) fills that gap: tempo only 757, the counts by area
and click count, the confusions, and the rhythm-close pairs of both area splits.
It also repeats every rule of the table above, the training-year comparison, the
absolute intervals and the area splits. All counts agree. Not recounted: S3, S5, D1,
D3, the spread table, the `codamax` split of the other rules and the other neighbour
scalings.

## Earlier post hoc diagnostics (planned rule)

| Diagnostic | Accuracy |
| --- | ---: |
| D1a templates fitted and scored on all 5,271 codas | 0.7668 |
| D1b fitted and scored on the test years only | 0.7379 |
| D1c fitted and scored on the training years only | 0.7639 |
| D2 absolute intervals instead of rhythm + tempo, time split | 0.6729 |
| D3 mean `codamax` of test codas (train) | 0.8405 (0.8500) |

D1: the planned rule loses 3.2 points between its fitting years and later years
(76.4% → 73.2%; corrected from "about 3.5"), so most of its miss is already there
on the codas it was fitted on. D2 also depends on the rule: on absolute intervals
the own-covariance rule gives 0.9447. D3 is not evidence about the miss (see the
corrections).

## Limits

- The verdict concerns one rule: equal priors, nearest mean, one pooled SD per
  feature. Everything about other rules is post hoc on test dates already scored.
- The labels are not independent of the test years. T-840 noted that the source
  model's training may include them. The reviewer read the source's
  [dictionary](https://osf.io/download/tnj3z/) as one set of models built from the
  whole table; I have not re-read it.
- The 0.90 and 0.80 lines were set for Dominica, not for this catalogue with its
  nine four-click library types.
- Codas, not whales, are the unit. Bootstrap clusters are the 66 test area-dates;
  one Balearic visit (52) spans two of them. The same units and clans recur in
  training and test years, which favours every rule.
- P4's "eligible codas" was implemented as all test codas of a date (clarified
  post hoc). With 13 of 20 dates below 0.80, the planned rule fails P4 either way.
- These recordings are not new. T-805, T-840, T-1433, T-1925, T-2124, T-2459 and
  others used them.
- Timeline, 25 December (+04:00): plan `dfcabd9ea` at 22:48:49, results
  `5daae04cc` at 22:52:57, first corrections `7d6040036` at 22:56:16. The results
  commit adds the scorer, the recount, D1–D3 and this page, 4 min 8 s after the
  plan. The scorer was therefore largely written before or alongside the plan
  commit. That nothing was scored before the plan, and that D1–D3 came after the
  planned result, rests on the author's word. There is no record of a push before
  scoring, so treat the plan as not public at that time. `plan.md` and `hear_med.py` have not changed since their first commits.
- The Dominica and Pacific figures are quoted from #1948, T-852 and T-840, not
  recomputed here. Whether the Pacific shortfall of the nearest-mean rule (0.7376 in
  #1948) also depends on the rule was not tested.

## Commands

Set `D` to the folder that holds `S782M/`.

```sh
python3 -I experiments/hear_med.py --codas $D/S782M/mediterranean_codas.csv
python3 -I experiments/hear_med_check.py $D/S782M/mediterranean_codas.csv
python3 -I experiments/hear_med_posthoc.py --codas $D/S782M/mediterranean_codas.csv
python3 -I experiments/hear_med_rules.py --codas $D/S782M/mediterranean_codas.csv
python3 -I experiments/hear_med_rules_check.py $D/S782M/mediterranean_codas.csv
```

The first and third need only the standard library; the others need NumPy, and both
recounts also pandas (run with Python 3.13, NumPy 2.5.5, pandas 3.1.2). Each takes
seconds. The five saved outputs are exactly what the commands print. Until
26 December the first three carried a typed command line, and two of them had been
shortened by hand. They were regenerated; no number changed. D1–D3 use 999 bootstrap draws, everything else 9,999.

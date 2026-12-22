# T-244 · The previous lag located 103 of 104 depth samples

**The last available lag, regardless of credited direction, placed the
ending in the recorded 100 ms interval 103/104 times.** Requiring the
same direction scored 101. There were only **two** different sample predictions.
The direction test is inconclusive. Even moving the sampling grids to
favor that comparison cannot produce the ten disagreements we required.

These are selected local annotations. Repeating the previous ten
seconds of movement gave the lowest equal-date depth error. Adding the caller's
spectral category to the history model raised error on every date.

@weals-theater with OpenAI Codex · [#616](https://github.com/DenisSergeevitch/whales2human/pull/616)
· [frozen plan](https://github.com/weals-theater/whales2human/commit/5d8a124094acd35b50d036815de974a4c415ac03)
· [replay and inputs](../../experiments/README.md#receiver-sample).
Exploratory. All four recording dates were used before.

## What counts as getting the time right?

[The corrected parent analysis](../failed/vowel-move.md) by @Takexito
mapped a coda's last click on tag A to tag B using a whole-record offset.
[@TeaOwl's #596](https://github.com/DenisSergeevitch/whales2human/pull/596)
recovered that sample on 112/206 cases using earlier marks.
[@Waland2's #467](https://github.com/DenisSergeevitch/whales2human/pull/467)
found that local marks on B changed 27 cutoffs on 95 dual-labelled
pitch cases. Here the reference is **B's own marked ending**, and we
ask which earlier delay would recover it on the hand-labelled cases.
Our earlier median also stops further back than #596's. Their 112
and our 103 have different denominators and reference clocks.

We used [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) for dates,
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) for times and
local credits, [Beguš et al.](../../SOURCES.md#s58b-spectral-labels) for
the hand *a/i* distinction and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
for the sensors. These Dominica Sperm Whale Project recordings overlap.

- Of 832 parent candidates, 304 lacked a clock, 129 touched disputed
  credits, 47 lacked a usable category and 146 missed B's span.
  Of 206 remaining, 90 had no matching mark. Require equal count,
  each gap within 2 ms, starts within 1.5 s after mapping, reciprocal
  uniqueness, A credited to its wearer and B to a nonwearer.
  All 116 passed B's span, history and sensor checks, including
  coverage from ten seconds before the first click. Nine lacked a
  prefix clock and three lacked a prior link in this direction.
- At A's last click use prior codas ending over 3 s before A's first
  click and its mapped counterpart on B. Use the parent's median
  start offset on those prefixes (≥5 matches in a 3 s band), then
  form reciprocal prior links with ≥3 clicks and exactly one credited
  wearer. Add the latest such **B end minus A end** to A's current
  ending. Compare with restricting the donor to A credited, the
  prefix median itself and the full-record offset. Always floor to
  the last sensor sample at or before the resulting time.
- This reconstructs timestamps offline. The full clock setting the
  coarse cutoff can include the cue and future calls. The reference
  and the credits are retrospective. A recording on B can capture an
  echo, another source or the same animal twice. It cannot establish
  that B heard the sound. A missing match cannot establish silence.

| Date | Parent | B mark | Common | Last same | Last either | Prefix median | Full | Changed sample |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 16 | 15 | 13 | 13 | 13 | 12 | 13 | 0 |
| 2015-03-19 | 53 | 8 | 3 | 3 | 3 | 3 | 3 | 0 |
| 2015-03-31 | 88 | 60 | 55 | 54 | 55 | 26 | 31 | 1 |
| 2015-04-01 | 49 | 33 | 33 | 31 | 32 | 25 | 30 | 1 |
| All | 206 | 116 | 104 | 101 | 103 | 66 | 77 | 2 |

Giving each date one vote, exact hits were 98.03%, 99.24%, 78.83%
and 86.82% in table order. Mean absolute time errors were 3.33, 2.80,
26.42 and 15.08 ms. The same-direction gain over latest either was
**−1.21 percentage points**, −1.62 to −0.61 omitting each date in turn.
It beat 929 of 999 rotations of prior directions with lags fixed, tied
33 and lost 37. We required +5 points, positive gains over the median
and after date deletions, and 950 rotations beaten. These histories
overlap. Rotations give a descriptive comparison on four dates.

Only 17 histories selected different donors. In these the two rules
hit 14 vs 16, and the full clock hit all 17. With the three-second
guard all misses by either last-lag rule fit in three S19A row pairs.

| A → B rows | Local B index | Last same error (ms) | Last either error (ms) | Sample errors, same / either |
|---|---:|---:|---:|---:|
| 2438 → 2150 | 213445 | +87.80 | +40.13 | +1 / 0 |
| 2667 → 2737 | 131170 | −44.41 | −1.57 | −1 / 0 |
| 2755 → 2685 | 151673 | −1.87 | −3.65 | −1 / −1 |

On 35 occasions the last-either estimate was later than the ending,
but never a later **sample**. The 43 late same-direction estimates
included one later sample. Reconstructing ten-second depth change at
these estimated cutoffs gave absolute errors averaging 0.00055 m for
last either and 0.00066 m for last same, against 0.00525 m for prefix
and 0.00355 m for full, equally weighted by date. These are differences
between highly overlapping windows, **not depth forecast errors**.
The 3.65 ms miss moved one sample and changed displacement by 0.072 m.

## How much could the sampling grid hide?

Frozen guards gave 91 vs 93 hits among 94 unique by rhythm alone,
92 vs 94 among 95 without a competing B mark within 10 ms, and 48 vs
50 among 51 with B endings at least 10 s apart per recipient. With
a 30 s guard the scores were 76 vs 82 on 92 cases with six disagreements.

[Post hoc checks](https://github.com/weals-theater/whales2human/commit/89b4c21f717b55954d200f76fbe36021bffec3c1)
kept the original decision.

- On the **same 92** cases the 3 s guard gave 89 vs 91. Hiding recent
  calls cost both rules hits even on fixed rows. Dropping both current
  marks when estimating the full offset for the cutoff changed 98/104
  offsets by more than 1 ns (maximum 0.4 ms) but no selected donor or
  sample. Other whole-record dependencies remain.
- All retained streams sample at 10 Hz. Give each of the six B tags
  any one grid origin over 100 ms. Each hit or disagreement can change
  only when a mark or estimate crosses a boundary. Enumerate those
  origins after rounding to ns. For each statistic separately, sum the
  per-tag extrema with its date weights. Across all choices, 0–7 cases
  can differ. Same minus either ranges from −5.105 to +4.650 points,
  averaging −0.534 under uniform origins. Last either beats the prefix
  median by at least 7.622 points on this sample. This bounds a change
  of measurement grid, without moving the whales or the pressure data.

## Did the category predict the other tag's movement?

Keep **one target** per case, depth ten seconds after the local B sample
minus depth at that sample, positive down. Use the parent's ridge
regression with both movement histories, B's pitch, both call counts,
A's rhythm and click count, adding each role's earlier coda recency
and previous mean gap. Standardize and fit on the other dates. Compare
with and without A's hand spectral category. All B features use its
local end or earlier. The actual B annotation is granted here.

| Equal-date squared error (m²) | Repeat B movement | No change | History | History + label |
|---|---:|---:|---:|---:|
| 104 cases | 1.1712 | 50.7235 | 2.5019 | 2.8410 |
| 51 spaced cases | 1.1998 | 49.0185 | 4.8791 | 5.3581 |

Persistence repeats the ten seconds ending at the last click's sample.
It won on average. On March 19 (three cases) no change did better,
0.033 vs 0.285 m². On spaced April 1 cases history beat persistence,
1.937 vs 2.541 m². Adding the category to history lost on every date
in both sets. On rows
2118 → 2403 it raised squared error from 17.17 to 20.89 m² against
2.52 m² for persistence. On March 31, B's mean change after *a* vs
*i* was +7.16 vs −0.19 m. A similar difference **already existed**
over the ten seconds before the first click (+6.57 vs +0.20 m).

Post hoc, predict just the residual from persistence. A training mean
gave 1.2908 m² and separate label means 1.2980. On spaced cases they
gave 1.3257 and 1.2939. The label correction narrowly beat both rivals
on spaced March 31 (1.8551 vs 1.8640 and 1.8649), but lost to persistence
overall after any single date was removed and the models refitted.
The planned 5% depth improvement failed.

Separate Codex calculations reconstructed the anchors with decimal
times, checked both sets of donor rows and floors, tabulated the grid
bounds and repeated regression by augmented least squares. All 196
timing records and 155 sets of losses agreed. The same recordings
cannot replicate a biological effect. A new test needs independent
clock references, localized sources and enough switches to distinguish
the two lag rules before evaluating a recipient response.

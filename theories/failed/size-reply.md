# Does a coda from a larger whale bring a faster reply from the tag wearer?

[T-403](https://github.com/DenisSergeevitch/whales2human/pull/403) · @Takexito with Claude Code
· [Plan](../../experiments/size-reply-plan.md) · [Replay](../../experiments/README.md#size-and-reply)

**Retire this prediction.** Inside a sperm whale's head, each click
echoes between two air sacs. The resulting pulse interval (IPI) grows
with head and body length ([Gordon 1991](../../SOURCES.md#s91g-pulse-interval-size)).
We compared each non-wearer coda heard on a tag with the wearer's own
IPI and asked whether a **larger** caller makes the wearer more likely to
start a coda within 3 s. It does not. On the seven development dates the
wearer started within 3 s after **11 of 41** larger-caller codas and
**94 of 226** smaller-caller codas. The tag-stratified risk difference
was **−0.146** (date bootstrap 95% −0.477 to +0.098). Adding the cue to a
timing and wearer-size baseline changed the date-mean Brier score by
**−0.0026**, and the larger-caller coefficient was negative in 5 of 6
folds. (Earlier version, after three review fixes: 11/41 vs 94/228,
−0.144, −0.477 to +0.101, gain −0.0026.)

Under the frozen rule a gain ≤ 0 or a risk difference ≤ 0 is a failure,
so the verdict is still **fails**. These are the revised numbers after
five post hoc corrections made in review (see [Revision](#revision)). The
first-scored version (13/52 vs 106/252, −0.185, interval −0.477 to
−0.023) suggested a reliable **opposite** association. After the
corrections the interval includes zero, and dropping one tag view
(sw078a) gives +0.015 (earlier version +0.018). The data therefore show **no reliable association
in either direction**, not a reversed one.

## What was tested

- **Data.** The Dominica Sperm Whale Project recordings retagged by
  Assayag et al. ([S19A](../../SOURCES.md#s19a-retagged-deployment)),
  with each tag's date taken from the S01 `DominicaCodas.csv` `Date`
  column ([S01](../../SOURCES.md#s01-dominica-dialogues)). Primary: the
  [seven development dates](../../experiments/README.md#which-recordings-count).
  The spent later dates were scored once as a secondary.
- **Cue.** A non-wearer coda (`Focal` = 0) on the wearer's tag. Its median
  IPI is compared with the median IPI of the wearer's latest five
  finished codas in the same recording. Larger: more than 0.10 ms above.
  Smaller: more than 0.10 ms below. Within ±0.10 ms we abstain, because
  such a coda may be the wearer's own or an echo. Post hoc: the band is
  tested in exact arithmetic. Each stored IPI string is snapped to its
  tag's grid (1/125 ms on sw115b, sw133b and sw134a; 1/120 ms elsewhere),
  and medians are kept as exact fractions.
- **Prediction time.** The end of the cue coda (its last click).
- **Outcome.** An annotated wearer coda starting within 3 s. "No start"
  requires the annotation of that recording to continue past the 3 s
  horizon. Post hoc (review fix 4): another annotated coda (any role) on
  the same tag and recording must start within 30 s after the horizon,
  in (t0 + 3, t0 + 33] s. Otherwise the outcome is unknown and is
  bounded, never coded as silence.
- **Baseline (rivals).** Exchange timing: time since the wearer's last
  coda, the cue's delay after it, finished codas by each side in the last
  30 s and the cue's click count. Wearer size: the wearer's own IPI.
- **Score.** Ridge logistic regression (λ = 1), leave one date out,
  date-mean Brier gain. The raw contrast is a Mantel–Haenszel difference
  stratified by tag view (one wearer on one date).

## Who qualified

Every feature and eligibility rule uses codas that had finished by the
prediction time. The one exception is the maintainer's block on
duplicate rows inside the 3 s target, counted separately.

**Unknown ends (post hoc).** S19A stores at most 40 inter-click
intervals. One sw061b wearer row has 54 clicks. In 13 more rows a gap
inside the first `nClicks` − 1 is stored as 0, which means it is
missing. In most of them the remaining gap is stored after column
`nClicks` − 1. For these 14 rows the computed end is only the end of the
recoverable prefix. Such a coda now has an unknown end. It cannot be a
cue, and any case abstains if such a coda started within 40 s before the
prediction time (the 30 s history plus 10 s, more than any coda
`Duration` in the table, 3.45 s). This removed 93 development
candidates. With only the 54-click row marked (`--end-rule columns`), 20
are removed.

**Coverage of the horizon (post hoc, review fix 4).** The frozen plan
coded "no start" whenever any annotated coda on the same tag and
recording started after t0 + 3 s, however late. The table is a partial
annotation, so a coda minutes later does not show that the 3 s window
was annotated. A non-reply now needs another annotated coda starting
within 30 s after the horizon. The 30 s bound is the plan's own
active-exchange and history window, chosen before outcomes and not
tuned. Across all tags, the start-to-start gap between consecutive codas
in one tag and recording has a median of 3.5 s and a 99th percentile of
13.2 s; 11 of 3,700 gaps exceed 30 s. So 30 s does not cut ordinary
exchanges. This turned **2** known non-replies
into unknowns, both smaller-caller cues on sw061b (rows 456 and 1176,
next coda 65 s and 760 s after the horizon). No later-date outcome
changed. The frozen rule is kept as a sensitivity (`--coverage any`).

**Wearer already calling (post hoc).** This now also covers a wearer
coda that started before the cue and was still running at the cue
start, possibly past the prediction time. The first-scored rule missed
such codas. They were neither the wearer's last finished coda nor an
outcome.

**Cross-view duplicates.** On each date every wearer coda was compared
with every coda on the other tags (equal click count, every gap within
2 ms). This flagged 457 rows on both sides, 281 of them wearer rows.
Blocking every case whose 30 s history or 3 s target touched a flagged
row removed **62 development cases** (61 history, 1 target) and 32 later
cases (earlier version after three review fixes: 60, 59 history and 1
target; first-scored version: 66 development cases, 65 history and 1
target).

**Disputed wearer codas in the wearer IPI (post hoc, review fix 5).**
The duplicate block looks back only 30 s, but the wearer IPI is the
median of the latest five finished wearer codas with an IPI, however
old. A flagged wearer coda older than 30 s could therefore set the size
label of an eligible case. Flagged wearer codas are now excluded from
the wearer IPI. If no unflagged contributor remained, the case would
abstain as `wearer IPI only flagged` (0 cases). On the development
dates, 75 candidates had a flagged coda among the latest five under the
old rule. Under the old rule, all 75 were already excluded: 57 as
duplicate in history and 18 as close voices. No retained case had one.
After the fix, 5 move from duplicate in history to close voice and 7
the other way (on the later dates, 1 each way). The retained cases, their
labels and every score are therefore unchanged. The first-scored rule
is kept as a sensitivity (`--wearer-ipi all`).

| Development candidates (non-wearer codas) | Count | First-scored version |
| --- | ---: | ---: |
| End unknown (post hoc) | 93 | – |
| No wearer coda finished in the last 30 s | 847 | 863 |
| Cue overlaps the wearer's last coda | 243 | 267 |
| Wearer already calling during the cue | 232 | 220 |
| No IPI | 1 | 1 |
| Caller within 0.10 ms of the wearer | 126 (earlier version 128) | 152 |
| Duplicate in history | 61 (earlier version 59) | 65 |
| Duplicate in target | 1 | 1 |
| **Retained** (known outcome + unknown) | **272** (267 + 5) | 307 (304 + 3) |
| **Total** | **1,876** | 1,876 |

Later dates: 634 candidates = 50 retained (44 known, 6 unknown) + 157 on
sw133b (no focal label) + 427 other exclusions (first-scored version: 54
retained, 48 known).

**Effective sample size (post hoc).** The 267 known development cases
follow only **149 distinct wearer codas**. Six of those wearer codas are
followed by cues of both classes. Keeping only the first cue after each
wearer coda gives larger 9/23 vs smaller 68/126, tag-stratified −0.106
(earlier version: 269 cases, 150 wearer codas, 9/23 vs 68/127, −0.103).

## Result beside the comparison

| Tag view | Wearer IPI (ms) | Larger: replies | Smaller: replies | First-scored version |
| --- | ---: | ---: | ---: | --- |
| 2014-04-16 sw106a | 3.029 | 0/7 | 1/6 | 0/10 vs 2/8 |
| 2014-04-16 sw106b | 2.383 | 1/1 | – | 2/2 vs – |
| 2014-04-24 sw114b | 3.462 | – | 4/6 | – vs 4/6 |
| 2015-03-02 sw061b | 3.083 | 5/11 | 68/168 | 6/18 vs 79/192 |
| 2015-03-19 sw078a | 3.258 | 1/13 | 8/10 | 1/13 vs 8/10 |
| 2015-03-19 sw078c | 2.958 | 1/1 | 1/2 | 1/1 vs 1/2 |
| 2015-03-26 sw085a | 3.308 | 2/7 | 9/21 | 2/7 vs 9/21 |
| 2015-03-31 sw090a | 3.458 | – | 3/10 | – vs 3/10 |
| 2015-03-31 sw090b | 3.346 | 1/1 | 0/3 | 1/1 vs 0/3 |

2014-04-29 contributed no retained case. Four tag views have at least
five codas of each class. Three of them show fewer wearer starts after a
larger caller: sw106a, sw078a and sw085a. The dominant view, sw061b, now
goes the predicted way (0.45 vs 0.40). In the first-scored version all
four went the same way.

| Check | Value | First-scored version |
| --- | --- | --- |
| Date-mean Brier gain (6 scored dates) | −0.002571, positive on 3/6 | −0.000030, positive on 5/6 |
| Larger-caller coefficient | negative in 5/6 folds (+0.013 on 2015-03-19) | negative in 6/6 folds |
| MH difference, tag-stratified | −0.146 (date bootstrap 95% −0.477 to +0.098) | −0.185 (−0.477 to −0.023) |
| MH difference, date-stratified | −0.136 | −0.167 |
| Within tag-and-REC shuffle | p = 0.880 | p = 0.829 |
| Dominant date 2015-03-02 (179 cases) dropped, refit | gain −0.0080, coefficient negative in 5/5 folds, MH −0.276 | 210 cases; −0.0074, 5/5 negative, −0.290 |
| Unknowns coded as starts / as no start | gain −0.0032 / −0.0018; MH −0.121 / −0.162 | −0.0015 / +0.0007; −0.163 / −0.199 |
| Spent later dates (44 cases, 7 dates) | gain −0.0085, MH +0.364 on very small strata | 48 cases; −0.0166, +0.328 |
| Post hoc, tag-stratified MH leaving out one tag view | sw106a −0.143, **sw061b −0.276**, **sw078a +0.015**, sw078c −0.163, sw085a −0.147, sw090b −0.180 | – |
| Post hoc, MH stratified by tag view and position in the non-wearer run (first / later) | −0.169 (first: 7/20 vs 67/120; later: 4/21 vs 27/106) | – |
| Post hoc, frozen coverage rule (`--coverage any`) | 269 known, 11/41 vs 94/228, gain −0.002601, MH −0.144, `fails` | – |

The model's gains on three dates came from learning a negative sign.
Under the frozen rule a gain earned in the opposite direction is not
support, and the MH difference ≤ 0 alone classifies the test as
**fails**. A synthetic data set in which larger callers lower the reply
rate is classified `fails` by the same code, and a forward one
`supported`.

**Threshold sensitivities (post hoc).** The exact grid comparison, an
exact comparison of the stored decimal strings (`--ipi decimal`) and the
first-scored float rule with a 1e-9 tolerance (`--ipi float`) give
identical case labels. Only the wearer-IPI feature moves, by about 1e-8
ms. Float comparison with zero tolerance (`--strict`) moves 6 pairs that
lie exactly 0.10 ms apart out of the abstention band. It gives larger
12/45 vs smaller 94/227, gain −0.002380 with the coefficient negative in
6/6 folds, MH −0.146, verdict `fails`. Earlier versions of `--strict`:
after fixes 1–3, 12/45 vs 94/229, gain −0.002412, MH −0.144; before
fixes 1 and 2, 14/56 vs 106/253, gain +0.000061, MH −0.182. The
exact comparison shows those 6 pairs do lie on the band edge, so the
first-scored tolerance rule placed them as intended.

A descriptive check (not scored): the first later annotated coda was
another non-wearer start within 3 s after 10/41 larger-caller cues and
83/226 smaller-caller cues (first-scored version 11/52 and 93/252).

## Counterexamples and ambiguity

- sw061b (2015-03-02), the dominant tag view, replied after 5 of 11
  larger-caller codas and 68 of 168 smaller-caller codas. That is the
  predicted direction.
- sw106b (2014-04-16), sw078c and sw090b each replied after their single
  larger-caller coda. (In the first-scored version, sw106b had two.)
- The negative contrast depends on sw078a: 1/13 vs 8/10. There the 13
  larger-caller codas fall in only 2 caller IPI bins of 0.1 ms, so the
  cue may measure one or two individuals rather than size. Without
  sw078a the tag-stratified difference is +0.015 (earlier version
  +0.018).
- **IPI scatter (post hoc).** Consecutive wearer codas less than 3 s
  apart differ by more than 0.10 ms in only 3 of 279 pairs (median
  0.008 ms). Consecutive non-wearer codas less than 3 s apart differ by
  more than 0.10 ms in 538 of 892 pairs (median 0.158 ms). These pairs
  mix different callers, so this is an upper bound on scatter within one
  caller. The table cannot separate interleaved callers from off-axis
  distortion of a single caller's IPI. It therefore cannot show that a
  non-wearer's class is stable from one coda to the next.
- **Table errors (added by [#748](https://github.com/DenisSergeevitch/whales2human/pull/748), corrected 2026-12-22 after review).**
  A blind check against tag audio found about 22.5 % of S19A pulse
  intervals of other whales' codas wrong on sw061b, almost all too low
  and at table values of 2.72 ms or below
  ([audit](../current/audio-ipi.md#what-depends-on-non-wearer-table-ipis)).
  Re-running this scorer with non-wearer values perturbed by that
  profile (200 draws) leaves the pooled difference negative in 182 draws
  (median −0.063, −0.170 to +0.021). The larger-caller group grows from
  41 to a median of 71 codas (59–83), and 31 of those were not larger in
  the published labels. Nearly all of these changes fall on 2 March 2015,
  where 120 of the 179 development cases have a non-wearer value at or
  below 2.72 ms. The size classes on that date therefore carry many
  table errors. The first version of this note used a uniform error
  model, an unrealistic worst case, and said that table errors dominate
  group membership; that is withdrawn.
- 126 development codas lay within 0.10 ms of the wearer and were not
  used. Some may be other whales of the wearer's size.

## Independent check

A separate agent wrote `experiments/size_reply_check.py` from the frozen
plan alone, without reading the scorer. It uses only the Python standard
library, its own CSV parser, Gaussian elimination and Newton solver, with
the same model, penalty scaling, loss and features. The three review
fixes were then applied to both scripts, each with its own synthetic
self-test. After the fixes, both scripts still give the same disposition
to all **2,510** candidate codas. Every Brier score, gain, coefficient,
MH difference, bound and dominant-date value agrees to nine printed
decimals. The fourth and fifth fixes (coverage, flagged wearer IPI) were applied to
both scripts the same way, with self-tests, and agreement was rechecked. The checker does not
repeat the post hoc review checks. This
checks the calculation on the same recordings. It is not a replication.

## What this cannot exclude

- **Distance.** A tag records IPI from distant whales as well as close
  ones. If larger-IPI codas came more often from farther animals or from
  another unit, fewer replies would follow regardless of size. The table
  has no range or received level to separate these.
- **Individual identity.** With few distinct callers per tag, the
  contrast may reflect who the larger whales were.
- **Annotation.** A tag shows what reached it and what annotators marked.
  It does not show what the wearer attended to.
- The first-scored version showed a reversed association, consistent
  with wearers answering smaller (younger) companions more readily or
  with the distance account above. After the review fixes it is not
  reliable: the interval includes zero, the dominant tag view goes the
  other way and one tag view carries the sign. Neither account is
  identified.

## Next decisive test

Do not presume either direction. On new paired-tag dates, the caller is
another tag's wearer with its own IPI and depth. Size and distance can
then be measured separately, and the caller's IPI can be read on its own
tag rather than off-axis. Freeze a two-sided test with first cue per
wearer coda as the unit.

## Revision

The review of the closely related #386 found three faults in code that
this result reuses. All three were fixed in both scripts after first
scoring, so they are **post hoc**. The frozen plan is unchanged. Its
check 3 ("a wearer coda starting in [C.start, t0]") and its use of the
computed end are superseded as described here. Development numbers
after each cumulative step:

| Step | Retained (known) | Larger | Smaller | MH tag-stratified (95%) | Gain | Coef < 0 | Verdict |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| First scored | 307 (304) | 13/52 | 106/252 | −0.185 (−0.477, −0.023) | −0.000030 | 6/6 | fails |
| 1. Unknown ends | 288 (285) | 11/46 | 98/239 | −0.193 (−0.477, −0.018) | −0.002317 | 6/6 | fails |
| 2. Wearer coda running through the cue | 272 (269) | 11/41 | 94/228 | −0.144 (−0.477, +0.101) | −0.002601 | 5/6 | fails |
| 3. Exact IPI band | 272 (269) | 11/41 | 94/228 | −0.144 (−0.477, +0.101) | −0.002601 | 5/6 | fails |
| 4. Coverage within 30 s after the horizon (second review) | 272 (267) | 11/41 | 94/226 | −0.146 (−0.477, +0.098) | −0.002571 | 5/6 | fails |
| 5. No flagged wearer coda in the wearer IPI (second review) | 272 (267) | 11/41 | 94/226 | −0.146 (−0.477, +0.098) | −0.002571 | 5/6 | fails |

Step 3 changed no label. The gain differs from step 2 only in the
twelfth decimal place, and the dominant-date gain moved from −0.007997327
to −0.007997312. Sensitivities: with unknown ends marked only for the
54-click row (`--end-rule columns`), 285 cases are retained (282
known), larger 12/46 vs smaller 99/236, MH −0.158 (−0.473, +0.069),
gain −0.000487, verdict `fails` (after fix 4: 280 known, 12/46 vs
99/234, MH −0.160 (−0.473, +0.064), gain −0.000445, `fails`).

A second automated review of this PR found further faults, fixed post
hoc in both scripts with synthetic self-tests. Step 4: a non-reply was
accepted from any later coda in the recording, however late. That does
not show coverage of the 3 s window (see the coverage paragraph under
[Who qualified](#who-qualified)). The frozen rule is the `--coverage any`
sensitivity. Step 5: a duplicate-flagged wearer coda older than the 30 s
history block could still enter the wearer IPI (see
[Who qualified](#who-qualified)). It changed only the reasons of 12
excluded development candidates, not the retained cases or any score.
Every sensitivity above (`--strict`, `--ipi`, `--end-rule`,
`--coverage`) was re-run after step 5 and gives the same retained cases
and scores as after step 4; only the split between close-voice and
duplicate exclusions moves.

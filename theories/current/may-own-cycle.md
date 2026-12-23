# T-516 · The own-cycle reply shortage on the May 2018 tags

**Status: supported by the frozen gates (transferred, exploratory), but weak: underpowered design, one dominant tag, and the model-based interval includes 1 without two uncertain-assignment sheets.** @Takexito · [#516](https://github.com/DenisSergeevitch/whales2human/pull/516) · [frozen plan](../../experiments/may-own-cycle-plan.md) · [scorer](../../experiments/may_own_cycle.py) · [independent check](../../experiments/may_own_cycle_check.py) · parent: [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) (own-cycle shortage on the 2014–2016 tags)

## The question in plain words

A sperm whale carrying a tag (the *wearer*) makes codas, short patterns of
clicks. Earlier work found that the wearer seldom starts a coda in the
first 2 s after another whale's coda ends
([#104](https://github.com/DenisSergeevitch/whales2human/pull/104),
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124)). Part of
that "shortage" can be the wearer's own pause: if other whales tend to
call right after the wearer, their codas end while the wearer is still
resting after its own coda.
[#465](https://github.com/DenisSergeevitch/whales2human/pull/465) compared
moments at the **same time since the wearer's own last coda** on the
2014–2016 Dominica tags. Most of the shortage disappeared there (0.46× under
rotation became 0.86×), and a residual hazard ratio of 0.78 remained.

This page applies the **same model, unchanged**, to other whales on other
days, annotated by another team. These are the May 2018 worksheets of
Gubnitsky et al. ([S04](../../SOURCES.md#s04-may-recordings)): sw140a and
sw140b on 20 May 2018, and sw143a on 23 May 2018.

## What was measured

- **Case:** a wearer silence interval. It runs from the last click of a wearer
  coda until the wearer's next coda starts (an *event*). It is censored at
  60 s, at the end of the annotated activity cluster, or at a duplicate-flagged row.
- **Cue:** a non-wearer coda (`Focal` = 0) whose last click fell in the
  last 2 s. Only codas that had finished by that moment are used.
- **Control:** a stratified Cox model whose clock is the time since the
  wearer's own last coda ended. Each tag gets its own free baseline. It also
  adjusts for recent non-wearer calling (a) and the wearer's own recent
  calling (w).
- **Comparisons:** E_own, the cue events expected at equal elapsed time if
  the cue did nothing, and E_rot, the cue events expected when non-wearer
  codas are rotated within each activity cluster (499 seeded rotations).

## Result

Corrected after review ([implementation correction 1](#review-corrections)): the
overlapping sw140b views 19, 21 and 26 are now read for the duplicate screen
only. The earlier version, which did not read them, is kept in the right column.

| | Value | Earlier version |
| --- | --- | --- |
| Cases (intervals) / wearer starts (events) | 244 / 234 | 258 / 248 |
| Starts within 2 s of a non-wearer end (O) | **31** | 31 |
| Expected under rotation (E_rot) | 58.21 → **O/E_rot 0.53** (before [correction 4](#review-corrections): 58.48 → 0.530) | 60.87 → 0.51 |
| Expected at equal own elapsed time (E_own) | 39.77 → **O/E_own 0.78** | 42.16 → 0.74 |
| Hazard ratio for the cue (full model) | **0.676** (profile 95% interval 0.451–0.985, model-based) | 0.640 (0.429–0.929) |
| Rotation p for HR this low or lower (predicted direction) | **0.006** (499 rotations; p for the opposite direction 0.996; unchanged by correction 4) | 0.002 (1.000) |
| Held-out gain, leave one date out | **+0.0072** nats per start (20 May +0.0111, 23 May +0.0024) | +0.0092 (+0.0141, +0.0026) |
| HR fitted on 20 May alone / 23 May alone | 0.648 / 0.745 | 0.604 / 0.745 |
| Approximate power at the S19A value HR 0.78 | 0.35 | 0.35 |

| Stratum | Cases | Starts | O | E_own |
| --- | ---: | ---: | ---: | ---: |
| 20 May 2018 | 138 (earlier 152) | 129 (143) | 21 (21) | 27.25 (29.64) |
| 23 May 2018 | 106 | 105 | 10 | 12.52 |
| sw140a | 22 (earlier 36) | 19 (33) | 0 (0) | 3.13 (5.52) |
| sw140b | 116 | 110 | 21 | 24.11 |
| sw143a | 106 | 105 | 10 | 12.52 |

The frozen gates for "supported (transferred)" were β_cue < 0, rotation
p ≤ 0.05, pooled held-out gain > 0 and β_cue < 0 on each date fitted
alone. **All four passed. Verdict: supported (transferred, exploratory).**

Side by side with the earlier result:

| | 2014–2016 tags (#465) | May 2018 tags (this page) |
| --- | --- | --- |
| O/E_rot (raw shortage) | 0.46 | 0.53 (0.5325; before correction 4 0.5301; earlier version 0.51) |
| O/E_own (after own cycle) | 0.86 | 0.78 (earlier version 0.74) |
| HR | 0.78 (jackknife 0.63–0.96) | 0.68 (profile 0.45–0.98; earlier version 0.64) |
| Held-out gain | +0.0014 | +0.0072 (earlier version +0.0092) |

In both collections the own cycle explains a large part of the raw
shortage, and a residual below 1 remains.

## What weakens it

- **Low power and a small sample.** The design had only about 35% power
  to detect the S19A value. A significant estimate from a low-powered test
  tends to overstate the effect, so 0.68 is probably too strong. Read the
  transfer as "a residual below 1 is present again", not as "the residual is
  larger in 2018".
- **One tag dominates.** sw140b supplies 110 of 234 starts and 21 of 31 cue
  events. Without it, the refitted HR is 0.59 (10 cue events vs E_own
  15.66; earlier version 0.52 vs 18.05). In a post hoc check, the held-out gain
  without sw140b was negative (−0.026: +0.044 on 20 May, −0.038 on 23 May;
  earlier version −0.028). The 23 May score was then
  trained on only 19 sw140a starts (earlier version 33). The forecast gain is therefore not robust to
  the dominant tag, although the sign of the effect is.
- **sw140a shows the pattern only as an absence:** 0 cue events against 3.1
  expected (earlier version 5.5). Most sw140a cases in clips 15 and 16 are now
  excluded as disputed credits.
- **Two dates and three tags.** These are cases, not animals. sw140a and
  sw140b were on the same day and may record the same whales.
- **Non-wearer voices are not separated** in S04, and a non-wearer end
  annotated on the wearer's tag need not be what the wearer heard.
- **Coverage.** The worksheets are annotated excerpts. An interval with no
  annotated wearer start is not silence, so follow-up stops at cluster ends.
  [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) found no
  loud unmarked wearer codas in the S04 audio in the 2 s after another coda,
  which supports treating these wearer starts as reasonably complete.

## Competing explanation

The residual is **consistent with** the wearer holding back after another
whale's coda. It does not identify that mechanism. The non-wearer whales
could equally time their codas to end when the wearer is about to stay
quiet, beyond what the elapsed-time clock captures. A third whale could
also drive both. Timing alone cannot separate these. The progress bar does
not move: this is a timing association on reused recordings, and its
parent (#465) is not yet merged.

## Sensitivity (frozen in the plan, no gate)

| Variant | HR | Note | Earlier version (HR, note) |
| --- | ---: | --- | --- |
| Cue window (0.25, 2] s | 0.632 | O 26, E_own 35.65, gain +0.0098 | 0.600; O 26, E_own 37.79, gain +0.0129 |
| Without w (own recent calling) | 0.690 | gain +0.0063 vs base (a) | 0.646; gain +0.0078 |
| Without sw140b (refitted) | 0.591 | 124 starts, O 10, E_own 15.66 | 0.517; 138 starts, O 10, E_own 18.05 |
| Earlier duplicate rule (wearer vs wearer only) | 0.650 | 9 flags, 249 cases, 239 starts, O 31 | 0.663; 0 flags, 259 cases, 249 starts, O 32 |

## Post hoc sensitivities after review (labelled, no gate)

These were added after the scored run in response to review. They are not in
the frozen plan and cannot change the verdict. Each line reports the four gate
statistics, so it shows what the frozen rule would have said.

| Variant | Starts | O / E_own | HR (profile 95%) | Rotation p_lower | Held-out gain (20 May, 23 May) | HR 20 May / 23 May | Frozen rule would give |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Primary (corrected) | 234 | 31 / 39.77 | 0.676 (0.451–0.985) | 0.006 | +0.0072 (+0.0111, +0.0024) | 0.648 / 0.745 | supported |
| Without sw140b/27 and sw143a/8 (uncertain assignments) | 191 | 25 / 30.17 | 0.702 (0.446–1.069) | 0.012 (before correction 4: 0.008) | +0.0040 (+0.0083, −0.0012) | 0.649 / 0.816 | supported |
| IPI-near non-wearer rows removed as cues (89 of 241) | 234 | 20 / 28.63 | 0.551 (0.335–0.869) | 0.006 | +0.0041 (+0.0142, −0.0082) | 0.482 / 0.772 | supported |
| Rotation null with last clicks wrapped into the cluster ([correction 5](#review-corrections)) | 234 | 31 / 39.77 (E_rot 58.23, O/E_rot 0.532) | 0.676 (0.451–0.985) | 0.006 | +0.0072 (+0.0111, +0.0024) | 0.648 / 0.745 | supported |
| IPI-near non-wearer rows alone as cues | 234 | 12 / 11.37 | 1.032 (0.557–1.761) | 0.506 | −0.0042 (−0.0030, −0.0056) | 1.310 / 0.817 | evidence gap (E_own < 20) |

**Uncertain-assignment sheets (review finding 2).** Earlier S04 methods (#42 and
[T-88](../../experiments/third-click-transfer-plan.md)) left out sw140b clip 27 and
sw143a clip 8 because their caller assignments are uncertain, and
[paired-starts](../../discoveries/paired-starts.md) found interleaved May calls
grouped under one role. Our frozen plan admits every sheet with complete binary
`Focal` labels, so the primary keeps them. This variant leaves both sheets out of
cases and covariates; they are still read for the duplicate screen. It removes
46 cases and 43 starts. The rotation p and the per-date signs still pass, but the
estimate is weaker: the model-based interval now includes 1, and the 23 May
held-out gain turns slightly negative (the pooled gain stays positive). We did
not resolve the assignments in these sheets from audio.

**IPI-near cues.** On the 2014–2016 tags, a reviewer of #465 found that the
residual largely disappeared (HR 0.78 → 0.95) when non-wearer codas whose IPI lay
within 0.10 ms of the wearer's signature were removed as cues (the
[#71](https://github.com/DenisSergeevitch/whales2human/pull/71) band; credit in
[SOURCES](../../SOURCES.md)). Such codas may be the wearer's own, an echo or a
close relative of its voice. S04 stores one `IPI [ms]` value per coda (two
decimals). Post hoc, a retained non-wearer coda is *IPI-near* when its IPI is
within 0.10 ms (inclusive, exact decimals) of the median IPI of the wearer's
latest five finished codas in the same sheet (last click no later than this
coda's last click). A coda with no earlier wearer coda is not classified. 89 of
241 retained non-wearer codas are IPI-near. They are removed from the
non-wearer stream (cue, background count and rotation), or the stream is reduced
to them alone.

Here the pattern of #465 **does not recur**. Without the IPI-near codas the HR is
0.55 (O 20 vs E_own 28.6), lower rather than closer to 1. With IPI-near codas
alone it is 1.03 (O 12 vs E_own 11.4, interval 0.56–1.76), with no residual. The
removal is not distinguishable from thinning at random: removing the same number
of retained non-wearer codas per sheet at random (200 seeded draws) gives a median
HR of 0.67 (2.5–97.5%: 0.52–0.88), and 91.5% of draws give an HR at least as high
as 0.55. So on these tags the residual is not carried by codas that resemble the
wearer's own IPI. The IPI-near subset is small (12 cue events), and S04 gives one
IPI per coda, so this cannot exclude other echo or own-voice contamination.

## Accounting

There are 27 scored worksheets with 758 rows, plus 3 screen-only views (sw140b 19,
21 and 26; 89 rows) read only for the duplicate screen. 8 sheets (all sw140b: 7, 8, 28, 30, 31,
33, 36, 38; 243 rows) carry no role labels. They supply no case and no
covariate, and their rows count only for the duplicate flags. The 19 sheets
with roles contain 274 wearer rows, and every row is accounted for:

| Reason | Wearer rows |
| --- | ---: |
| Unknown end | 0 |
| Duplicate flag | 17 (earlier version 1) |
| Own overlap (next coda starts before this one ends) | 1 |
| Origin blocked | 0 |
| No follow-up (last row of its cluster) | 12 (earlier version 14) |
| **Retained** | **244** (earlier version 258) |

With the 243 rows of unlabelled sheets, the total is 517 candidates, and the scorer
checks this reconciliation. The **cross-view duplicate rule** compares a wearer coda
with a coda of any role on the other tag of the same day: equal click count,
every gap within 2 ms. It now flags 21 rows in the scored sheets (13 wearer
codas, 8 non-wearer codas), 20 of them in sw140a clips 15 and 16 against
sw140b views 19 and 21, plus sw140b_Coda_27 line 58. View 26 adds no flag. The rule
**removed 17 cases and censored 1 other case** at the flagged row's first
click. In the earlier version, which did not read the overlapping views, it
flagged 2 rows and removed 1 case. The wearer-only rule of our earlier May run
now flags 9 rows in the scored sheets: the double wearer credits between
a15/b19 and a16/b21 recorded in [sensor-shape](../failed/sensor-shape.md).
In the earlier version it flagged nothing. All 241 non-wearer
rows passed the shared-click and echo screens, and no row had a click-count
mismatch.

## Independent check

A separate agent wrote
[may_own_cycle_check.py](../../experiments/may_own_cycle_check.py) from
the frozen plan alone, without reading the scorer. It has its own reader,
its own screens and interval builder, and its own Cox fit, using exact integer time
units. It implements the same model, objective, penalty (λ = 1, not
scaled) and covariates. The two case tables agree on all 244 intervals
(earlier version: all 258)
(sheet, line, origin, follow-up, event). Every count, coefficient, gain,
per-date fit, profile bound, power and sensitivity agrees to all 8 printed
decimals.

The rotation null had one reading difference. The plan says draws go "then
sheet (sorted)". The scorer draws for the 19 sheets with roles, and the
checker by default draws for all 27 sheets. The unlabelled sheets have no
non-wearer rows, so this only changes which random offsets each cluster
receives. Under the scorer's order the checker gives E_rot 58.21442886 and
p 0.006 / 0.996, identical to the scorer. Under its own default it gives
E_rot 58.17, O/E_rot 0.533 and p 0.008 / 0.994 (before correction 4: 58.47,
0.530 and p 0.006 / 0.996, both scripts reproduce them with `--rotate-flagged`;
earlier version: 60.87 and p 0.002 / 1.000 under the scorer's order, 60.99 under
the checker's). The
screen-only views draw no rotation in either script. Both are draws of the
same null, and no gate depends on the difference. The checker read the
sensitivity window "(0.25, 2] s" as a lag, so the last click falls in
[t − 2, t − 0.25). The scorer uses (t − 2, t − 0.25]. No end falls on either
edge, so both give the same numbers.

## Review corrections

Changes after the first scored run, in response to an automated review. The
frozen plan is unchanged; these are recorded here.

1. **Implementation correction: read the omitted views for the duplicate
   screen.** The plan drops sw140b clips 19, 21 and 26 from scoring
   (overlapping views), and its rule 3 screens wearer rows against "all
   sheets". The first version therefore never compared sw140a clips 15 and 16
   with their overlapping sw140b views, although
   [sensor-shape](../failed/sensor-shape.md) records nine double wearer credits
   there. The [repository rule](../../experiments/README.md#which-recordings-count)
   says a study crediting calls to wearers must exclude disputed credits, so both
   scripts now read the three views (hashes from
   [sensor-shape.sha256](../../experiments/sensor-shape.sha256)) for the
   duplicate screen only. They supply no case, covariate, candidate or rotation
   draw. Self-tests cover this. The earlier numbers are kept beside the new ones
   above. **The verdict did not change:** all four gates still pass.
2. **Post hoc sensitivity: uncertain-assignment sheets.** The frozen plan
   specifies the current behaviour (all sheets with binary `Focal`), so the
   primary is unchanged and the exclusion of sw140b/27 and sw143a/8 is reported
   as a labelled sensitivity [above](#post-hoc-sensitivities-after-review-labelled-no-gate).
   It weakens the result (interval includes 1, 23 May gain −0.0012) without
   reversing the direction.
3. **Post hoc sensitivity: IPI-near cues** (requested with the review, following
   the #465 review). Not in the plan; reported above. It does not weaken the
   result: removing IPI-near cues gives HR 0.55, inside the range of matched
   random removals, and IPI-near cues alone show no residual.

A second automated review (three findings) followed.

4. **Implementation correction: flagged rows are not rotated.** The frozen
   rotation shifts "every retained non-wearer row" while "flags ... stay as
   observed". Both scripts had shifted the 8 duplicate-flagged non-wearer rows
   with the others (6 of them in clusters with retained cases: sw140a clip 16 and
   sw140b clip 27). In the observed data such a row can never be a cue: a case
   whose last 60 s touch it is excluded, and a later one is censored at its first
   click. Rotated, it could land in an eligible 2 s window, adding null exposure
   the observed data cannot have and so overstating the shortage. Both scripts now
   keep flagged rows at their observed positions in every draw (same random draws);
   new synthetic self-tests show a flagged sole non-wearer coda gives O = O_r = 0
   in every draw (O_r > 0 in 41 of 199 draws before). `--rotate-flagged`
   reproduces the earlier null. E_rot fell from 58.48 to 58.21 (O/E_rot 0.530 →
   0.533); mean rotated β_cue 0.0745 → 0.0748; p_lower stayed 0.006 and p_upper
   0.996. In the post hoc variants E_rot became 45.89 (was 46.14, p_lower 0.012,
   was 0.008) without the uncertain sheets, 36.31 (36.37, p 0.006) with IPI-near
   cues removed, and 22.75 (23.11, p 0.504, was 0.506) with IPI-near cues alone.
   Observed counts, coefficients, gains, intervals and power are unchanged. **The
   verdict did not change.**
5. **Post hoc sensitivity: wrap rotated last clicks into the cluster.** The
   frozen plan says a row "whose shifted first click is ≥ cluster end is moved
   back by L" and shifts each row as a block, so the scripts follow it: a row
   whose first click stays inside but whose last click crosses the cluster end
   keeps that end beyond the cluster, where no follow-up exists, and its cue is
   lost from the null. The review is right that this is not a fully circular
   rotation of the cue times, and it biases E_rot down (against a shortage).
   Because the plan specifies the rule, the primary is unchanged and the
   circular version (a shifted last click ≥ cluster end is also moved back by L)
   is a labelled sensitivity, on top of correction 4. It gives E_rot 58.23
   (primary 58.21), O/E_rot 0.532, mean rotated β_cue 0.0719 (primary 0.0748),
   p_lower 0.006, p_upper 0.996. The effect is negligible because codas last about
   a second and clusters tens of seconds. Self-tests cover the reviewer's example
   (a 1–5 s coda in a [0, 10] s cluster shifted 8.8544 s ends at 13.8544 s under
   the plan rule and at 3.8544 s when wrapped). The frozen rule would still give
   "supported".
6. **Checker fix: bare case-table filename.** `--cases-tsv cases.tsv` crashed
   (`os.makedirs('')`) before writing the table. The checker now creates a parent
   directory only when the path has one. No number changed; the 244-row case table
   written this way matches the scorer's `--cases` table.

## Third-party checks (not recomputed here)

- **Independent reproduction in [#738](https://github.com/DenisSergeevitch/whales2human/pull/738)** (@lemonleks, plan frozen without seeing this one). Their scorer imports T-465's `own_cycle.py` with an S04 adapter, and a separate recount was written from their plan alone. Both give 244 cases, 234 starts, O 31, E_own 39.77, HR 0.676 (0.648 / 0.745 by date), held-out gain +0.0072 and p_lower 0.006. E_rot is 58.64 with T-465's rotation code; ours is 58.21 after the review corrections.
- Frozen before their scoring:
  - a caller check that takes the signature from the tag's other clips: HR 0.644 (clip jackknife 0.51–0.81, 99 of 241 removed; the whole-tag version here gives 0.551);
  - the running-coda covariate: 0.743 (0.43–1.27);
  - all three together: 0.683;
  - same-cluster risk sets: 0.566 (0.35–0.90);
  - the own pause's share: 68%, left undetermined by a clip bootstrap;
  - a clip jackknife for the primary: 0.43–1.06.
- **Two remaining alternatives in [#888](https://github.com/DenisSergeevitch/whales2human/pull/888)** (@lemonleks, plan frozen before scoring, independent recount matched).
  - Faint unmarked codas: 8 of 39 faint groups pass an echo screen and a rhythm screen. With them added, HR stays at 0.676 (p 0.008).
  - The wearer's previous gap: strata by tag × cluster × previous-gap tercile give 0.591 (p 0.006). On S19A the same strata moved #465's residual to 0.89.
  - Both still pass T-465's gates. The clip jackknife intervals still include 1, and under the strata only 81 of 234 starts keep a cue contrast.
- **What a real-time rule can know** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/516), [plans and replay](https://github.com/abarsegov/whales2human/blob/b133c784a44ff4a53ffedef9864a3ee0e71159f2/experiments/turn-origin-results.md); coefficients fixed on S19A before May). Reproduced 244 intervals, 234 starts, 31 vs 39.77, HR 0.67637.
  - For a call beginning during the wearer's pause, the rule using its annotated end gained on both May dates (+0.00960, +0.00151 nats per start).
  - A stricter rule using only clicks marked before the prediction instant (a 250 ms to under 2 s gap since the latest such click) predicted fewer starts on S19A (HR 0.712) but lost on both May dates (−0.00233, −0.00805). In 14/27 and 7/14 such starts the incoming call still had a later click.
  - Their reading: keep an association with annotated ends separate from a forecast available in real time.

## Reproduce

See [experiments/README.md](../../experiments/README.md#may-own-cycle-shortage).
Every number on this page is printed by
`python -I experiments/may_own_cycle.py "$D"`, which takes about 20 minutes. The
exceptions are the checker's own-order rotation values (E_rot 58.17, O/E_rot 0.533,
p 0.008 / 0.994), which `experiments/may_own_cycle_check.py` prints, and the
values before correction 4, which either script prints with `--rotate-flagged`.
The checker also prints the wrapped-end sensitivity under both draw orders (all
sheets: E_rot 58.18, p 0.008 / 0.994; role sheets only: identical to the scorer).

## Next decisive test

Find a third collection with wearer starts and separated other voices, ideally one
not dominated by a single tag, and score the same model unchanged. Then
ask which whale moves: whether the residual is the wearer holding back or the
other whales timing their endings. That needs the other voices' own
cycles measured on their own tags.

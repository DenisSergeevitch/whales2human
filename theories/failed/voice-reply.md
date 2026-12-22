# T-386 · A coda whose IPI matches the answered coda did not bring a faster reply

[T-386 · #386](https://github.com/DenisSergeevitch/whales2human/pull/386) · parent: the recipient goal in [AGENTS.md](../../AGENTS.md) and [T02 shared rhythm](../current/shared-rhythm.md) · @Takexito · 2026-12-20 · **exploratory; failed (frozen rule, band edges compared exactly on the stored IPI values, stored zero gaps treated as missing, non-reply needs a coda within 30 s after the horizon)**

**The prediction failed.** The plan's bands ("|ΔIPI| ≤ 0.05 ms", "> 0.10 ms")
are now compared in exact arithmetic on the decimal values that S19A stores.
Under that comparison the frozen minimum-data rule is met on three dates, and
the frozen rule returns **failed**: the gain is ≤ 0 and the risk difference
is ≤ 0. The comparison gives exactly the same labels as the earlier 1e-9
tolerance, for all 2,510 candidates, and so does rounding each value to its
tag's tick grid. The tolerance was therefore only removing binary-float
error. It did not choose cases. Only plain binary floats without tolerance
drop three matched-IPI cues that lie exactly 0.05 ms from their answered
coda (and admit one that lies exactly 0.10 ms away as distant). That leaves
only two dates with enough cases, an evidence gap (see
[Band edges](#band-edges-decide-failed-versus-evidence-gap)). Exact
arithmetic was adopted after scoring, in review (post hoc), and is labelled
as such. **The headline changed twice.** The first version said "failed".
The previous revision led with "evidence gap (conservative reading)",
because it wrongly held that exact decimal arithmetic could not settle the
edge cases. This revision returns to "failed". The pooled association runs
against the prediction under every reading. A fourth post hoc correction
(stored gaps of exactly 0 are missing, so those codas have an unknown end)
removes ten known cases and leaves the verdict at **failed**. A fifth post
hoc correction (a "no start" needs another annotated coda within 30 s after
the 3 s horizon, not merely any later coda in the recording) turns one more
known case into an unknown outcome and again leaves the verdict at
**failed**.

A tag wearer has just answered another whale's coda. A new coda by a non-wearer
then arrives. We predicted that the wearer would more often start its own coda
within 3 s when the new coda's median within-click pulse interval (IPI) was
**within 0.05 ms of the answered coda's** ("matched IPI", the plan's "same
voice") than when it was **more than 0.10 ms away** ("distant IPI", the plan's
"different voice"). The plan's labels assumed that matched IPI means the same
caller. Review diagnostics below show that much of the contrast may be IPI
scatter within one caller, so this page names the cue by what it measures.
On the seven development dates the wearer started within 3 s after **32 of
84** matched-IPI codas and **39 of 74** distant-IPI codas. The date-stratified risk
difference was **−0.145** (date bootstrap 95% −0.216 to +0.088). Adding the
matched-IPI cue to a timing baseline changed the date-mean Brier score by
**−0.0085** (worse). Its coefficient was negative in all six folds. These
numbers follow four post hoc case-construction corrections
(see [Revisions](#revisions-after-review)). Earlier versions, kept visible:
the first version had 32/91 vs 47/93, −0.157 and −0.0068; the revision
before zero gaps were treated as missing had 32/87 vs 43/82, −0.155 and
−0.0040; the previous revision (before the 30 s coverage rule) had 32/85
vs 39/74, −0.150 and −0.0099. The exact band edges change no number.

[Frozen plan](../../experiments/voice-reply-plan.md) · [Scorer](../../experiments/voice_reply.py) · [Independent check](../../experiments/voice_reply_check.py) · [Replay](../../experiments/README.md#voice-and-reply)

## What was tested

- **Sound:** a non-wearer coda recorded on the wearer's own tag. Its median
  IPI is compared with that of the coda the wearer last answered. A difference
  of at most 0.05 ms is "matched IPI" (the plan's "same voice"), and more than
  0.10 ms is "distant IPI" (the plan's "different voice"). Values in between
  abstain. Whether matched IPI marks the same caller is not established here
  (see [What the cue measures](#what-the-cue-measures)). These bands come from
  [#77](https://github.com/DenisSergeevitch/whales2human/pull/77) and
  [T-176](../current/alternating-voices.md). Names and local role numbers are
  not used, because [T-158](../current/partner-switch.md) showed that they
  can mislead.
- **Prediction time:** the end of that coda (`TsTo` plus its click gaps).
  Every feature and eligibility check uses only codas that had finished by
  then. The one exception is the "wearer already calling" check, which uses
  codas that had already started, including (post hoc) a wearer coda that
  began before the cue and had not finished by the prediction time. A row
  that declares more clicks than it stores gaps for, or that stores a gap of
  exactly 0 (physically impossible, read as missing), has no known end; it
  cannot be a cue and blocks any case whose history it may touch (post hoc).
- **Outcome:** an annotated wearer coda starting within 3 s. A case counts as
  "no annotated wearer start" only if another annotated coda (any role) on
  the same tag and recording starts within 30 s after the 3 s horizon
  (post hoc, see [Revisions](#revisions-after-review), correction 5; the
  frozen plan accepted any later coda in the recording). Otherwise its
  outcome is **unknown**. An unannotated interval is never coded as silence.
  A nearby later coda is a proxy for continued annotation, not documented
  coverage.
- **Baseline (rival: exchange timing):**
  - the wearer's time since its last coda;
  - the cue's delay after that coda;
  - finished codas by each side in the last 30 s;
  - the cue's click count.
- **Model:** ridge logistic regression (λ = 1, standardized on training dates)
  fitted leaving one development date out. Every date gets equal weight.

## Result by date (development, known outcomes)

| Date (S01 `Date`) | Tags | REC | Matched IPI: started / cases | Distant IPI: started / cases | Unknown (matched, distant) | Brier gain | Matched-IPI coef. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 3 | 1/2 | 0/2 | 1, 0 | −0.0585 | −0.339 |
| 2014-04-24 | 1 | 1 | 4/6 | 0/0 | 1, 0 | −0.0249 | −0.324 |
| 2014-04-29 | 0 | 0 | 0/0 | 0/0 | 0, 0 | not scored | — |
| 2015-03-02 | 1 | 8 | 20/52 | 28/51 | 2, 0 | +0.0089 | −0.169 |
| 2015-03-19 | 2 | 4 | 2/5 | 7/10 | 0, 1 | +0.0110 | −0.253 |
| 2015-03-26 | 1 | 9 | 4/13 | 4/8 | 1, 0 | +0.0082 | −0.289 |
| 2015-03-31 | 2 | 2 | 1/6 | 0/3 | 0, 0 | +0.0044 | −0.289 |
| **All** | 9 | 27 | **32/84** | **39/74** | 5, 1 | **−0.0085** | 0/6 positive |

Previous revision (before the 30 s coverage rule): 2015-03-02 had 20/53
(unknown 1, 0); gains −0.0627, −0.0298, +0.0089, +0.0125, +0.0070, +0.0048;
coefficients −0.368, −0.355, −0.169, −0.287, −0.329, −0.320; all dates
32/85 vs 39/74, unknown 4, 1, gain −0.0099. The one changed case is sw061b
row 1176 (matched IPI, no wearer start): the next annotated coda in its
recording starts 760 s after the horizon.

Earlier version (zero gaps used as real gaps): 2014-04-16
had 4 REC, 1/4 vs 0/4, gain −0.0267; 2015-03-02 had 20/53 vs 32/57, gain
+0.0072; all dates 28 REC, 32/87 vs 43/82, gain −0.0040.

The gain was positive on four dates. The model gained there only by learning
the **opposite** sign, that matched IPI means fewer starts. The
plan counts that as a failure, not support. Three dates met the minimum of five
cases of each kind: 2015-03-02, 2015-03-19 and 2015-03-26. All three show
fewer starts after matched IPI: 38% vs 55%, 40% vs 70% and 31% vs 50%.

| Check | Result |
| --- | --- |
| Within-REC shuffle of voice labels (1000) | null mean −0.0045, 95th percentile −0.0011, p = 0.939 (previous revision, before the 30 s coverage rule: −0.0045, −0.0010, p = 0.974; before the zero-gap rule: −0.0020, +0.0035, p = 0.797) |
| Dominant date 2015-03-02 removed from training and testing, refit | date-mean gain −0.0230, coefficient positive in 1/5 folds (unchanged by the coverage rule; before the zero-gap rule −0.0181) |
| Unknown outcomes all coded as starts (imputation sensitivity, not a bound) | gain −0.0071, MH difference −0.117 (previous revision −0.0084, −0.130; before the zero-gap rule −0.0048, −0.134) |
| Unknown outcomes all coded as no start (imputation sensitivity, not a bound) | gain −0.0071, MH difference −0.154 (unchanged by the coverage rule; before the zero-gap rule −0.0027, −0.159) |
| All 64 completions of the six unknown outcomes, computed by both scripts with every model refitted (post hoc) | MH difference −0.1625 to −0.1086; date-mean gain −0.0101 to −0.0039 (negative in every completion). Previous revision (32 completions of five): MH −0.1625 to −0.1214, gain −0.0101 to −0.0047. Before the zero-gap rule: MH −0.1664 to −0.1260, gain −0.0064 to −0.0005. Earlier version, @vezmenov's enumeration from the published counts: MH −0.1670 to −0.1282 |
| Spent later dates, model trained on development (secondary) | 24 cases on 5 dates; only 2015-04-01 has both kinds (1/1 vs 1/1) |
| Synthetic matched-IPI-lowers-replies data | classified `fails`, never `supported` (self-test) |
| Band edges in exact arithmetic on the stored decimal strings (primary since the second review revision, post hoc) | all 2,510 labels as with the 1e-9 tolerance; 158 known cases, the numbers above → **failed** |
| Band edges after rounding each stored IPI to its tag's tick grid (`--ipi tick`, post hoc sensitivity) | all 2,510 labels as above → **failed** |
| Binary floats with the 1e-9 tolerance (`--ipi tolerance`, the earlier primary) | all 2,510 labels as above → **failed** |
| Binary floats with no tolerance (`--ipi float` or `--strict`, sensitivity) | 10 labels change; 156 known cases, gain −0.0064, MH difference −0.118, shuffle p = 0.852; only 2 dates keep ≥ 5 of each kind → **evidence gap** (previous revision: 157, −0.0078, −0.124, p = 0.922; before the zero-gap rule: 167, −0.0031, −0.131, p = 0.644) |
| Stored zero gaps used as real gaps (`--zero-ici gap`, the earlier rule, sensitivity) | with the 30 s coverage rule: 168 known cases, gain −0.0031, MH −0.150, p = 0.709 → **failed**. `--zero-ici gap --coverage any` reproduces the revision before the zero-gap rule exactly: 169 known cases, 32/87 vs 43/82, gain −0.0040, MH −0.155, p = 0.797 |
| Any later coda in the recording counts as coverage (`--coverage any`, the frozen plan's rule, sensitivity) | reproduces the previous revision line for line: 159 known cases, 32/85 vs 39/74, gain −0.0099, MH −0.150, p = 0.974 → **failed** |

<a id="band-edges-decide-failed-versus-evidence-gap"></a>

## Band edges: exact comparison of the stored values gives failed

The frozen plan says: "Same voice: |ΔIPI| ≤ 0.05 ms. Different voice:
|ΔIPI| > 0.10 ms. Between these bands: abstain", and "Minimum data: at
least 3 development dates each with ≥ 5 same-voice and ≥ 5 different-voice
cases. Otherwise **evidence gap**." It names no numerical tolerance and does
not say how rounded values are compared. On all 13 development tags
(and seven of the ten later ones) the stored IPIs lie on a grid of 1/120 ms (about
0.0083 ms). Three later tags, sw115b, sw133b and sw134a (231, 740 and 269
values), lie on a 1/125 ms grid instead, and a 1/120 grid misses 1,179 of
their 1,240 values. Each tag has exactly one integer rate from 1 to 200 ticks
per ms that puts every positive, non-sentinel stored value within 0.0004 tick
of a tick. This describes the stored values, not the recording hardware
(post hoc check, following @vezmenov in
[#388](https://github.com/DenisSergeevitch/whales2human/pull/388)). S19A stores the values rounded to 3, 6 or
7 decimals (for example `3.158333` beside `3.1083333`). Some differences
between stored medians are therefore exactly 0.05 ms.

*Post hoc (this revision, prompted by @vezmenov's recount in
[#388](https://github.com/DenisSergeevitch/whales2human/pull/388)).* Both
scripts now read every stored IPI string as an exact fraction and take
medians exactly, so "|ΔIPI| ≤ 0.05 ms" is evaluated on the stored decimal
values with no rounding. The previous revision of this page said that exact
decimal arithmetic did not settle the edge cases. That was wrong. Take
S19A rows 1405 and 1410 (sw078a, 19 March 2015; row numbers count the header
as row 1). Their stored medians are `3.4666667` and `3.4166667`, exactly
0.05 apart. Binary floating point makes the difference 0.05 + 2.6e-16 and
pushes the pair out of the band. The same happens to rows 965/970 (sw061b) and
1776/1781 (sw085a), whose stored medians are also exactly 0.05 apart. Row 968
(sw061b) is exactly 0.10 from its answered coda, so it abstains ("ambiguous")
and is not a distant-IPI case. All four are negatives (no wearer start). The
other six label changes under plain floats (four development rows, two
later rows) only move a cue from one abstention reason to another (near
the wearer, ambiguous, duplicate in history). None of them reaches a case. A second exact reading first moves each stored value to
the nearest tick of its tag's grid. It gives the same labels. Choosing the
arithmetic after scoring is still a post hoc choice. But it is the literal
reading of the plan on the stored values. The 1e-9 tolerance gave the same
result, so it removed floating-point error and did not select cases.

| Reading | Labels changed vs exact | Known cases | Dates with ≥ 5 of each | Gain | MH difference | Shuffle p | Frozen-rule verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Exact fractions of the stored strings, **primary** (post hoc) | — | 158 | 3 | −0.0085 | −0.145 | 0.939 | **failed** |
| Nearest tick of the tag's grid, exact (`--ipi tick`) | 0 | 158 | 3 | −0.0085 | −0.145 | 0.939 | failed |
| Binary floats, 1e-9 tolerance (`--ipi tolerance`, earlier primary) | 0 | 158 | 3 | −0.0085 | −0.145 | 0.939 | failed |
| Binary floats, no tolerance (`--ipi float` = `--strict`) | 10 | 156 | 2 (2015-03-19 has 4 matched-IPI cases) | −0.0064 | −0.118 | 0.852 | evidence gap |

All rows use the current zero-gap and 30 s coverage rules. In the previous
revision (any later coda as coverage) the four rows had 159, 159, 159 and
157 known cases, gains −0.0099 (three rows) and −0.0078, MH −0.150 and
−0.124, p = 0.974 and 0.922, with the same verdicts. Before the zero-gap
rule (zero gaps used as real gaps) the same four rows had 169, 169, 169 and 167 known cases,
gains −0.0040 (three rows) and −0.0031, MH −0.155 and −0.131, p = 0.797 and
0.644, with the same verdicts.

No reading supports the prediction, and the direction is opposite to it in
all of them. **Earlier versions, kept visible:** the first version led
with "failed" (1e-9 tolerance, 184 cases; 182 cases and an evidence gap
without it). The previous revision, following review by @siriusfreak, led
with "evidence gap" from the no-tolerance float reading (167 cases),
because that reading looked like the conservative one. Exact arithmetic
shows that it is a floating-point artefact. The headline is back to
"failed".

## What the cue measures

*Post hoc, descriptive; requested in review by @siriusfreak. Printed by the
scorer under "Post hoc voice diagnostics". The `Whale` column is used here
only as a diagnostic, never to build or score a case.*

| Diagnostic | Value |
| --- | ---: |
| Non-wearer codas within 0.10 ms of their tag wearer's median IPI | 841/2,337 (36.0%) |
| …on sw106b, sw115b, sw134a and sw090b | 85%, 79%, 76% and 60% |
| Consecutive non-wearer codas less than 3 s apart, IPIs within 0.05 ms | 221/816 (27%) (previous revision 221/820) |
| Consecutive wearer codas less than 3 s apart, IPIs within 0.05 ms | 138/156 (88%) |
| Annotators' `Whale` label of cue equals answered coda's, matched IPI | 69/84 (previous revision 70/85; before the zero-gap rule 71/87) |
| Annotators' `Whale` label of cue equals answered coda's, distant IPI | 52/74 (previous revision 53/82) |

The wearer's own back-to-back codas almost always agree within 0.05 ms.
Back-to-back non-wearer codas mostly do not. Annotators' labels call the cue
and the answered coda the same whale in about two thirds of the
distant-IPI cases. Non-wearer IPI therefore scatters widely, maybe because
of mixed callers, off-axis recording or measurement noise. "Distant IPI" is
then often the same caller, and the contrast cannot be read as a change of
caller. The cue is "a coda whose IPI is within 0.05 ms of the answered coda",
not "the voice the wearer just answered".

## How many independent units?

*Post hoc, descriptive; requested in review by @siriusfreak. Printed by the
scorer under "Post hoc effective sample size".*

The 158 known cases are not 158 independent trials.

| Unit | Count (previous revision; before the zero-gap rule) |
| --- | ---: |
| Known cases | 158 (159; 169) |
| Distinct answered codas (anchors) | 101 (102; 106) |
| Anchors carrying 2–7 cases | 24, 81 cases (24, 81; 26, 89) |
| Tag-REC streams | 27 (27; 28) |
| Cases on the dominant date, 2015-03-02 | 103 (104; 110) |
| …of which one REC, sw061b `sw061b00` | 62 (63; 69) |
| Dates with known cases | 6 (6) |

| Contrast | Matched: started / cases | Distant: started / cases | MH difference | 95% interval |
| --- | ---: | ---: | ---: | --- |
| All known cases (primary) | 32/84 | 39/74 | −0.145 | −0.216 to +0.088 (dates resampled) |
| First cue per anchor only | 26/49 | 34/52 | −0.117 | — |
| All known cases, RECs resampled within each date (2000, seed 20261220) | | | −0.145 | −0.256 to +0.085 |

Previous revision (before the 30 s coverage rule): 32/85 vs 39/74 (−0.150,
−0.216 to +0.088), first cue per anchor 26/50 vs 34/52 (−0.132), REC
resampling −0.260 to +0.085. Before the zero-gap rule: 32/87 vs 43/82 (−0.155, −0.212 to +0.070), first cue per
anchor 26/51 vs 35/55 (−0.116), REC resampling −0.260 to +0.088.

Keeping one cue per anchor shrinks the difference. Resampling recordings
within dates widens the interval, and zero stays inside it. The effective
sample is closer to about a hundred anchors on 27 recordings, most of them
from one recording on one date. On the earlier case set, the same code
gives 117 anchors (29 with several cases), 26/54 vs 37/63 for the first
cue per anchor and an interval of −0.253 to +0.074. @siriusfreak's separate
recount reported 118 anchors (28 with several), 26/55 vs 37/63 and
−0.252 to +0.076. The one-anchor difference was not traced.

## Counterexamples and ambiguous cases

- **Matched IPI followed by a start.** On sw078a, 19 March 2015, rows 1301
  and 1305 had IPIs of 2.950 and 2.908 ms. The answered voice had 2.950 ms,
  and the wearer started within 3 s both times. Row numbers count the header
  as row 1.
- **Matched IPI with no start.** On sw090a, 31 March 2015, rows 1961–1971 came
  from one voice near 3.24–3.31 ms. The wearer had answered that voice and
  did not start within 3 s after any of the five.
- **Unstable wearer IPI.** On sw106b the wearer's own codas measured
  1.933 ms in one case and 4.042 ms in others. Either the focal labels or
  the IPI measurements are unreliable on that tag. We abstain on 190
  development cues whose voice lay within 0.10 ms of the wearer's. Wearer
  labels were not checked further.

## Does the reversal mean something?

The plan did not predict the reversal, so it should not be treated as a
finding. It is consistent with turn-taking: a whale that has just been
answered might keep its turn. A descriptive check gives no support for
this. The first later coda was another non-wearer start within 3 s after
26/84 matched-IPI cues and 26/74 distant-IPI cues (previous revision 26/85
and 26/74; before the zero-gap rule 26/87 and 31/82). The difference is
also concentrated on one date, which supplies 103 of the 158 cases.
Its confidence interval includes zero when dates are resampled.

**Turn structure is a competing explanation** (post hoc, descriptive;
raised in review by @siriusfreak; printed by the scorer under "Post hoc run
position"). Position counts the non-wearer codas that finished after the
wearer's last coda and before the cue, so it is known at t0. The frozen
baseline has the cue's delay but no position term.

| | Matched IPI | Distant IPI |
| --- | ---: | ---: |
| Second or later in the non-wearer run | 43/84 | 26/74 |
| Median delay after the wearer's last coda | 3.40 s | 2.74 s |
| Wearer started within 3 s, cue first in run | 24/41 | 32/48 |
| Wearer started within 3 s, cue later in run | 8/43 | 7/26 |

| Within position | MH difference (matched − distant) |
| --- | ---: |
| Cue first in run | −0.058 |
| Cue later in run | −0.102 |
| Baseline plus a "later in run" term, then matched IPI added (LODO) | gain −0.0076, coefficient negative in 6/6 folds |

Previous revision (before the 30 s coverage rule): second or later 43/85
(3.38 s); first in run 24/42 vs 32/48 (−0.079); position term gain
−0.0091. Before the zero-gap rule: second or later 44/87 vs 31/82 (3.42 s, 2.77 s); first in
run 24/43 vs 33/51 (−0.062); later in run 8/44 vs 10/31 (−0.162); position
term gain −0.0030.

Starts are much rarer after a cue that comes later in a non-wearer run
(15/69) than after the first one (56/89). Matched-IPI cues come later more
often. That fits a non-wearer caller who keeps going, with the wearer
waiting, rather than an effect of the caller's voice. Within each position
the direction is still against the prediction, but among first-in-run cues
the difference shrinks to −0.06. The reversal stays descriptive and is not
a finding.

## Exclusions (reconciled)

Development, 1,876 candidate non-wearer codas:

| Excluded or retained | Codas (previous revision) |
| --- | ---: |
| No recent wearer coda (none within 30 s) | 847 (863) |
| Cue overlaps the wearer's last coda | 243 (262) |
| Wearer already calling (cue start to t0, or a wearer coda still running at t0) | 232 (248) |
| No answered voice | 59 (63) |
| No IPI | 1 (1) |
| Voice within 0.10 ms of the wearer | 164 (169) |
| Ambiguous voice | 38 (41) |
| Cross-view duplicate in history | 32 (32) |
| Cross-view duplicate in target | 1 (1) |
| Incomplete coda in the cue or its history (row 396 and, post hoc, the rows with a stored zero gap) | 95 (22) |
| **Retained** (158 known + 6 unknown; previous revision 159 + 5) | **164** (174) |
| **Total** (1,712 excluded + 164 retained) | **1,876** |

The "incomplete coda" check runs first, so the 73 newly blocked candidates
leave the other reasons. The later dates had 634 candidates. Of these, 157 came from sw133b, which has
no focal label, 450 were excluded for other reasons (now including 5
incomplete codas, previously 0) and 27 were retained (24 known and 3
unknown).

**Cross-view duplicates.** On each date we compared every wearer coda with
every coda on the other tags. An equal click count with every gap within
2 ms flagged both rows: 457 rows in total, 281 of them wearer rows. Blocking
every case whose history or 3 s target touched a flagged row removed
**33 development cases** (32 history, 1 target) and **21 later cases**
(20 and 1). (Earlier version: 38 development cases; five of them are now
excluded first as "wearer already calling".) The incomplete row 396 is not
used for duplicate matching, nor are the rows with a stored zero gap.

## Independent check

A second script, [voice_reply_check.py](../../experiments/voice_reply_check.py),
was written from the frozen plan without reading the scorer. It uses only
the standard library, with its own CSV parsing, Newton solver and Gaussian
elimination. The model is the same: features, standardization, λ = 1 on
the summed log-loss and an unpenalized intercept. Its dispositions of all
2,510 candidate codas match the scorer's exactly. Every gain, Brier score,
coefficient, imputation sensitivity, completion range and dominant-date value agrees to all nine printed decimals,
so the remaining difference is below 1e-9. The checker does not repeat the
shuffle or bootstrap, nor the post hoc effective-size, voice and run-position
blocks added after review. It does repeat the case-construction corrections (including the zero-gap
rule and its `--zero-ici gap` sensitivity) and the
completion range (now 64 completions), and, since correction 5, the 30 s
coverage rule and its `--coverage any` sensitivity; its self-test covers
them. Since this
revision it also reads the IPI strings with its own exact decimal parser
and has its own grid search (post hoc). In all four `--ipi` modes (exact,
tick, tolerance, float) its dispositions of all 2,510 candidates match the
scorer's, and its self-test puts a pair exactly 0.05 ms apart inside the
band. This is a calculation check on the same data. It is not
a replication.

## Revisions after review

All five corrections below are **post hoc**: they were made after the outcomes
were scored, in response to review of #386. They are not in the frozen plan,
which is unchanged. Both close gaps in the plan's own intent: "Checks 1–6
use only codas that have finished by t0", which needs a known end, and the
"wearer already calling" abstention.

1. **Incomplete gap vector** (Codex review). S19A row 396 (sw061b, a wearer
   coda) declares 54 clicks but the table stores only 40 gap columns, as
   the [T-58 plan](../../experiments/spectral-entry-plan.md) already
   recorded. The first version read the missing gaps as zero, so this coda
   "ended" early and served as the last wearer coda of retained case row 397.
   Now such a row has no known end: it cannot be a cue, is not used to match
   duplicates, and any case where it started by t0 and its stored part ends
   within 40 s of t0 (the 30 s activity window plus the 10 s answered-voice
   search) abstains. 22 development candidates change label; one retained
   case (row 397, distant IPI, started) is removed.
2. **Wearer coda already running at the cue** (Codex review). The plan's
   step 3 only checked wearer codas that *start* between the cue start and t0.
   A wearer coda that started just before the cue and was still running at t0
   slipped through: it was neither finished nor "starting during the cue". It
   now counts as "wearer already calling". 14 more development cases are
   removed (four matched IPI, ten distant).
3. **Exact band edges** (review by @vezmenov,
   [#388](https://github.com/DenisSergeevitch/whales2human/pull/388)). The
   band test now uses exact fractions of the stored IPI strings instead of
   binary floats with a 1e-9 tolerance. No case label changes (all 2,510
   candidates, in both scripts), so every number in the table below stays the
   same. What changes is the reading of the verdict: the plan-faithful
   comparison gives **failed**, and the no-tolerance float run is now a
   labelled sensitivity. The previous revision's lead, "evidence gap", is
   kept visible in the last row.
4. **Stored zero gaps** (contributor self-review, post hoc; found while
   fixing the sibling result #403). Besides row 396, 13 S19A rows store a
   gap of exactly 0 among their first `nClicks` − 1 ICIs (14 rows in all,
   counting row 396, whose 40th gap is 0). A gap of 0 is physically
   impossible, so it is read as missing, exactly like row 396: the coda has
   no known end, its stored gaps stop before the zero, and the same
   abstention applies. The earlier rule (0 used as a real gap) stays
   available as `--zero-ici gap` in both scripts and reproduces the previous
   revision exactly. 78 of the 2,510 candidate dispositions change (73
   development, 5 later). Ten known development cases are removed:
   sw061b rows 465–469 and 566 and sw106b rows 3376 and 3378 (distant IPI;
   four started), and sw106a row 3314 and sw106b row 3379 (matched IPI;
   neither started). Rows with gaps that are tiny but not 0 (for example
   1e-7 s) are left as stored. **The verdict does not change: failed.**
5. **Coverage of a non-reply** (contributor self-review, post hoc; the
   rule the self-review describes for the sibling result #403, implemented here
   from that description because the #403 commits were not available to
   compare). The frozen plan coded "no start"
   when *any* later coda by any role existed on the same tag and REC, however
   far after the horizon. S19A is a partial annotation, so a coda minutes
   later does not show that (t0, t0 + 3 s] was annotated. Now "no start"
   needs another annotated coda on the same tag and REC that starts in
   (t0 + 3 s, t0 + 33 s], i.e. within 30 s after the horizon end (30 s is
   the plan's activity window); otherwise the outcome is unknown. The
   window was set from the reviewer's text, not tuned on these outcomes; it
   is still a proxy, not documented coverage. Exactly **one** known-0
   development outcome becomes unknown: sw061b row 1176 (2015-03-02,
   matched IPI), whose next coda starts 760 s after the horizon. Every other
   known-0 case (87 development, 16 later) has a coda within 14 s after the
   horizon, so no later-date outcome changes. `--coverage any` keeps the
   frozen rule as a sensitivity and reproduces the previous revision line
   for line. **The verdict does not change: failed.**

| Development, known outcomes | Earlier version (published) | After correction 1 | After corrections 1 + 2 (+ 3) | After corrections 1–4 (previous revision) | After corrections 1–5 (current) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cases | 184 | 183 | 169 | 159 | 158 |
| Matched IPI: started / cases | 32/91 | 32/91 | 32/87 | 32/85 | 32/84 |
| Distant IPI: started / cases | 47/93 | 47/92 | 43/82 | 39/74 | 39/74 |
| Date-mean Brier gain | −0.006758 | −0.006705 | −0.004013 | −0.009883 | −0.008486 |
| Coefficient > 0 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 |
| MH difference (date bootstrap 95%) | −0.157 (−0.212 to +0.077) | −0.152 (−0.209 to +0.077) | −0.155 (−0.212 to +0.070) | −0.150 (−0.216 to +0.088) | −0.145 (−0.216 to +0.088) |
| Shuffle p | 0.937 | 0.934 | 0.797 | 0.974 | 0.939 |
| Dominant date removed, gain | −0.0206 | −0.0206 | −0.0181 | −0.0230 | −0.0230 |
| `--strict` known cases, gain, verdict | 182, −0.0056, evidence gap | — | 167, −0.0031, evidence gap | 157, −0.0078, evidence gap | 156, −0.0064, evidence gap |
| MH over all unknown-outcome completions | −0.1670 to −0.1282 | — | −0.1664 to −0.1260 | −0.1625 to −0.1214 (32) | −0.1625 to −0.1086 (64) |
| Verdict with 1e-9 tolerance | fails | fails | fails | fails | fails |
| Verdict with exact band edges (correction 3) | — | — | **fails** (identical labels) | **fails** | **fails** |
| Headline verdict on this page | failed | — | evidence gap (previous revision) → **failed** | **failed** (unchanged by correction 4) | **failed** (unchanged by correction 5) |

## Limits

- All recordings were analysed before, so this is exploratory. It is not a
  replication.
- IPI is an imperfect voice marker. [T-176](../current/alternating-voices.md)
  found repeated roles with widely different IPIs in 36 of 75 sequences.
  Misassigned voices would weaken a real effect toward zero. They would not
  by themselves create a consistent reversal.
- A tag records what reached it. It does not show that the wearer heard or
  attended to the cue.
- One date dominates. The other six supply 55 known cases. One recording
  (sw061b `sw061b00`) supplies 62 of the 158, and the cases share only 101
  answered-coda anchors.
- Missing ICIs are recognised only as empty, NaN or exactly 0. Near-zero
  stored gaps (for example 1e-7 s) are kept as stored; they are equally
  implausible as click intervals but were not part of the post hoc rule.

## Next test

Use paired tags on new dates, where each caller is the wearer of another tag
and its identity does not depend on IPI. Freeze the opposite direction
(matched IPI, fewer immediate starts) and test it there. On paired tags the
caller's identity comes from the other tag's wearer label, not from IPI, so
that test can ask about the caller rather than about IPI scatter.

# Reproduce T-392

[Question and verdict](../../theories/current/extra-click.md) · [First plan](plan.md)
· [Decisions and failures](decisions.md) · [PR #392](https://github.com/DenisSergeevitch/whales2human/pull/392)

## Run

From the checkout root, with Python 3.13 in a virtual environment and
`D` outside the repository, run the following. The optional fetcher
uses Requests. Both calculations run offline. No manual labels.

```sh
D="$HOME/whales2human-inputs"
python -m pip install numpy==2.4.6 scipy==1.17.1 requests==2.34.2
python -I experiments/extra-click/fetch.py "$D"
python -I experiments/extra-click/score.py "$D" --rows > "$D/forecast.txt"
python -I experiments/extra-click/check.py "$D" "$D/forecast.txt"
```

On Windows PowerShell, set `$D = Join-Path $HOME "whales2human-inputs"`
and use this equivalent scoring command for UTF-8 output.

```powershell
python -I experiments/extra-click/score.py $D --rows | Set-Content -Encoding utf8 -LiteralPath (Join-Path $D "forecast.txt")
```

Omit `--rows` for the summary, use `--development` to skip later
forecasts, or use `--labels-only` for the published comparison with
only the two S01 inputs. For the check, keep the full UTF-8 output.
We used Python 3.13.13. Each input must pass SHA-256. The 17 files
take about 625 MB. To prepare them by hand use the following paths.

* [S01 · Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) at
  [7228c8e](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data).
  Put `sperm-whale-dialogues.csv` and `ornaments.p` in `S01/`.
  The latter has [a pinned digest](plan.md) and four batches of literal
  zero and one bytes. Neither script unpickles an object. Read the
  [notebook](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/code/5-ornament.ipynb)
  as text only.
* [S19A · Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
  at aab40e2, `S14/dswp-2014-2016-retagged-maor-2025.csv`. The folder
  name follows the [earlier manifest](../recipient-pace.sha256).
* [S06 · Jacobs et al.](../../SOURCES.md#s06-depth-and-posture), [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2).
  Put the 14 `swYY_TAGprh10.mat` files for the [dates and tags below](#all-dates-and-counterexamples)
  in `S06/`. Use suffix `prh13.mat` for 133b and 134a. Names and hashes
  are in [inputs](../inputs.sha256) and [recipient pace](../recipient-pace.sha256).
  See [S18](../../SOURCES.md#s18-tag-fields) for the field guide.

## Read the output

All row locators include the header as row 1. Times are seconds on
the given tag. Only 103a uses S19A for forecast locators.

* `flag` gives row, tag, four reference tests (any same-role, nearest
  same-role, same REC, pooled roles), first change type, its row and
  its start minus the flagged final click. P means past, F future,
  PF both and a dash neither.
* `screen` counts first exclusions. `withhold` gives tag, reference,
  cue, return if present, extension indicator and reason. A decision
  locks out further A starts until B returns or the window ends.
* `trial` gives tag, reference, cue and target rows, absolute decision,
  return delay from A, previous prompt status, extension, observed
  switch, B and context switch probabilities, extension probability q,
  updated switch probability, saving and four bits. The bits mark B
  between the reference and A, same-REC agreement with S19A on
  focal status and all intervals, ≥100 ms lead, and a prior B
  series spanning the decision. For 103a the second bit is unavailable
  and printed as 0. Negative savings mark every individual loss.
* `check.py` reads the flags by byte offsets and reconstructs pair
  states independently. It uses decimal seconds, truncated histories,
  scalar movement summaries, reordered columns and a separate solution
  of the penalized score equations. No import from the scorer.
  Expect `verified 232 scored and 58 withheld`. Maximum absolute
  difference in trial probabilities or savings here was below 1e−12.
  This checks arithmetic on the same recordings.

## Recount the published labels

For this reproduction only, keep all 22 S01 views of 13 dates
(3,840 series, 21,660 clicks). In file order, split on tag change or
onset gap ≥12 s. In each of 254 blocks take adjacent starts less than
2 s apart greedily from the left, irrespective of role. Both members
become paired. Credit a change on the first different state within
the next four rows **excluding the block’s last row**, or credit the
index row itself if last. Require nonzero block duration. This omits
one of 151 flags, row 687. Controls are unflagged with no flag from
four rows back through three ahead in the block, again excluding the
last row in that search. These boundaries reproduce notebook cells
32–37 (zero based). The resulting odds ratio is 1.56.

| Group | Changes / rows | Last | Same role first | Other first | Other by final¹ | Wearer after final¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Comparison | 1,524 / 2,985 | 184 | 599 | 741 | 50 | 241 |
| Flagged | 93 / 150 | 15 | 48 | 30 | 2 | 9 |
| Both earlier and later reference | 31 / 55 | 0 | 21 | 10 | 2 | 1 |
| Earlier only | 25 / 34 | 13 | 4 | 8 | 0 | 3 |
| Later only | 22 / 42 | 0 | 18 | 4 | 0 | 0 |
| Neither | 15 / 19 | 2 | 5 | 8 | 0 | 5 |

¹ Subsets of other first. The last four rows partition the flags.
[#115](https://github.com/DenisSergeevitch/whales2human/pull/115) also
tests **any** later change on another role. Here we locate only the
first, so a subsequent change cannot replace an early or same-role one.
[#116](https://github.com/DenisSergeevitch/whales2human/pull/116)
examines pairing and [#125](https://github.com/DenisSergeevitch/whales2human/pull/125)
studies repetition.

The [article’s definition](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
allows a neighbor in either direction. Count any one-shorter series
with the same role and tag and a strictly earlier onset within 10 s.
89/150 have one, also 89 within REC. Just the nearest gives 86.
Allowing any role gives 100. Using the prior final click instead of
onset for the 10 s limit, even allowing overlap, gives 92. These are
availability checks, with no attempt to reconstruct a labeler’s intent.
For example row 170 has six clicks. Row 168 on that role is 12.9798 s
earlier, row 172 only 5.6552 s later. Both have five.

On the one-view-per-date sample below, 48/119 lack an earlier match.
Six first changes follow the last click on the wearer and two also
have a prior match. Drop March 2 and these become 22/52, three and one.
The four all-view cases with both a prior match and a subsequent first
change on B illustrate the difference between group timing and B’s
return. Inspect `TsTo`, `Whale`, `nClicks` and the cumulative ICIs.

| S01 cue → change | Earlier A → B | Current A → B | What the forecast sees |
| --- | --- | --- | --- |
| 618 → 619 | 614 → 616, 4.3692 s | 3.2292 s | Both late. S19A 608, 610, 612, 613 preserve the roles despite a shorter REC name. |
| 1497 → 1498 | A reference 1496 just 1.450075 s earlier | 2.512225 s | Other view 078c. The previous window is still open. |
| 3039 → 3040 | 3035 → 3036, .4407 s | 3.1245 s to 3040 | Other view 100b. B row 3038 starts simultaneously with A. |
| 3148 → 3149 | 3146 → 3147, 3.7294 s | 4.0000 s | Both late. B’s prior series continues through the decision. |

## Whose clicks?

A role is local. Within S01, role 1 is the putative wearer. Retain
the whole timeline but withhold any forecast with a B history or
target also marked as wearer on a different tag that day with equal
count and all gaps within 2 ms. Check all views first as in
[#19](../../theories/current/return-clock.md#two-tag-correction).
This deliberately conservative veto also catches chance matches.
For example 2549 and 2551 resemble 2261 and 2263 respectively on
the other tag, all credited as wearer. The second veto involves 2733
and 2735. The recorded roles precede the timing tests. We fill no missing
calls. The 103a replay uses [S19A](../../SOURCES.md#s19a-retagged-deployment)
role and focal labels, with no second tag.

Two S01 first changes start early on the **same recorder**.
Compute next onset minus flagged onset minus the sum of its gaps.
These locators differ from rows 3801–3802 in
[#134](https://github.com/DenisSergeevitch/whales2human/pull/134).

* 1369 → 1370 (078a, roles 1 → 3) is **775.5833 ms early**.
  The later onset is only 39.5 microseconds from the second click
  of 1369. Another series, 1368, overlaps. S19A 1353–1354 retain
  both marks. The simultaneous tag has a gap match to 1369 in 1504
  but no full match to 1370 within 2 ms. Treat the second source as
  uncertain.
* 1915 → 1916 (085a, roles 1 → 2) is **66.5421 ms early**. S19A
  1882–1883 include the two patterns inside longer series starting
  earlier. The sixth click of 1883 and final click of 1882 keep
  that order, but the start boundary changes.

The decimals give table precision. As in [W03](../../discoveries/paired-starts.md),
for direct paths in a common medium, a sound
travelling from A via B to the recorder cannot beat the shortest
A-to-recorder path. Under those assumptions the marked B sound
cannot be a reaction to the final click. Echoes, a missed direct
arrival or misassigned marks would undermine that reading. Neither
example establishes two independent callers. Here the apparent second role
is off-tag. Our forecast uses the opposite direction.

As a stronger check, search other development tags for the two A
prefixes credited to their wearer and a non-wearer B return with
matching gaps. The [exploratory check](decisions.md#after-resolving-the-label-mismatch)
requires a unique ordered triple in one REC with ≤10 ms spread of
inter-tag start offsets. Only **two** of 207 scores pass (35 on
dates with another view). No unique match under any of ten shifts of
the B offset. Both matches share a series in the same encounter.

| On 119b | On 119a | Offset spread | B switch | Extension |
| --- | --- | ---: | --- | --- |
| 3508, 3511, 3512 | 3413, 3416, 3417 | 1.0 ms | Prompt to late | No |
| 3511, 3514, 3515 | 3416, 3419, 3420 | 1.1 ms | Late to prompt | Yes |

For the second triple, subtract 119b starts from 119a starts to get
1870.1593, 1870.1597 and 1870.1604 s. Largest gap discrepancies
are .0229, .0400 and .0666 ms. A’s first three clicks span .1544 s
then .8413 s, a substantial rhythm change. S01 3514 has **five**
clicks by the decision and a sixth 6.95 s after the fifth.
119a row 3419 and S19A row 3608 on 119b agree on the first five
and omit that sixth. The extra count was visible either way.
The remote within-click pulse estimates also vary. Median positive
IPI fields on S19A 3602, 3605, 3608 are 2.34, 5.23 and 7.07 versus 3.32,
3.32 and 3.33 on the putative caller’s tag (3507, 3510, 3513).
We do not treat these as fingerprints. Even reciprocal timing is
a consistency check, with no proof of direct paths or hearing.

## Locked forecast

Use [the repository split](../README.md#which-recordings-count), the
[development views](../entry_motion.py) and [implementation choices](decisions.md).
Order by onset in REC, within tag. At A onset count n≥3 clicks so far
in its latest same-role series, begun 2–10 s ago and quiet for ≥400 ms
in the annotations. Use only the reference prefix at A
onset and the new opening through n for context. If click n
arrives by 1.35 s, wait 400 ms. Set E = 1 for any further A click through
that instant. Skip if A or B starts again before or at the decision
(including starts tied with A), or another visible click is within
2 ms of a cue mark. Removing every mark past decision must preserve
the live history, eligibility and features on all 290 locked cases.

B starts in [previous A, previous A + 2 s) define prior prompt
status. Among marked returns after the decision through A + 10 s,
compare the first B delay to the same strict 2 s boundary. Missing
marks never establish silence. The previous status may miss an
unmarked prompt return. Requiring some B between A starts retains
205/207 scores. Decisions assume annotated onsets, boundaries and
role labels available as marked. This is no test of online detection.

| First disposition | Development | Later S01 | S19A 103a |
| --- | ---: | ---: | ---: |
| REC labels / series / clicks | 101 / 2,453 / 13,891 | 42 / 455 / 2,698 | 14 / 134 / 659 |
| Other-role starts considered | 1,593 | 334 | 87 |
| Locked by earlier decision | 163 | 8 | 6 |
| Missing or recent reference | 321 | 60 | 26 |
| Too short or last mark too close | 2 | 0 | 0 |
| No prior B in 10 s | 648 | 192 | 36 |
| No nth click in time | 33 | 10 | 6 |
| B by n / during wait | 109 / 22 | 17 / 11 | 2 / 0 |
| New A / competing mark / no movement data | 0 / 39 / 3 | 0 / 8 / 0 | 0 / 2 / 0 |
| Return unknown / disputed | 45 / 1 | 8 / 1 | 3 / 0 |
| Scored / distinct REC labels | 207 / 35 | 19 / 8 | 6 / 3 |

Use file time for depth, pitch and acceleration. End the last window
1 s before A. Use 5 or 6 samples for trailing medians at 10 or
12.5 Hz. The development records stop 30 s before estimated release.
Motion, local activity and the two rhythms cannot capture everything
shared, especially background sound, clock error or a change of caller.

Fit three ridge logistic models on training dates only. The first
predicts switches from B history and movement with equal exposure
time. The next two use that history and the shared context to predict
switches and E respectively. For context log odds z and estimated
extension probability q, the update is `z + log(1.56) × (E − q)`.
Holding history fixed, this multiplies the switch odds by 1.56 for
an extension relative to no extension. Even a day with E always
zero can gain from subtracting q.

## All dates and counterexamples

Switches over returns by cue, then individual forecasts with lower
loss than context. Last four columns are mean loss or saving in nats.
Development ends at 090b. S19A 103a is a separate replay. No fitting
on any replay date.

| Date and tag | E = 1 | E = 0 | Wins | B | Context | Update | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 106a | 0/1 | 0/1 | 1/2 | 0.02599 | 0.01432 | 0.01606 | −0.00174 |
| 2014-04-24 114b | 0/0 | 0/10 | 10/10 | 0.18745 | 0.13457 | 0.13105 | +0.00352 |
| 2014-04-29 119b | 1/1 | 1/1 | 1/2 | 2.04477 | 1.86759 | 1.65194 | +0.21565 |
| 2015-03-02 061b | 1/8 | 48/116 | 69/124 | 0.48753 | 0.48394 | 0.48513 | −0.00119 |
| 2015-03-19 078a | 1/3 | 8/15 | 8/18 | 0.16813 | 0.12552 | 0.12874 | −0.00322 |
| 2015-03-26 085a | 0/0 | 8/48 | 40/48 | 0.15395 | 0.16106 | 0.15726 | +0.00380 |
| 2015-03-31 090b | 0/0 | 1/3 | 2/3 | 0.22979 | 0.25994 | 0.25133 | +0.00862 |
| 2015-04-01 091a | 2/3 | 1/5 | 6/8 | 0.63961 | 0.61506 | 0.56712 | +0.04794 |
| 2015-04-07 097a | 0/0 | 0/3 | 3/3 | 0.03084 | 0.01050 | 0.01037 | +0.00013 |
| 2015-04-10 100a | 0/0 | 0/3 | 3/3 | 0.02722 | 0.01789 | 0.01758 | +0.00030 |
| 2016-04-24 115b | 0/0 | 0/4 | 4/4 | 0.01441 | 0.00647 | 0.00625 | +0.00021 |
| 2016-05-12 133b | 0/0 | 0/0 | 0/0 | — | — | — | — |
| 2016-05-13 134a | 0/1 | 0/0 | 0/1 | 3.02072 | 4.41511 | 4.84309 | −0.42798 |
| 2016-04-12 103a | 0/3 | 1/3 | 2/6 | 0.09624 | 0.09699 | 0.11120 | −0.01421 |

On development, 3/13 versus 66/194 switch. The prior status mix
matters. Among previously prompt returns the figures are 1/1 vs
59/70, among the rest 2/12 vs 7/124. Only four dates contain both
values of E. The best development extension is 3514. One costly
miss is 327 → 328, a late return after 9.1303 s. The update raises
switch probability from .1871 to .2640, costing .09941 nats.
Only five of 207 decisions are flagged, all extensions. At the
[exploratory](decisions.md) 20% per-gap tolerance only 423 → 426
adds just one click to a similar rhythm. The first changed row is
427 (role 2). The wearer starts at 429, late again.

Averaging all predictions equally instead of by date gives savings of
+.00225 in development and −.00223 on later S01. On later S01 the
largest loss comes from 3813 → 3814, with just 69 ms left at decision.
The two gains on extensions, 2682 and 2686, have B already active
through decision or just 16.6 ms left. Requiring ≥100 ms removes
2686 and the only score on 134a (+.00729 across four dates). Also
excluding ongoing B leaves one extension and +.00007. The two
later samples together have only seven extensions.

## What survives the checks?

The [first plan](plan.md) has sufficient support (207 scores, 13
extensions, both outcomes, four dates with both cue values). The
point estimate beats both benchmarks. Four later S01 dates gain,
three without an extension. Both the date removal and rotation
requirements fail. The verdict stays **inconclusive**.

* Resample scoring dates with replacement 10,000 times keeping fits
  fixed, seed 392. Central 95% ranges of mean saving are
  [−.00053, +.09425] in development and [−.25668, +.02883] on later
  S01. Too few dates for a precise interval. No interval from 103a
  alone. Shared training sets and possible repeated individuals limit inference.
* Rotate E − q among scored opportunities in time order within each
  REC and A role. Include zero shift, 999 draws. The null mean is
  +.01065 with 99/999 at least as good (add-one tail .100).
  Only 88/207 scores are in groups containing both cue values.
  Rotating E alone and keeping q fixed gives +.01660 and 316/999.
  Always setting E to zero with q unchanged saves .00188. These
  are stress tests. Within-recording activity can still drift.
* Fixed predictions without 3514 save .00140. Excluding returns within
  100 ms of the 2 s boundary leaves 198, saving .00144. Requiring
  ≥100 ms from decision to return leaves 206, saving .03226.
  Two B series span decision. Removing them leaves .06327 because
  the two-case April date now has just its most favorable case.
* At 0.1 ms tolerance for onset and each gap, requiring complete
  S19A agreement in the same REC on focal status, count and timing
  for A, reference and all B gives 129 decisions, nine extensions
  and +.00157. Require the exact role with only the A prefixes
  known at each cutoff and get 130, ten and +.03238. Matching that
  role by deployment across REC name changes gives 190, eleven and
  +.00139 for complete series or 191, twelve and +.03220 for prefixes.
  The lost full-series case is 3514. No replacement or refitting.
  S19A has 14 rows with incomplete gaps. Another 157 rows on
  133b lack focal assignments. None affects 103a.

## Why a smaller update cannot pass

Drop each development date from training **and** evaluation and refit
each remaining held-out fold. The mean savings are +.03779, +.03663,
+.00021, **−.02458**, +.03856, +.04042 and +.03572 in table order.

Write r = E − q and let p be the context probability. The saving
at weight w is the log likelihood at z + wr minus that at z.
Its derivative at zero is r(y − p) for observed switch y. Its
second derivative is −r² p(w)(1 − p(w)), always nonpositive.
Averaging by date preserves concavity. Without 061b only 83 returns
and five extensions remain. The mean derivative at zero is
**−.051144**. Therefore the saving at any
w > 0 is at most −.05114 × w in that deletion. No positive
weight on this same residual passes every deletion. The limit
applies to this update and these fits alone.

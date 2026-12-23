# Recheck: joint settling against a pre-level-matched null

@aklto with Claude Code · recheck of [T02 · Joint settling](../theories/current/joint-quiet.md)
([#1112](https://github.com/DenisSergeevitch/whales2human/pull/1112)) ·
[Plan](joint-quiet-recheck-plan.md) (committed before scoring) ·
[Code](joint_quiet_recheck.py)

**Exploratory. Same four dates as #1112; only three contribute to
Test 1.** This is a third-party sensitivity check of one rival
explanation, written with separate code. It is not an independent
replication.

## Result in one paragraph (revised post hoc after two reviews and the maintainer's review)

On the 36 of 51 cues that could be matched, from three dates, the joint
gain is not explained by the absolute level of the pre-window. We
compared each cue with shifts of both tags (10–300 s) whose pre-window
level matched each tag's level within a factor of 1.25. The cue rate was
higher than the control rate on all three dates that kept cues. This is
narrower than "regression to the mean": regression toward a local
baseline was not tested by the plan (check (j) below), and the 15 cues
that could not be matched include three of the four highest second-tag
pre levels on 2015-03-31 and 4 of the 17 hits.

Without the single 2015-04-01 cue, the gain is **24.3 points** (36.7% vs
12.4%). 30 of the 36 scored cues come from one date, 2015-03-31. They
span 5,152–33,734 s of tag time in six time clusters (five for all 40
cues of that date; check (i)). Taken alone, that date gives 33.3% vs
16.2%. The significance is therefore not calibrated, and the planned
"survives" means only that the gain clears the planned margins.

**Added after the PR was opened.** @abarsegov's checks on these
records, recomputed here (section "Third-party check" below), find part
of the gain before the coda as well: against the same matched controls
the earlier side gains 9.1 points where the later side gains 24.3,
leaving 15.2 points from two dates. Their same-event pairing does not
pass their frozen shift test. Its statistic E is the joint later rate at
the same coda minus the rate when the two tags are paired across
different codas of the same time cluster; D is E minus the same
difference on the earlier side. With dates weighted equally, as their
plan fixed, E is reached by 55 of 436 synchronized shifts (12.6%), and
pooled D by 33 (7.6%); their rule allowed at most 5%. Joint settling is
therefore not shown to be specific to the logged coda times.

**Why this differs from #1112's own fragility numbers** (added post hoc
after the second review). The #1112 page reports a gain below 10 points
without April 1 (23.3% vs 15.0% at ±12 s, +8.3 points) and 24 of 106
nearby shifts at least as high. On the same cues this recheck reports
+24.3 points. The difference comes mostly from the cues and dates that
enter the equal-date mean, not from the matching. Both 2015-03-19 cues (0
hits) abstained, so that date drops out of Test 1, and 13 more cues
abstained on the other dates. Check (f) changes one thing at a time,
without April 1: #1112's ±12 s controls give +8.3 points; all valid
10–300 s shifts on the same 51 cues give +9.6; dropping 2015-03-19 gives
+21.6; keeping only the 36 scored cues gives +23.5; matching the pre
level gives +24.3. Matching moves the gain without April 1 by about
one point (five points with all dates). If
2015-03-19 enters Test 1 at zero gain, as in its #1112 counts (0 hits,
0 shifted), Test 1 reads +37.1 points with all dates and +16.2 without
April 1, instead of +49.5 and +24.3. The planned verdict does not
change, since 16.2 is still at least 10.

After **other** external codas on the same eight tags, no gain over
matched controls was detected (planned Test 2: +4.9 points, not
excluding 10). Many of these codas are not single-tag. The maintainer,
@DenisSergeevitch, found that 164 of the 475 Test 2 candidates match a
coda on another tag of the same date, almost all logged there as that
tag's wearer's (check (l), post hoc). Codas logged on one tag only also
show no detected gain: +4.5 points, and +5.3 on 2015-03-31, the only
date with many cues in both checks (check (m)). Each tag alone at the
joint cues gains +8.2 on that date (check (c)). Whether codas logged on
two tags differ stays open. The earlier comparison mixed the two
groups. 161 of the 164 match a wearer row, so they are mostly the other
tagged whale's own codas, which #1112's selector removes from the joint
cues. They gain +17.8 points on 2015-03-31 (46 codas) and +0.1 with
equal dates, pulled down by three 2015-03-19 codas at −27.6 (+9.3
without that date; descriptive, check (n)). This says nothing about
third-party codas heard on two tags.

Three of the 17 merged hits (rows 2196, 2200 and 2207) do look like
regression cases. Their second-tag pre levels (1.05, 0.73 and 0.85 rad)
are among the highest on the date. Matched controls pass 60–70% of the
time (post hoc, factor 1.5).

*Earlier wording, replaced after review:* "shows no effect beyond
matched controls … So the effect is tied to the 51 codas logged on both
tags, not to external codas in general." This overstated a null.
Problem 3 of the review also showed that the Test 2 pool could contain
dual-logged codas.

*Replaced after the second review:* "On these dates the joint gain is
not explained by regression to the mean from a busy pre-window", "one
bout on 2015-03-31", and a comparison of the equal-date +4.5 with the
+8 of a single date. Only the absolute pre level was matched, on 36
cues from three dates; the 30 cues of 2015-03-31 are spread over eight
hours.

*Replaced after the maintainer's review:* "After **other**, strictly
single-tag external codas on the same eight tags, no gain over matched
controls was detected (+4.5 to +4.9 points, not excluding 10). On
2015-03-31 … they gain +4.8 points (check (d)). … So this check gives no
evidence that codas logged on both tags differ." Checks (d) and (k)
compared each coda only with external codas on other tags. They missed
codas that the other tag logged as its own wearer's, so the (d) pool was
not strictly single-tag and the comparison with (c) was invalid as
computed.

## Reproduction

`recount_quiet.py` (merged) printed 111 / 92 / 51 and equal-date gain
0.3125. My separately written selector rebuilt the same 111 / 92 / 51
and the same 17 joint hits by row number. Post hoc after the second
review, check (e) asserts that its 51 cue row pairs equal the merged
ones; `joint_quiet_recheck.py` itself only asserts the counts.

Credit: the hashes and the break constants copied into
`joint_quiet_recheck.py`, and the cue selector reused by both post hoc
scripts, are from @eugeneasib's `recount_quiet.py`
([#1112](https://github.com/DenisSergeevitch/whales2human/pull/1112)).
The release stops come from @vezmenov's `turn_window.py`. The plan says
"copied with credit" but named no one; this note supplies the names
(post hoc, after independent review).

## Test 1 (primary, planned): joint rule vs pre-matched joint shifts

Shifts of 10–300 s, same δ on both tags, each tag's control pre value
within ×1.25 of its cue pre value, ≥5 matched shifts per cue.

| Date | Cues scored | Cue rate | Matched control | Unmatched control |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 119a/b | 5 of 8 | 0.400 | 0.086 | 0.129 |
| 2015-03-19 078b/c | 0 of 2 | – | – | – |
| 2015-03-31 090a/b | 30 of 40 | 0.333 | 0.162 | 0.139 |
| 2015-04-01 091a/b | 1 of 1 | 1.000 | 0.000 | 0.136 |

The unmatched column averages all valid 10–300 s joint shifts over all
cues of the date (8, 40 and 1), abstained cues included (note added
after the second review). On the 36 scored cues it is 0.134 equal-date,
0.132 without April 1 (check (f)).

- Abstained: 15 of 51 cues had fewer than 5 matched shifts (both
  078b/c cues; 4 of the 17 merged hits: 3556, 2196, 2200, 2207).
- Equal-date: 57.8% vs 8.3%, gain **49.5 points**. Monte Carlo (10,000
  draws, one matched shift per cue): 95% range 2.2–17.8%, p < 0.0001.
- Without 2015-04-01: 36.7% vs 12.4%, gain **24.3 points**. Post hoc
  draws for that subset: 95% range 3.3–26.7%, p = 0.0003.
- Omitting one date: +58.6 (no 119), +65.7 (no 090), +24.3 (no 091).
- Pre percentile of each cue among the same tag's shifted pre values:
  median 0.43 on the first tag and 0.73 on the second; above 0.5 in
  22/51 and 31/51. The planned diagnostic (median above 0.5 on both
  tags) was not met. Post hoc reading, after independent review: the
  pre window tends to be elevated on the second tag of each pair
  (median 0.73, 31/51), not on the first (0.43, 22/51); tags are taken
  in alphabetical order, so the second is b (c on 2015-03-19). Per cue it is
  above 0.5 on both tags for 16 of 51, on at least one for 37 and on
  neither for 14 (check (h)). *Replaced after the second review:* "The
  pre window is elevated on one tag of each pair, not on both."
- Planned verdict: **survives** (gain ≥ 10 points, p ≤ 0.05, ≥ 10 points
  without April 1).

### Post hoc sensitivity: matching factor 1.5

Run after seeing the primary output because 15 cues abstained. 4 of 51
abstain. Equal-date 57.2% vs 14.6%, gain 42.7 points, p = 0.0008;
without April 1 gain 18.75 points. The three high-pre hits 2196, 2200
and 2207 enter with matched-control rates of 0.60, 0.67 and 0.70.

## Test 2 (secondary, planned): single-tag rule on other external codas

475 unmatched external codas (Whale > 1, Focal = 0, 5–40 clicks) on
the eight tags, 245 taken at ≥ 8 s spacing per tag, 0 invalid windows,
3 abstained, 242 scored.

| Date | n | Cue rate | Matched control | Unmatched ±12 s |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 21 | 0.429 | 0.385 | 0.476 |
| 2015-03-19 | 17 | 0.294 | 0.296 | 0.471 |
| 2015-03-31 | 136 | 0.434 | 0.373 | 0.357 |
| 2015-04-01 | 68 | 0.397 | 0.305 | 0.279 |

Equal-date 38.8% vs 34.0%, gain 4.9 points. p = 0.1196 in the first
run, before the post hoc lines were added. The committed script prints
0.1135, because those lines consume the random stream first. Against
unmatched ±12 s shifts the gain is −0.7 points. The script's verdict
label is "no single-tag settling beyond matched shifts". Read it as
"not detected" (see the revised paragraph). *Removed after review:* an
unprinted "about 60% per tag" figure. It is replaced by check (c) below.

*Added after the maintainer's review:* the pool is not single-tag. 164
of the 475 candidates, and 80 of the 245 taken, match a coda on another
tag of the same date, almost all logged there as that tag's wearer's
(check (l)). The planned result above is unchanged.

## Post hoc checks after review

Run with `joint_quiet_posthoc.py`, a second implementation. It takes
the cues from the merged #1112 selector, not from my selector, and
rescores the windows with new numpy code.

- (a) It reproduces the 17 merged hits by row number (asserted).
- (b) Test 1 rescored gives the same per-date values and gain
  (0.4951; 0.2426 without April 1). On 2015-03-31, 10 of 30 cues hit,
  against a mean control rate of 0.162. Shift steps of 6 s (windows
  that do not overlap, at least 3 matches) leave only 15 cues on two
  dates (gain 0.56), which is too few to inform.
- (c) Each tag alone at the joint cues, against single-tag matched
  shifts:

  | Date | Tag-cues | Rate | Matched |
  | --- | ---: | ---: | ---: |
  | 2014-04-29 | 16 | 0.438 | 0.323 |
  | 2015-03-19 | 3 | 0.333 | 0.166 |
  | 2015-03-31 | 80 | 0.488 | 0.406 |
  | 2015-04-01 | 2 | 1.000 | 0.258 |

  The equal-date gain is 27.6 points, but on the only well-sampled date
  it is +8 (+8.2).
- (d) Test 2 restricted to external codas with no ≤ 2 ms pattern match
  to an external coda on another tag of the same day: 694 codas, 226
  removed as possible dual-logged, 237 scored, 3 abstained. The result
  is 38.4% vs 33.9% (+4.5 points). Per-date gains are +4.3, −0.2, +4.8
  and +9.1.
  *Framing corrected after the second review:* 219 of the 226 removed
  codas are the merged matched rows, which Test 2 had already excluded.
  *Corrected after the maintainer's review:* (d) did not compare with
  codas that another tag logged as its wearer's. So its 237 codas are
  not strictly single-tag: 75 of them match a wearer row on another tag.
  Check (m) repeats (d) with wearer rows. *Replaced:* the label
  "strictly single-tag", which the script still prints; "Only 7 of the
  475 Test 2 candidates, and 5 of the 245 it took, had a match on
  another tag (check (k)). So the planned Test 2 pool was already almost
  entirely single-tag, and (d) changes it very little. Compare (c) and
  (d) on the same date: +8.2 vs +4.8 on 2015-03-31."

Pitch values are sums of absolute 10 Hz differences in the S06 `pitch`
variable, read as radians.

## Post hoc checks after the second review

Run with `joint_quiet_posthoc2.py`, after a second independent review.
None of it enters the planned verdict. Cues come from the merged #1112
selector; windows are scored with the helpers of `joint_quiet_posthoc.py`.

- (e) The 51 cue row pairs rebuilt by `joint_quiet_recheck.py` equal
  the merged ones (asserted). The plan required this; the first script
  only asserted the counts.
- (f) Reconciliation with #1112, one change at a time (cue rate vs
  control rate, equal-date, gain in points):

  | Step | All dates | Without 2015-04-01 |
  | --- | ---: | ---: |
  | 1. #1112 design: 51 cues, ±12 s shifts | 42.5 vs 11.25, +31.25 | 23.3 vs 15.0, +8.3 |
  | 2. Same cues, all valid 10–300 s shifts | 42.5 vs 13.7, +28.8 | 23.3 vs 13.7, +9.6 |
  | 3. Drop 2015-03-19 (49 cues) | 56.7 vs 13.5, +43.2 | 35.0 vs 13.4, +21.6 |
  | 4. Only the 36 scored cues | 57.8 vs 13.3, +44.4 | 36.7 vs 13.2, +23.5 |
  | 5. Same, pre-matched (Test 1) | 57.8 vs 8.3, +49.5 | 36.7 vs 12.4, +24.3 |
  | 6. Test 1, 2015-03-19 at zero gain | +37.1 | +16.2 |

  Step 1 reproduces the #1112 page. Most of the change is step 3: the
  0-of-2 date leaves the equal-date mean. The matching (step 4 to 5)
  adds about one point without April 1 and five with all dates.
- (g) The second scorer recomputes the Test 1 Monte Carlo (10,000 draws,
  seed 20261222, its own random stream): p < 0.0001 with all dates
  (95% range 2.2–17.8%), p = 0.0005 without April 1 (3.3–26.7%; the
  first scorer printed 0.0003). Applying the planned rule, it also
  returns **survives**.
- (h) Pre percentile per cue: above 0.5 on both tags 16/51, on at least
  one 37/51, on neither 14/51; medians 0.430 and 0.725.
- (i) 2015-03-31 in time clusters (first-tag seconds; a new cluster
  starts after a gap of more than 600 s, so the ±300 s shift ranges of
  two clusters do not overlap). All 40 cues form five clusters; the 30
  scored cues form six:

  | Seconds | Cues | Hits | Cue rate | Matched control |
  | --- | ---: | ---: | ---: | ---: |
  | 5,152–5,315 | 7 | 2 | 0.286 | 0.083 |
  | 12,405–13,175 | 11 | 3 | 0.273 | 0.171 |
  | 14,667 | 1 | 1 | 1.000 | 0.200 |
  | 29,088–29,888 | 7 | 3 | 0.429 | 0.184 |
  | 33,034 | 1 | 0 | 0.000 | 0.043 |
  | 33,710–33,734 | 3 | 1 | 0.333 | 0.294 |

  The cue rate is above control in 5 of 6 clusters. Leaving one
  cluster out gives +23.1 to +26.3 points without April 1. A cluster
  bootstrap (clusters resampled within each date, 10,000 draws, seed
  20261222) gives a 95% range of +20.7 to +29.6 points, with no draw
  below 10. It holds each cue's control rate fixed, and 2014-04-29 is a
  single cluster, so it is descriptive, not a calibrated test. A
  cluster-level null that moves a whole cluster by one shift is not
  possible under the planned matching: no shift is matched for every
  cue of any cluster with more than one cue.
- (j) Regression toward a local baseline: also requiring each tag's
  [−6,−4) s block to match the cue's leaves 3 cues (×1.25) or 9 cues
  (×1.5; gain 34.5 points), too few to inform. So only the absolute pre
  level was tested. *Added after the PR was opened:* @abarsegov's
  reflected check holds C fixed instead and compares both sides against
  the same matched controls: +24.26 later, +9.08 earlier, +15.18
  difference (section "Third-party check" below).
- (k) Test 2 pool: of 694 external codas on the eight tags, 219 are
  merged matched rows (each matches another tag by construction). Of
  the 475 Test 2 candidates, 7 match an external coda on another tag of
  the same day; of the 245 taken, 5. *Corrected after the maintainer's
  review:* (k) did not compare with wearer rows. With them, 164 of the
  475 and 80 of the 245 match (check (l)). *Replaced:* "7 match a coda
  on another tag".

## Third-party check by @abarsegov, recomputed here (post hoc)

After this PR was opened, @abarsegov with OpenAI Codex posted three
exploratory checks on the same records, each planned after seeing the
previous result
([comment](https://github.com/DenisSergeevitch/whales2human/pull/1179#issuecomment-7942924496),
[write-up](https://github.com/abarsegov/whales2human/blob/dc4c8b78b4813cad33b8c836eb30e5226942fa26/experiments/joint-mirror-results.md)).
[`joint_quiet_thirdparty.py`](joint_quiet_thirdparty.py) recomputes them
from their write-up and plans; their code was not read or run. It is
not a fully separate computation. It reuses the merged #1112 selector
and this recheck's trace loader, window validity and 2 s block sums
(`jq.Trace.valid`, `jq.Trace.block`). Their replay also runs on
`recount_quiet.py` and `joint_quiet_recheck.py`, sharing at least the
selector and the trace loader. So the agreement checks mainly what is
built on those parts: sides, pairing, clusters, shifts and weighting.

The script prints 137 MATCH lines; one line can hold several values.
131 cover the script's four items (their three checks). One more line
there reads CLOSE: the shift mean of E is 2.07 against their 2.06 (exact
2.06503; cause unknown). The other 6 MATCH lines cover their extra
no-annotation control. Its counts and means match only with windows
anchored at the rounded-up onset sample, a variant chosen after the
first run. Anchored at the exact onset, two cluster counts differ by one
(294/326 against 293/327) and E reads 1.34 against 1.35. The script's
plan sits in its docstring and is committed together with the code and
output, so the commit history does not show that the plan came first. Full
output: [joint-quiet-thirdparty-output.txt](joint-quiet-thirdparty-output.txt).

Their results, as recomputed:

- **Fixed reference.** Holding C = [−2,0) s fixed, both tags fall below
  0.8 × C at R = [2,4) s more often than at L = [−6,−4) s: 12 cues
  later only, 4 earlier only, 5 both and 30 neither. Without April 1,
  with equal dates, 23.33% vs 10.83% (+12.50 points). This rests on the
  0.8 threshold. Without it (both R < L minus both L < R) the contrast
  is only +2.50 points, as they note, and three of the nine ±1-sample
  offsets fall below 10 points (all stay positive).
- **Against this recheck's matched controls.** The later side is exactly
  Test 1 (R < 0.8 × C on both tags): +24.26 points without April 1. The
  same matched controls give +9.08 points on the earlier side, so
  later minus earlier is +15.18 points, from two dates. This is a
  partial answer to check (j): about a third of the Test 1 gain also
  appears before the coda.
- **Same-event pairing.** Within time clusters (49 cues), both tags pass
  after the same event in 22.76% of cues against 12.97% for pairings of
  different events (E = +9.78 points, equal dates). The same difference
  on the earlier side is −13.61, mostly from March 19's −50, so
  D = +9.78 − (−13.61) = +23.39. The sign requirements of their
  pairing plan passed, as they report.
- **Synchronized shifts.** Moving both tags and every cue together by
  10–300 s (436 valid shifts), E is reached or exceeded by 55 shifts
  (12.6%) with equal dates and D by 33 (7.6%) with pooled cues. Their
  frozen rule fixed equal date weights in advance and required at most
  5% for both E and D, also without March 19 and pooled. So it fails, as
  they report. They add that the favourable two-date result cannot
  replace those requirements.

Their write-up also shows:

- Without March 19, E is reached by 1 of 436 shifts and D by 20 (4.6%).
  Pooled, E is reached by 14 (3.2%) and D by 33 (7.6%).
- On March 31 alone (39 of the 49 cues), E is reached by 46 shifts
  (10.6%) and D by 123 (28%; observed D there +2.32).
- On the ten-second grid, E is reached by 7 of 45 shifts and D by 1.
  These 45 do not overlap for a given cue; windows of different cues can
  still overlap.
- March 19 gives a large directional contrast without a single observed
  joint hit.
- Their cluster-unit control, which keeps only shifts with no annotated
  start in any shifted [−6,+4) s window, has means of 12.91% joint,
  E +1.35 and D −0.60, against the observed 22.76%, +9.78 and +23.39.
  This comparison is descriptive. Our recount matches it only with the
  rounded-up onset anchoring (see above).

Added here (post hoc, not in their write-up):

- March 19 has two cues but a third of the equal-date weight. Across the
  436 shifts its own E is +50 in 54, 0 in 342 and −50 in 40; observed,
  it is 0. In 54 of the 55 shifts that reach the observed equal-date E,
  March 19 alone has E = +50.
- On April 29 alone (8 cues), E is reached by 9 of 436 shifts (2.1%) and
  D by 33 (7.6%), so D fails 5% there too.
- The synchronized shifts are not matched on pre level. About a quarter
  of the shifted cue windows (5696 of 21364, 26.7%) hold an annotated
  start on either tag within [−6,+4) s. So the test asks whether
  same-event pairing is unusual while the two records keep their
  relative timing, not whether settling follows codas more than
  unannotated time.

Reading: each failure has its own cause. E fails with equal dates
through March 19; without it, E is reached by 1 shift. D passes with
equal dates (8 of 436), but its +23.39 includes March 19's +50 (16.7 of
the 23.39 points). Without March 19, D is reached by 20 shifts (4.6%,
just under 5%). Pooled, D fails (33, 7.6%) through the bulk of March 31,
where D is +2.32. March 31 does not show specificity on its own. So the later-over-earlier direction holds on these records
with the 0.8 threshold, but joint settling is not shown to be specific
to the logged coda times. The small tail counts that do appear depend
on the two small dates and on how dates are weighted. The planned
Test 1 verdict is unchanged; it tested only the absolute pre-window
level.

## Post hoc checks after the maintainer's review

Run with [`joint_quiet_posthoc3.py`](joint_quiet_posthoc3.py). None of
it enters the planned verdict. The maintainer, @DenisSergeevitch, found
that checks (d) and (k) compared each external coda only with external
codas on other tags.
They missed codas that another tag logged as its own wearer's. For
example, row 2315 on 090b is wearer row 2030 on 090a: every interval
agrees within 0.1 ms, and the two tag clocks differ by 1,449.8 s there.

Rule here: a coda is logged on another tag when a coda on a different
tag of the same date, wearer or external, has the same number of clicks
and every interval within 2 ms. As in (d) and (k), there is no time
condition. Every tag of the date counts, including 078a, which has no
pitch trace here. Windows are scored with the (d) code.

- (l) Of the 475 Test 2 candidates, 164 match a coda on another tag:
  157 match only wearer rows, 3 only external codas and 4 both. Of the
  245 taken, 80 match. For 159 of the 164, a match lies within 0.1 s of
  the median clock offset of that tag pair over all cross-tag matches
  (for 090a–090b, 1,449.71 s over 179 matches). The other 5 are
  four-interval codas whose matches lie seconds to hours off that
  offset, probably by chance.
- (m) (d) rerun. The script first reproduces (d) (asserted: 226
  removed, 237 scored, +4.52 points). 75 of those 237 match a wearer row
  on another tag (36 of the 133 on 2015-03-31). Excluding all 164
  matched candidates leaves 311; 175 are taken at ≥ 8 s spacing, 4
  abstain and 171 are scored. The result is 37.9% vs 33.4% (+4.5
  points). Per-date gains are +4.7, −1.2, +5.3 and +9.3 (n 12, 17, 102
  and 40). Excluding only the 159 matches near the clock offset gives
  173 scored and +4.9 points. So codas logged on one tag only show no
  detected gain.
- (n) Descriptive. On 2015-03-31, codas logged on one tag only gain +5.3
  points (102 codas) and each tag alone at the joint cues gains +8.2
  (check (c), 80 tag-cues). The 164 candidates also logged on another
  tag, scored the same way (95 taken, 94 scored), gain +17.8 points on
  that date (46 codas, 54.3% vs 36.5%) and +0.1 with equal dates. Three
  of them fall on 2015-03-19, where they gain −27.6; without that date
  the other three give +4.5, +17.8 and +5.6, mean +9.3. This is a
  different group from the joint cues: 161 of the 164 match a wearer row
  on the other tag, so they are mostly the other tagged whale's own
  codas, and #1112's selector removes exactly such codas from the joint
  cues. So +17.8 says nothing about third-party codas heard on two tags.
  Four pairs among the 164 also match each other. One pair, rows 2284
  (090a) and 2579 (090b), lies 0.07 s from the clock offset: one
  external coda logged on both tags, which the merged selector dropped
  because 2579 also matches 2228. (n) scores it once on each tag. The
  other three pairs (2228–2579, 2613–2769, 2614–2820) lie 1 to 6 hours
  off the offset, so they are chance matches. Both effects are
  negligible here. The earlier comparison of (c) with (d) mixed the two
  groups. These records do not settle whether codas logged on two tags
  differ.

## Units and what this cannot exclude

- Unit is the cue; 30 of 36 scored cues come from one date,
  2015-03-31 (CSV rows 2043–2285, 5,152–33,734 s of tag time, six time
  clusters; *"one bout" corrected after the second review*). Control
  shift pools overlap within a cluster. The Monte Carlo resamples
  controls with cues held fixed, so it treats cues as independent and
  understates uncertainty. Only three dates contribute, one with a
  single cue.
- Matching is on the absolute pre level only. It does not match a local
  baseline (check (j); the third-party reflected check above covers part
  of this), pitch trend, stroke phase, dive phase or the
  wearer's own clicking.
- Whether codas heard on both tags differ from codas heard on one is
  untested at this sample size (see checks (c) and (n)). A pattern
  match without a time condition can also pair codas by chance (5 of
  the 164 in check (l) lie off the clock offset).
- Matched shifts step by 1 s over 2 s windows, so a cue's 5+ matches
  can come from one or two control episodes. Control windows may also
  fall on other cues or wearer codas in the dense clusters; nothing excludes
  them.
- The script was committed together with the results, so the commit
  history does not show it was fixed before scoring. The plan was.
  The same holds for `joint_quiet_thirdparty.py`, added after the PR was
  opened, and for the plan in its docstring, and for
  `joint_quiet_posthoc3.py`, added after the maintainer's review.
- Abstention removed the cues with the most extreme pre levels under
  the planned factor; the post hoc 1.5 run shows the verdict does not
  depend on that.

## Closest open PRs (correction to the plan, after the second review)

The plan's list (frozen, left as written) missed three open PRs, and
its "no open PR … tests pitch variation after a coda" is too strong.
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
(@lazarevtill) found that a tagged whale's movement stood out before a
companion's call at least as clearly as after it: the same pre-window
rival, on rotation rather than pitch.
[#171](https://github.com/DenisSergeevitch/whales2human/pull/171) and
[#106](https://github.com/DenisSergeevitch/whales2human/pull/106)
(@siriusfreak, drafts) found no more stroking after other whales'
calls than at matched moments. Their stroking is read from band-passed
dorso-ventral acceleration, a movement closely tied to the pitch
oscillation of each stroke. This recheck differs in its cue (codas
logged on two tags at once), its outcome (a drop in pitch variation on
both tags) and its question (whether #1112's gain survives a
pre-level-matched null).

## Commands

From the repository root, with inputs verified by SHA-256 in the script
(S19A retagged CSV `17b37605…`, S06 v2 prh10 for 119a/b, 078b/c,
090a/b, 091a/b):

```sh
python3 -I experiments/joint_quiet_recheck.py "$D/retagged.csv" "$D/S06"
python3 -I experiments/joint_quiet_recheck.py "$D/retagged.csv" "$D/S06" 1.5
python3 -I experiments/joint_quiet_posthoc.py "$D/retagged.csv" "$D/S06"
python3 -I experiments/joint_quiet_posthoc2.py "$D/retagged.csv" "$D/S06"
python3 -I experiments/joint_quiet_posthoc3.py "$D/retagged.csv" "$D/S06"
```

The third command (post hoc, after review) prints checks (a)–(d). The
fourth (post hoc, after the second review) prints checks (e)–(k). The
fifth (post hoc, after the maintainer's review) prints checks (l)–(n);
its output is in
[joint-quiet-posthoc3-output.txt](joint-quiet-posthoc3-output.txt).

The first prints the Test 1 and Test 2 numbers above; the second is the
post hoc factor-1.5 sensitivity. Random seed 20261222. Python 3,
numpy, scipy. No manual decisions.

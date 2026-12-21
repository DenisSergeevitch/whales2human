# When the louder tag changes, does the earlier tag change with it?

[T02](../theories/current/shared-rhythm.md) · @khakhulin with OpenAI Codex
· 20 December 2026 · exploratory, one date

To test a response we first need a way to separate the caller from the
recipient. A closer direct path should usually be shorter and stronger.
I predict that a relative rise in level at tag a across two series goes
with a relative advance in arrival at a. This is a within-recording
measurement test available after matching both complete series. It
cannot assign animals by itself. No forecast of a subsequent turn, no
training set and no fresh validation date.

I read [#202](../theories/failed/sensor-shape.md), which removed level
to compare spectral shapes, [#215](../theories/failed/spectral-change.md),
the tag clock work in [#297](https://github.com/DenisSergeevitch/whales2human/pull/297)
and [#293](https://github.com/DenisSergeevitch/whales2human/pull/293).
I saw counts, clipping and timing examples. In [#383](https://github.com/DenisSergeevitch/whales2human/pull/383)
I measured click order and peak relative to background in one eligible
May pair, including an ineffective shifted-window check. I have not
scored changes of level ratio against changes of delay. One fixed
recorder gain and clock offset cancel within a pair. Changing gain,
directional emission, clipping, multipath, clock drift, marks tracking
a dominant late pulse and motion of a single caller could defeat or
imitate the prediction. Loudness may itself inform the credits.

## Keep the pair list fixed

Use Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings) on 20 May
2018, all 14 [#202 files](sensor-shape.sha256). Use its unmodified
one-to-one timing links (22 expected) and ten disjoint label-blind
pairs in two clip pairs. Match full corresponding gaps at 2 ms with
at least four marks and a leave-one-out 15 ms start-offset check
within clips with at least four links. Pair links greedily by proximity
on tag a as in #202, then call the earlier on a X and the later Y.
No swapping in alternatives after exclusions. Unit is one pair of
series recorded twice. Report each pair and leave each window out.
Never count clicks or tags as independent dates.

## Score

- First three positions. Require all four views free of another
  series' mark within 5 ms and peak ≥3 times background. Use the #202
  peak, maximum absolute deviation from the local mean within ±2 ms
  of a mark, and standard deviation 20–5 ms before. Require ≥2 common
  positions. Flag near-full scale (absolute sample ≥0.999 in 3.5 ms
  around peak). Keep clipped observations in the first score.
- At each position form L = 20 log10(peak a / peak b) and
  D = marked time b minus marked time a in ms. Compare the medians
  across usable positions of L(Y) − L(X) and D(Y) − D(X). Predict
  the sign of the latter from the former. A positive change means a
  gains relative to b. Neither tag has to cross absolute equality.
  Compare with the opposite prediction. Count zero margins separately.
- A vote needs an absolute level change >3 dB and an absolute delay
  change >1 ms plus 0.2 ms per second of separation. Use the maximum
  elapsed separation across retained positions and tags. This allows
  0.25 ms per mark and 100 ppm on each clock, both assumptions.
  Report the unguarded signs too. Fewer than five votes or only one
  window is inconclusive. Otherwise require ≥75% agreement, a strict
  majority in each window and a higher net score (right minus wrong)
  than the median of the rotations below. Retire this rule if any
  criterion fails. A pass remains exploratory and requires replication.

## Try to break it

1. Rotate the ordered series of two-tag level observations by every
   nonzero step within each window, with its signal and collision flags.
   Keep the pairs, marked times and delay differences in place. Take
   all combinations across windows. Reapply the guards. Report
   abstentions and the number reaching the observed net score.
   This destroys correspondence while keeping local level patterns.
2. Recalculate after removing clipped indices, requiring peak ≥5 and
   every matched gap within 1 ms as in #202. Separately allow 1 ms
   per mark instead of 0.25. Replace marks with local peak times,
   replace peaks with centered RMS within ±2 ms, and shift signal
   windows +30 ms against the original timing. Change one feature
   at a time. Do not retune any guard.
3. Separately take the four disjoint opposite-credit pairs from #202.
   Orient X as credited to b and Y as credited to a. Report whether
   both differences are positive, which pass the guards and whether
   signs survive clipping checks. This reuses some primary cases.
   No identity reference, hearing or behavior is independently verified.
4. Recalculate decisive differences independently from the original
   waveforms and worksheets. Document failure cases and all versions.
   If level and delay disagree, prioritize first-path localization on
   independent hydrophones before using either for assigning responses.

## After the first score, before examining any other pairings

At `0e68b4d` all ten blind pairs had signal. Seven agreed in sign,
zero cleared both guards. There were 0/6 votes after the stricter
screen too. The primary comparison is inconclusive. In the four
opposing-credit pairs, the level changes all had the expected sign
and exceeded 21 dB. Only three delay signs agreed. No credit pair
cleared both margins. Keep all results and no new prediction.

Was zero support a consequence of greedy pairing? Bound the coverage
of *any* disjoint design on the same 22 links without changing either
margin. Evaluate every unordered pair in each window, keep only pairs
passing both guards, then count the maximum number simultaneously
possible without reusing a link. Report the entire range of agreement
counts among maximum matchings, separately also under the strict
screen. Apply the same calculation to opposite-credit candidates.
These are retrospective bounds with the answers visible, never
replacements for the planned test. Show how many original pairs
pass level alone or timing alone, and how the time budget separates
the 1 ms allowance from the interval-dependent drift allowance.

## After the support bound

At the planned margins no pair passes even among all 114 combinations
(36 and 78). No level–delay prediction can be assessed at this
precision. For future acquisition, invert the same time-error formula
to ask what independently certified clock accuracy would be necessary
for five disjoint comparisons across both windows. Hold the 3 dB and
0.25 ms requirements fixed. Compute the largest possible minimum
tolerable per-clock rate error across the five, or show even exact
rates would be insufficient. This is an optimistic design bound using
hindsight. Score no agreements at these alternative precisions. Keep
the original decision.

## Review addition after the primary and strict results

[Review 6432872552](https://github.com/DenisSergeevitch/whales2human/pull/389#pullrequestreview-6432872552)
asks for clipping in isolation. Exclude a position if any of its
four waveforms crosses the original near-full-scale boundary. Keep
the original pairs, 2 ms matching tolerance, threefold peak threshold,
two-position minimum and both decision margins. Count supported pairs
and windows separately from eligible votes and windows with votes.
The original strict screen changed three criteria at once. Retain it
and the primary score. This addition tests measurement support only.

The clipping-only screen left seven supported pairs from two windows
and one vote in a15/b19, just 0.039 ms beyond its timing allowance.
Check that example directly and, as for the two earlier screens,
enumerate every within-window pairing to bound disjoint support after
dropping clipped positions alone. Keep the five-pair floor and do
not use the new screen to choose a rule or recalibrate clocks.

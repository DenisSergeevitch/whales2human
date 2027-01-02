# Can a search rhythm be recognized on a different whale's tag?

T-2648 · @ivanbaluta · 29 December 2026. Exploratory. Frozen before
matching the late test sets or scoring the transfer.

## The distinction

On these Dominica recordings [T-2470](../../theories/failed/click-motion.md)
chose the listing tag 55.46% of the time with a signed pattern from
other dates, falling to 46.36% on 078. [T-2648](../../discoveries/click-imprint.md)
also swapped patterns between two mounts. [#4268](../matched-search-rhythm/plan.md)
exchanged rhythms matched in thirds. With separate within-mount
fits on four dates, [#4269](https://github.com/DenisSergeevitch/whales2human/pull/4269)
got 64.83% on the rhythm choice and 67.91% on tag choice.
All those results, the identities and the parent block counts
were known. The 078b tag had no early calibration blocks.

If click timing leaves a common pattern across mount orientations,
a pattern learned only on **other named wearers and dates** should
prefer the listed rhythm over a pace-matched substitute and favor
the listing tag over its companion. If consistency of the trace
alone suffices, a score with no training may do as well. This is
offline after the complete trains and sensor windows, including
controls. No prediction of behavior, hearing or who emitted the
clicks. A list can contain clicks from another animal.

## Hold out wearers and dates together

Keep the [T-2648 inputs](../click-imprint/README.md#inputs-and-commands)
outside git. Verify original pins via [order.py](../click-imprint/order.py)
and the [sensor manifest](../behaviour-labels/inputs.sha256).
Dominica Sperm Whale Project, Tiago A. Marques and recording teams,
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt at f35af43 (sorted unique sss), Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture) 10 Hz prh10 A and
fs, and @yesetsissenov [S1821W](../../SOURCES.md#s1821w-wear-estimates)
native wear bounds. Use the original axes. Sensor sample zero is
at tag second zero. No raw material in the submission.

Check Assayag, Gero, Paradise and Diamant's
[S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2,
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Join swYY_DDDx to Tag swDDDx. Require a single Name other than
UNID and exactly one distinct IDN after discarding 0 and 9999 per
used tag. Require the IDs below, no shared names, IDs or deployment
dates across sets. Use no call times from S19A. Names indicate
wearers, not verified click sources. Hold all views of each date
together. No chronological or new-encounter claim.

| Training date | Tag, ID, inclusive wear seconds | Early blocks |
| --- | --- | ---: |
| 2014-04-16 | 106a 5720 9925-30598, 106b 5719 0-32117 | 232, 156 |
| 2014-04-24 | 114a 5979 3050-27988, 114b 5987 0-23339 | 160, 251 |
| 2015-04-10 | 100a 5981 0-20510, 100b 5979 0-33917 | 122, 189 |
| 2016-04-24 | 115b 5712 0-2908 | 31 |
| 2016-05-12 | 133a 5987 0-22222 | 237 |

| Test date | First and second tag, ID, wear | Add to second (s) | Early / late by list |
| --- | --- | ---: | --- |
| 2014-04-29 | 119a 6052 697-33363, 119b 5759 0-31572 | 1870.17 | 249,116 / 303,272 |
| 2015-03-19 | 078a 5151 0-35538, 078b 5133 642-18930 | 1224.22 | 31,0 / 173,211 |
| 2015-03-31 | 090a 5560 0-36851, 090b 5151 0-32423 | 1449.72 | 148,202 / 203,209 |
| 2015-04-01 | 091a 5759 0-31504, 091b 5726 5373-29500 | 2011.47 | 148,152 / 192,203 |

From #4268 remove 085a and 097a (test wearers 5151 and 5759),
103a (unidentified) and 134a (12.5 Hz and a click-list alias).
Drop the whole 061 date because 061c lacks an S19A identity and
[photographs](../../theories/current/tag-names.md) suggest overlap
with 115b. Use only the designated pairs on other test dates.
The [known faults](../../tools/known-faults.md) include potentially
mirrored axes on 106b, 114b and 119b, a time step on 091a and uneven
detection coverage including 119b. No inference from missing clicks.

## Frozen windows

- Cut each list at gaps outside [0.25, 1.5] s. Take disjoint
  consecutive blocks of 48 from the beginning of each run. Drop
  tails. Use only blocks within native wear trimmed by 48 s per end.
  For training follow [#4268](../matched-search-rhythm/plan.md).
  Keep blocks ending strictly before native wear midpoint minus 60 s.
- For the test use [#4269's paired windows](https://github.com/ivanbaluta/whales2human/blob/9e17b272f5a83a44606208676c35490f8f4a38ac/experiments/paired-rhythm/plan.md).
  Use first-clock seconds and require both wear windows. For the
  second sensor undo the offset. On 091a exclude any block padded
  by 18 s touching [6432, 6443.23] and subtract 11.23 s after the
  step for its sensor. Take H at the midpoint of the intersection
  of untrimmed wear spans on the first clock, extending 091a's end
  by 11.23 s. Test only blocks starting strictly after H + 60 s.
  Earlier blocks ending strictly before H - 60 s supply a separate
  local benchmark only.
- Remove blocks touching a shared stretch plus 60 s per end. Use
  [bouts](../click-maker/click_maker.py) on the full adjusted lists.
  For five marks with second start minus first in [-3, 3) s, require
  all four first gaps >0.2 s and corresponding gaps differing by
  <0.002 s. Sort distinct (first time, delay) for all five marks.
  Append to the most recently created chain ending within 60 s
  with delay change <0.02 s or start another. Keep chains of at
  least 12 tuples. Expect 1, 0, 3, 3 chains in test table order.
  Abort on pin, identity, coverage table, chain, or sensor errors.
- Within each late test list use [#4268's matcher](../matched-search-rhythm/run.py).
  In order take the unused later partner starting at least 36 s
  after the current end, with larger/smaller duration <=1.05 overall
  and <=1.10 on each section (zero-based anchors 0,16,32,47).
  Minimize the worst section ratio, earlier on ties. No reuse.
  Exchange in both directions, linearly mapping the interior donor
  marks to each receiving section and fixing the four anchors.
  Drop unmatched blocks. Require 20 pairs per test list, else
  inconclusive. Never use sensor values to choose a pair.

## One fixed pattern

Use [score.py](../click-imprint/score.py) on each sensor. Second
difference the three axes. At each click linearly interpolate
the centered differences at 10t and two samples either side
(five rows by three axes). Normalize the whole 15-vector to unit
length, leaving zeros alone. Average the 48 vectors to obtain V,
reshaped to five by three. Repeat with every time shifted together
by -17 and +17 seconds. Reject nonfinite or out-of-bounds samples.

- Primary feature G is the upper triangle including the diagonal
  of V times its transpose, in row order. This retains the relation
  between times under a fixed rotation or reflection of the axes.
  Compare signed V flattened in row order. For each feature and
  training deployment form one listed minus mean shifted feature
  vector per early block. Solve the population covariance plus
  0.1 times its mean diagonal times identity against the mean
  contrast. Normalize each resulting coefficient vector to unit
  Euclidean length. Average deployments equally within wearer,
  then wearers equally. Freeze both templates. No test centering,
  sign choice or fit. Score by dot product. The training-free
  comparator uses sum of squares of V (trace of the Gram matrix).
- Benchmark on 119, 090 and 091 only. Fit the original signed V
  template separately to early blocks on each target tag. Keep
  [T-2648's normalization](../click-imprint/score.py) to unit
  variance under the regularized covariance. Both tags need 20
  early blocks. No local tag comparison on 078. Compare the fixed
  and local scores on exactly those three dates separately.

## Decisions

For each exchange direction choose the higher score on the listing
sensor between listed and substitute (rhythm). Separately choose
the higher scoring sensor for the listed schedule alone (tag).
Count ties as half. Repeat at each shift. Average directions within
pair, pairs within listing tag, listing tags within wearer and the
six test wearers equally. Report per tag, pooled hits and misses,
the first miss in list order, unshifted accuracy and lift over the
mean of both shifts. Use binary64 before rounding.

For each task separately require G accuracy >=55% and lift >=5
percentage points overall and after dropping each test wearer
(all its listing scores). Also require positive lift on each date
(average its two lists) and after refitting without each training
wearer separately. To claim **training adds value**, require a
pass and at least two points over the untrained score overall,
keeping a strict lead under every test wearer omission. Report
signed V regardless of outcome. Repeat with dates equally weighted,
grouping 090 and 091 together as one further sensitivity. Report
078 separately. These overlapping groups do not yield independent
trials or a population estimate.

Before scoring check invariance to rotation and reflection and
verify no test identity enters fitting. Independently rebuild the
split, counts and main scores. A miss leaves shared movement,
tag vibration, processing, list construction and orientation as
rivals. A pass still requires independent caller labels on new
recordings. Python 3.12, NumPy 2.2.6, SciPy 1.15.3, one BLAS thread.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/rhythm-transfer/test_method.py &&
python -I experiments/rhythm-transfer/transfer.py "$D"
```

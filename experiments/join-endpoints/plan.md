# Can the two starts predict which ending goes with which start?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory source audit for
[T-2357](../../theories/failed/answering-alone.md) and the
[joining guide](../../theories/current/joining-summary.md#next-test).

Closest is [#2895](../../theories/failed/blind-gap-tracks.md) on the same
2 March 2015 sw061b recording as [#2887](../near-start-bound/README.md).
If close openings reflect mistaken splits more often, stereo separation
at the two openings should less often persist at their own two endings
than at more widely spaced openings, but a delayed path with both
ends missing can pass even when no second source exists.

[Previously seen](../../theories/current/second-voice.md) are the published
116 near pairs, 17 covered on stereo, 16 passing the median test, earlier
splits, [#914](../../theories/current/stereo-caller-label.md) and its
[copy check](../stereo-path-veto/README.md). [#4249](https://github.com/DenisSergeevitch/whales2human/pull/4249)
asks about second clicks. Here the last click is the withheld assignment.
Neither a true two-whale fraction nor direct arrival at a listener is
identified. This tests a prerequisite for the forecast, with two anonymous
putative callers on one tag. No claim about orientation, wearer, response,
motion or absence. An assigned ending is available only after both calls.
No listener outcome or held-out date will be read.

## Frozen panel

Use the [WhAM clips](../../SOURCES.md#s07-wham-clips) of Paradise et al.,
DSWP, CC BY 4.0, a2e5d6dd02fc60343e1288c33314e14e8b7aa5be.
Use only stereo 120 kHz, IDs 1204–1422 except 1390, per
[#748](../../theories/current/caller-audio.md) and [#1011](../s07-join-audit/README.md).
Keep all views, including S01/S19A/S06, in one spent encounter.
Do not use S19A labels or annotations, especially the restarted numbers,
loudness, missing surface rows or shared marks. This is a separate
audio panel without the T-2357 role, bout or rhythm screens. No learning.
I inspected public peak examples and counted coverage before planning.
No new audio scores seen. No independent date, no population power.

Pin the following files from 26b15a6d48 by SHA-256.
Use [#2878 peaks](../masked-neighbors/detections.csv)
`c45c01f69072d52ff8a223f591203f8123b7ff0d121f9dcf4b00e55be76c3ee5`
for support only and [#3324 manifest](../coda-in-progress/inputs.tsv)
`c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0`
for audio byte counts and hashes. For every unordered pair i < j,
round dswp peaks to nearest sample (ties even), count all i minus j
differences with absolute value <60000. Keep exactly one offset with
at least four votes. This gave 19 near (<18000 samples absolute) and
25 far (remaining), no shared clips. For a small audit take the first
ten in each band sorted by SHA-256 of ASCII i/j (decimal IDs, slash).
Require exact equality across the full common stereo PCM at that
offset. Count failures as unresolved, no replacement. Align once at
the sample clock, no drift fit. This checks only common sound.
A crop's nominal first and last marks are at sample 60000 and length
minus 60000 (zero based). If any of the four marks lie within 6 ms
inclusive of another, abstain to avoid using one peak twice.

## Blind measurement and challenge

Before grouping, for each clip independently cut both marks, no ID,
partner, role, gap or beat in the estimator. Subtract each channel's
mean over [−12,+12) ms. Use the first maximum summed absolute amplitude
in ±2 ms. Also use the earliest local maximum (above left and at least
right) reaching half this maximum there. For each pick reject an absolute
raw value ≥0.999 full scale within the 120 samples [−60,60) around it
([flat tops](../../tools/known-faults.csv)) or either channel's maximum
absolute centered value there below ten times its median absolute
centered value over the 24 ms. Use both unfiltered, Hann-tapered
120-sample channels. Normalize by their Euclidean lengths. Cross correlate
left[t] with right[t+k], zero outside, k = −5 through 5, first maximum.
Reject boundary or correlation <0.70. Refine by the vertex of the
parabola through the maximum and its two neighbors. This adapts
[#3324](../coda-in-progress/sound-plan.md) to short raw cuts, no filter
delay. Treat differences as empirical direction proxies only.

Predict the ending with the higher delay belongs to the opening with
the higher delay. Require both picks at both edges to give the same
signed ordering, all four between-clip differences strictly over 4 µs
in magnitude (#914). Count the reverse assignment by swapping endings.
For each pick veto a linked waveform if either opening pair or ending
pair gives absolute normalized correlation ≥0.90 at any integer lag
−12 through 12 on left channels (same taper and zero extension).
This deliberately stringent copy test allows a polarity flip. Also
report vetoes requiring both edge pairs, plus raw support before veto.
Abstain on any unusable mark. Report every case, near minus far per
ten, worst assignments of unresolved cases, leave-one-pair ranges.
Call a descriptive deficit only for at least three fewer near successes
(30 points, beyond a single loss on either side), remaining negative
after each deletion. Require at least six readable pairs per band and
more supported original than swapped assignments in each. Otherwise
inconclusive. No independent inference after dropping the date.

For each pair with all eight usable measurements build one known
single-source control at the cut level. Make a train of four normalized
left pulses in order i-start, j-start, j-end, i-end (ordinal positions
0, 100, 200, 300 ms). Give each identical left and right channels.
Reflect the train 50 ms later with inverted polarity and right delayed
by two samples, zero fill, renormalize. Compare direct endpoints with
reflected endpoints, then with just the two internal reflections
(outer copies missing). Apply both pick versions and the same rule.
These are idealized separated cuts, no re-detection. Record false
splits before and after the veto, also when the reflected right delay
is zero. Even one surviving false split rules out interpreting the
statistic as a count of verified animals. No estimated natural rate.
Recompute the winning lags and ordering by an independent score
and check PCM offsets against displaced copies at ±12 samples.

Replay from root with Python 3.11+ and a private directory of WAVs.
Run `python3 -I experiments/join-endpoints/audit.py --list` for the
required files and `python3 -I experiments/join-endpoints/audit.py DIR`
for the score and checks. Keep sound and peak tables out of the diff.

### Implementation notes before scoring, 28 December

The list command selected 40 distinct files. On each centered 24 ms
window the earliest local peak must reach half the strongest summed
absolute amplitude. Use PCM16 divided by 32768 for clipping. If two
adjacent correlation maxima tie use the earlier tick. The zero-lag
planted channels may have a zero slope and yield exactly zero delay.
Require no veto on either pick, using the original pairing for both
the primary comparison and its swapped-order reference (swapping the
two ending waveforms leaves their absolute maximum unchanged).
Only a fully measured quartet counts as readable, including a veto.
Use all twenty denominators. In worst completions keep passed and
reverse-passed orderings fixed and let all others range from zero to
one. These are bounds on the ordering score, never on caller identity.
Report one deletion at a time from the corresponding denominator.
For an independent lag check minimize squared distance of unit vectors
with zeros on both sides and count the same orderings independently.

### After the first score, 28 December

[First output](first.txt) gives 8/10 vs 3/10, zero swapped passes,
15/18 false splits on partial reflections. A further rival follows
from the [ordering of crops](../../theories/current/caller-audio.md)
by local role within a recording. A clip with lower number may tend
to have a particular direction in many pairs. Within each band keep
the nine readable pairs in the frozen hash order, including vetoes
and uncertain delays. Rotate whole ending pairs by 1 through 8 slots,
lower clip number to lower, retaining original opening and ending cuts
and vetoes. No new peak picking, timing tests or proximity exclusions
on the synthetic combinations. Report clean passes and clean reversals
per rotation and exact mean by counting all 72 off-diagonal combinations
in a second order. If even one wrong rotation ties or beats the real
count, withhold any interpretation as specific to these pairs. These
are deliberate mismatches on a spent date, not exchangeable trials.

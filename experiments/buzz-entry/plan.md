# Does the other tag help before the first buzz?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

Closest is [#3917](https://github.com/DenisSergeevitch/whales2human/pull/3917)
on all seven of the same Norwegian pairs as [T-1286](../buzz-side/plan.md).
If the direct update's lead is about entry into feeding, it should help
before B has any marked start on this descent, with both dive clocks
available and a start in the intervening minute counted against entry in
the target. A shared descent and recurrent chases predict no such need
for A's latest mark. An annotation is a proxy for a possible attempt.
The first buzz need not be the beginning of a hunt.

I have read the [guide](../../theories/current/listener-summary.md),
[repairs](../../theories/current/buzz-key.md), [clock replay](../buzz-side/clock.md),
[#4018](https://github.com/DenisSergeevitch/whales2human/pull/4018),
the reported .004854 nats saved by D over H and the adaptive check on
#3917. [T-1691](../../theories/failed/buzz-recipient-gate.md) uses recent
activity and [T-1230](../../theories/current/buzz-history.md) running
weights. Neither identifies the first mark since a shallow boundary.
No entry counts or scores examined. No reserved data or new split.

## Reconstruct the lead

Use the [two originals and download links](../buzz-side/README.md)
with SHA-256 checked by [T-368](../buzz-direction/score.py).
Train on [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
199a/b July 18–19 2005, 182a/b July 1–2 and 186a/b July 5–6 2017.
Evaluate [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
241a/b Aug 29–30, 244a/245a Sep 1–3, 255b/c Sep 12–13, 259a/b Sep
16–17 2019. UTC. Keep both directions, midnight, all other views and
reannotations together. No other tags (including failed pressure 255d)
or partial dates. Same [field assignments](../buzz-side/plan.md#recording-split-and-clock).
Use Start_UTC and datetime directly, no attachment-time alignment or
offset. Require regular 60 s rows on the 0.1 s grid. Use Session Baseline
and fitBool_baseline true, respectively. Neither ensures no prior sonar.
Do not use model states, headings or predator fields.

Mark = nBUZZ capped at one or BUZZ_pres. Set the 257 zero positions with
positive add_starts_per_row in [T-3375](../buzz-key/reference.csv) to one
(1-based table positions inclusive, SHA-256
e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61).
Use original flags elsewhere. No new read of S2648R. Also score after
[T-2964](../buzz-marks/plots.py) exclusion, removing from baseline every
244a or 255b run bounded by depth_first <15 m or file ends with at least
five repaired minutes. This retrospective screen only tests sensitivity.

Copy [T-1286](../buzz-side/score.py). Match each left row k to nearest
right within 30 s, ties earlier, never reuse. Each side uses its own k.
At the later start of k−1 issue both forecasts for the 60 s starting k.
Require complete baseline k−6 through k−2 with finite first depths,
strokes (fl_rate or fluken) and marks. At k−1 take only first depth,
finite and ≥20 m on both. For scoring require both k−1 and k baseline
and both k marks known. Keep neither and both. Never select by A outcome.
No mark means no listed start, even with ongoing clicks.

Stack both recipients B, other tag A. Fit ridge logistic models by
unit-weight summed natural log loss with training population z scores
(SD <1e−10 becomes 1), unpenalized intercept and 5 times sum of squared
slopes. Newton from zero, stop when largest absolute step <1e−10 within
50 steps or abort. H predicts B's mark at k from B boundary depth, its
change over one and five steps, latest and mean completed stroke count,
latest two completed flags and five-flag sum. C inputs append A's same
depth and stroke terms, k−6…k−3 mark sum, k−3 mark, absolute depth gap
and signed B minus A boundary lag in seconds. Fit q for A's k−2 flag X
on C inputs. D = H logit + ln(1.5)(X−q). Report H minus D loss within
each pair then equal pairs. Stop on failure to reproduce 1,121 windows,
1,052 positive recipients and .004854 saving within .000002.

## Separate firsts from repeats

For each tag walk back from k−1 to the last depth_first <20 m (parent
deep threshold). Require finite depths throughout and a shallow row.
Age = completed minutes since the first ≥20 m row after it (zero at
that row). Require B marks and baseline from the shallow row inclusive
through k−2, including the crossing interval. Otherwise classify B as
unknown. Among known histories separate no mark yet, last mark at
k−2, and older mark. Report counts and additive contributions to the
original H minus D using full pair denominators. In the no-mark group
count target positives preceded by a gap mark separately. The split
measures recency, not a physiological refractory period.

**Entry forecast.** Use B with no mark yet and known ages on both sides.
At scoring require B's k−1 flag and finite k depth. Define success as
B marked in k with k−1 unmarked and k still ≥20 m. A gap start or
resurfacing by k counts as failure even if k has a mark. Never put
these future fields into the forecast. This predicts a first positive
minute of this depth run, not the first click after a measured arrival.

Refit on the corresponding training risk set. Compare own H inputs
plus log(1+B age) with a shared model adding A's three depth and two
stroke terms, sum of A marks k−6…k−4, absolute depth gap, signed lag,
log(1+A age) and absolute age difference in minutes. Preserve both A
marks k−3 and k−2 for equal treatment. Compare two fixed additions
to the shared logit, each ln(1.5) times flag minus its probability
fitted on shared inputs. Use k−2 as cue and k−3 as a stale cue control.
This control keeps a real past mark, with possible shared activity.
Also report losses separately with crossing times within 60 seconds
(the bin resolution) and farther apart, using actual timestamps.

Require positive training events and non-events, each evaluation pair
with both outcomes and both X values, else inconclusive for prediction.
Require latest to save ≥.002 nats per eligible B against own and shared
(equal pairs, #3917 scale), beat stale on average and beat shared
on ≥3 pairs or retire. For a lead require strictly positive mean gain
over shared after every pair omission, after dropping damaged dives
and shifting all right clocks ±15 s (rematch evaluation only, fixed
fits), else inconclusive. Report ranges by omission, changed keys and
misses at p≥.5, with a worst loss example. Four reused pairs cannot
yield even a one-sided sign probability below 1/16. This audit can
locate the earlier gain and check support, never exclude a response.

Reproduce with python -I experiments/buzz-entry/score.py D using the
external input directory D. Recount keys, events and score separately.
Check that changing all marks from k−1 including the cutoff leaves
features and issue eligibility unchanged. No waveform or pulse data:
echoes, masking, direct paths, timing drift, annotation delay and
continuous attachment cannot be verified. Only 241 has good evidence
of proximity. No hearing or causal claim. To test transfer obtain
new close pairs with continuous sound, pressure, prey and bounded
arrival times before the first pursuit.

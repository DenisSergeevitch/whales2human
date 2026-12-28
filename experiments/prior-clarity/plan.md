# Does an earlier coda tell which tag will get a clearer recording?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement
audit for [T02](../../theories/current/shared-rhythm.md).

Closest is [Two listeners](../../theories/current/two-listeners.md)
(#1063), whose four retained Dominica dates we reuse. If local masking
persists, a steady pulse spacing on the preceding external coda should
predict both lower background **before** the next one and greater
click-to-background contrast on it, and the favored tag must sometimes
switch within a pair of excerpts to distinguish this from fixed sensitivity.

We know #1063's 111/92/73 windows, three later marks and one supported
one, all without paired noise labels. We saw the header and published
summaries, including [#685](../../theories/failed/ipi-clarity.md)'s failed
single-tag direction forecast, [#748](../../theories/current/audio-ipi.md)'s
pulse errors and [#3441](https://github.com/DenisSergeevitch/whales2human/pull/3441)
(replaces #2285, different recordings, louder marks recovered more often).
No new audio comparisons or pulse counts yet. The [request log](https://github.com/DenisSergeevitch/whales2human/issues/1062)
did not supply the missing paired sound. No reservation, fit or new date.

## Test the measurement first

Use the [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV and only
needed [S07](../../SOURCES.md#s07-wham-clips) WAVs from revision
a2e5d6dd02fc60343e1288c33314e14e8b7aa5be, hashes in
[the manifest](../stereo-caller-label.sha256). Reuse 2 March 2015,
sw061b, both channels of one tag. As in [#748](../audio_ipi.py), sort
CSV lines 2–219 (header 1) by first appearance of REC, numeric Whale,
then line. Pair in order to clips 1204–1422 skipping 1390. Stop on a
hash error, non-stereo, rate other than 120 kHz or length more than two
samples from (1 + Duration) seconds. Clip assignment is inferred.

Use external marks (Focal 0, Whale >1) with 5–40 clicks and positive
first n−1 intervals. Times are TsTo plus cumulative gaps in seconds.
Within REC order by onset then line. Take consecutive such marks, prior
end 0.2–30 s before current onset (the #1063 prior window). As in
#685 a span ≤0.09 ms across IPI1–3 on the **prior** mark means steady.
Missing, nonpositive or 65535 on any of three means abstain, no fallback.
Drop lines 52 and 129 as either mark (known lost clicks). For both marks
reject if any of their first three clicks lies within 2 ms inclusive of
any click in any other same-tag row (all available gaps up to 40).
This is a retrospective contamination check. Do not assign identity
from a pulse, a role number, amplitude or the next mark.

Measure each current WAV channel separately. Work on broadband sample
values, no filters or peak picking. Take mean squared deviation from
the window mean for each half-open 10 ms block. Background B is the
median of 16 such blocks tiling [−180,−20) ms before the first click.
S is the median of three blocks starting 2 ms before each of clicks
1–3 (clip start + 0.5 s + cumulative gaps rounded to nearest sample,
ties to even). Reject the pair on either channel for nonpositive B or S
or samples at either digital rail in any block. Use 10 log10(B) and
10 log10(S/B), in dB. S includes background. Constant linear gain cancels
in the ratio and in within-channel differences. Flow, direction, range,
other calls, missed direct paths, echoes and variable gain can remain.
This is a recorder test, not a threshold for whale hearing.

Within each REC with both prior classes, take median after steady minus
median after unsteady, then average REC differences equally. Require
lower B and at least +3 dB contrast (roughly double power ratio) on
both channels and after dropping each REC. Fewer than two mixed RECs
is inconclusive. Report each REC, counts and losses. Control for shared
conditions by moving the prior labels cyclically by every nonzero step
within each mixed REC in time order, averaging the resulting median
differences over shifts then RECs. Require both differences also beat
those means in the predicted direction. Rotations are descriptive,
not independent trials. No inference across dates. Check independently
from raw samples and counts. A failure retires this proxy here.

## Can this rule separate the two potential listeners?

Independently of calibration, audit opportunity on [#1063's original
selection](../two_listeners.py), all stored decimals. Group normalized
dates as in that program, bind every tag, S01, S06 and S82R copy together
([register](../../tools/encounter-register.md)). No acoustic transfer assumed.
Within each date and tag pair match external marks as above with equal
count and all corresponding gaps within 2 ms inclusive, unique both ways
over deployments. Veto either shape matching any 5–40 positive-gap wearer
(Focal 1, Whale 1) on either tag. In each REC pair require onset difference
within 100 ms of the median of these matches starting in the preceding
120 s on both tags and ending strictly before both local onsets. Drop if
a wearer mark in its REC ends at or after local onset and starts before
local end + 0.3 s. Keep April 29 2014, March 19 and 31 and April 1 2015
separate and also drop March 31 together with adjacent April 1.
April 10 2015 has no reference. No movement-clock join across the
[skipped seconds](../../tools/known-faults.md).

For each retained pair take each tag's immediately preceding external
mark as above, with the same timing, contamination and rating rules.
Require the two priors themselves to be a #1063 match from the 111
and their offset within 100 ms of the current pair. No earlier alignment
required for the prior. Count lost, tied and opposite ratings by date,
and REC pairs with both directions. Contrast with a fixed favored tag
per REC pair which can never reverse. Report supported endpoints before
and after this screen, and with reversal required, plus the same counts
if all priors are allowed regardless of shared clicks. Independently
rebuild the decisive counts. These are retrospective upper bounds,
since uniqueness and annotation use future data.

The intended decision at local end + 0.3 s favors the steady side for
the first wearer mark 0.3–3 s inclusive after its local end. For coverage
use #1063 support, a unique reciprocal same-count mark of ≥4 clicks,
all gaps within 2 ms and elapsed times from cue onset within 100 ms,
external on the opposite tag, within paired RECs. Abstain on ties,
competing assignments and absent coverage. One supported endpoint
before screening already precludes two different outcomes in a reversal.
Even granting perfect labels the best one-sided fair-sign probability
on one date is 1/2. With no independent caller, attachment, clock,
direct arrival, complete follow-up or paired level calibration, never
score behavior, count absences or award a Listener check. An eventual
test needs those measurements, both directions in new encounters and
higher first-starter accuracy than the same pair's calling histories,
prior movement and shared circumstances alone on held-out dates.

## 27 December 2026 · after the primary score

Both contrasts fell (−5.13 and −6.85 dB). Check a rival before
interpreting the difference. Repeat the same measurement and rotation
requiring equal (REC, Bout, Whale) for the prior and current rows,
grouping by that triple instead of REC. Do not skip intervening rows
or infer individual identity. Also check for overlap between current
measurement windows within sw061b by counting unordered pairs with
any intersecting half-open 10 ms blocks using tag-local TsTo and the
rounded block offsets. These checks do not change the primary verdict.

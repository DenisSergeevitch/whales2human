# T-1136 · Did a fourth click reach Jonah before she slowed down?

**No verified sequence.** The calf was rising fast enough for nine
of ten paired openings. She never halved her ascent rate for two
consecutive seconds in the four seconds after the fourth mark.
Only five had comparable earlier windows, with **zero slowdowns in
both sets of five**. The audio search could not identify direct
arrivals. This leaves the prediction inconclusive.

@SergeyRolich with OpenAI Codex · [#1136](https://github.com/DenisSergeevitch/whales2human/pull/1136)
· [T01](dive-intention.md) · [plan before scoring](https://github.com/SergeyRolich/whales2human/blob/db8df564f08f562e01f499f6495405e0b9bc84a8/experiments/calf-path-plan.md)
· [split and follow-up decisions](../../experiments/calf-path-plan.md)
· [replay](../../experiments/README.md#t-1136--calf-ascent)

## One pair, two stretches

The Dominica Sperm Whale Project tagged Jocasta (133a) and a
calf assigned to Jonah (133b) on May 12, 2016. We follow the
[field roster](../../SOURCES.md#s-t18-tag-wearers) and
[#238's profile alignment](../failed/young-depth.md). The
calf assignment uses the unique profile and date. The published
dives and [pressure records](../../SOURCES.md#s06-depth-and-posture)
support attachment in these windows. We restrict the calf to
file seconds 2430–16309 inside that alignment. The last forecast
ends by 16288. Both tags show ascent here. Neither profile alone
proves attachment or identifies a sound source.

This date is separate from #798, #906 and #912. Jocasta also
appears in the April 2014 records. The date was already scored
in [#238](../failed/young-depth.md) and [#332](calf-stay.md).
We knew both animals were already rising in nine five-click
matches. We tested **new slowing**, with no fit or holdout.

[S01](../../SOURCES.md#s01-dominica-dialogues) contains 52 adult
series (266 clicks) and 158 calf-tag series (911 clicks). One
calf-tag series lacked four marks. Use the [S19A](../../SOURCES.md#s19a-retagged-deployment)
clock correction of −7446.3355 s on A only, following
[#295](https://github.com/DenisSergeevitch/whales2human/pull/295).
Require B minus A onset rounding to −109 s and first three gaps
matching within 1 ms each. Ten pairs qualified, all unique,
adult wearer and calf-tag nonwearer in S01, adult focal and
calf-tag role 2 in S19A. The calf focal fields are blank. No
competing annotated pulse within 2 ms through click four.
Shifting the offset by each of ±1 through ±10 s gave zero
pairs. Truncating every series after four marks kept the same
ten. This is retrospective matching on a known clock bin.
The timing agreement used to select these events cannot
independently establish the sender, clock or direct path.

## Could we identify the waveform?

We searched channel one of 219 stereo [WhAM excerpts](../../SOURCES.md#s07-wham-clips)
using all 20 tag views. At 120 kHz we filtered forward and backward
with a fourth-order 2–18 kHz Butterworth bandpass, then took local
absolute maxima at least eight times the median absolute sample.
From each candidate first peak require subsequent peaks within
0.2 ms of their predicted positions. Exchange gaps two and three
for a decoy with the same total span.

| File and view combinations, out of 4380 | Original | Decoy |
| --- | ---: | ---: |
| Four peaks | 472 | 633 |
| Also require peak five, post hoc | 51 | 51 |

Every four-click query matched at least 17 files. No fifth-peak
candidate file hit a signed 16-bit rail. File 1401 matched both
views of multiple different calls. The positive control, S01 line
56 from another date, recovered [clip 1258](../../experiments/recipient/wham.csv)
at both lengths but matched 131 and 92 files respectively.
These are overlapping excerpt searches. There is no per-file
deployment clock to resolve the ambiguity. Masking, echoes,
other whales and missing excerpts remain possible.

## Why a plausible range is insufficient

Across 40 marked click pairs, B minus A varied from −109.3769
to −109.2365 s. The difference in local depths was 31.41–50.21 m.
As a diagnostic, suppose the delay equals a free clock offset
plus linear drift plus range divided by [1500 m/s](../../SOURCES.md#s-lr-coverage-search).
Treat each range as at least the depth difference less 20 m,
floored at zero. The allowance is hypothetical. The smallest
upper limit compatible with all marks was **240.80 m** with
constant offset and **31.26 m** allowing ±100 ppm drift (fit
+10.74 ppm). Both fit a 1 km ceiling. These are feasibility
bounds with freely varying ranges, no smooth trajectory constraint
or measurement of drift. Neither establishes the actual distance.
An indirect arrival could also fit. No calibrated bound separates
direct arrival from the onset of a response.

## Movement on the calf clock

Use trailing five-sample depth medians (12.5 Hz on B, 10 Hz
on A), ending at the last sample at or before each landmark.
At the fourth B mark predict slowing if reference ascent speed
from six to two seconds before mark one is at least 0.3 m/s.
Exclude slowing already visible in any one-second rise ending
one second before mark one, at mark one or at decision. Require
two successive rises below half the reference rate in the next
four one-second steps. Smaller or shorter changes can escape
this test. The trailing median can delay a threshold crossing.

| S01 A / B rows | Eligible after / linked | Slowed after | Eligible both at 15 s | Slowed earlier |
| --- | ---: | ---: | ---: | ---: |
| 3594–96 / 3657–59 | 3/3 | 0 | 2 | 0 |
| 3597–3603 / 3793–99 | 6/7 | 0 | 3 | 0 |

Only 3793 lacked the initial speed (.039 m/s). No other prior
or coverage exclusion. Earlier windows failed the speed screen
on 3657 and 3793–96. On 3658 the baseline was 1.215 m/s and
the four subsequent rises were 1.247, 1.167, 1.269 and 1.057 m.
Continuing ascent correctly predicted no brake in all nine.
Jocasta rose 7.91–8.93 m in the preceding six seconds.
The earlier control approximates local dive conditions but
can include calls and does not match every aspect of motion.

Omitting either stretch leaves a zero paired difference.
Shifting B by −0.5 or +0.5 s leaves four pairs each, losing
3797 or 3658 respectively, still zero. A post hoc sweep over
all 52 sample configurations per opening within those bounds
kept every actual-window classification. The 30 s comparison
had zero eligible controls. These shifts are sensitivities,
not validated clock uncertainties. Removing this date leaves
nothing. A separate calculation from source lines reproduced
all nominal classifications and both range limits.

The plan needs at least ten verified pairs across three dates.
Seek continuous synchronized audio and movement with known
attachment, receiver timing errors and independently localized
callers. Confirm the earliest direct pulse independently of
the gap match, and require the latest plausible arrival to
precede the earliest braking onset. Repeat against comparable
prior ascent with the same rule. Shared ascent remains a rival.

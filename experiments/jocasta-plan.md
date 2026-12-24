# Does an adult's feeding buzz predict a deeper calf one minute later?

Exploratory, @vezmenov with OpenAI Codex. One deployment pair on
12 May 2016, already seen. No fit or independent test dates. Related
to [#174](https://github.com/DenisSergeevitch/whales2human/pull/174)
(other ocean, adult ascents), [#287](https://github.com/DenisSergeevitch/whales2human/pull/287)
(codas and tilt), [#295](https://github.com/DenisSergeevitch/whales2human/pull/295)
(133a time correction) and [#297](https://github.com/DenisSergeevitch/whales2human/pull/297)
(tag separation).

I saw the published figure, pressure summaries, marked coda times
and the approximate mappings before deciding. I have not scored
calf pressure against the adult buzz circles. Fig. 1d starts near
adult file second 1, but 1a starts near calf second 2342. These
are separate local axes. Test the mapping first.

1. Read the black depth traces and adult buzz circles from Tønnesen
   et al. [S-T18](../SOURCES.md#s-t18-tag-wearers), Fig. 1a,d.
   Align each panel to its own Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture)
   pressure by first-half mean absolute error on trace vertices at
   integer offsets 0–3500 s. Require later error under 2 m. Check
   coda strips against [S01](../SOURCES.md#s01-dominica-dialogues)
   and [S19A](../SOURCES.md#s19a-retagged-deployment) seconds.
   Use only S19A four-or-more-click matches (same count, every gap
   within 2 ms, unique on both tags, adult focal and calf nonfocal
   by local Whale). Require at least two groups separated by an
   hour with offsets within 2 s. Use rounded median adult minus
   calf time. Report disagreements including the uncorrected join.
   These annotation and clock checks are retrospective.
2. On the shared **plotted** span, issue every 30 s at integer adult
   file multiples, requiring 90 s prior and 60 s follow-up. At
   issue both tags have finite pressure, calf Jonah at least 20 m
   deep, adult Jocasta at least 100 m deeper. Use one-second means
   ending at each boundary, each file at its stored sample rate.
   Abstain outside or with missing history. Use the authors' adult
   assignments only. A black circle in [−70,−10) s predicts a
   10 m deeper calf at +60 s. Buffer for figure precision and
   travel. Unmarked means no update, never proof of silence.
   The idea is that a hunting adult below may help anticipate
   continuing down or delaying a return. Shared dive phase and
   the calf's own movement may already explain the outcome.
3. Last depth plus the most recent 30 s change is the damped
   motion baseline. Also use a shared forecast adding one fifth
   of adult change over 60 s clipped to ±10 m contribution. Clamp
   depths at zero. Compare absolute errors of Shared and Shared
   plus the fixed cue on the identical grid. Also score Last,
   motion alone and motion plus cue. Print counts, signed misses
   on every cue, effects per calf excursion above the 20 m depth
   threshold, including all losses, and leave one excursion out.
   Check direction where the calf was already descending vs other
   cases. Move the entire adult mark train circularly in steps of
   30 s over the shared span as a rhythm control. Stress the join
   by ±5 s and test treating the graphs as simultaneous.
4. Require at least 12 cues across four calf excursions and 12
   unmarked controls. For a candidate require 2 m lower MAE on
   marked decisions than both motion baselines, positive savings
   after every excursion omission, both clock stresses and in
   non-descending cases, and at most 5% of shifts matching the
   achieved all-grid gain. Otherwise retire this update if adequately
   covered, call inadequate coverage inconclusive. Sensitivity
   only, no independent trials or proof of hearing.
5. Replay with python3 -I experiments/jocasta.py DATA. Independently
   recount the clock witnesses and cue/miss table from the pinned
   inputs. Keep missingness, clock limits and early failures explicit.

## Before the depth scores, a challenge to circle timing

The uncorrected 119 circle centres miss the simultaneous adult pressure
by 8.28 m on average and up to 24.98 m. I searched pressure offsets ±130 s
on these same centres. +14 s minimized mean absolute errors rounded to
seconds but left a near-constant depth bias. The blue adult clicking line
already agreed closely. One plotted stroke width (0.229 point) right
and down nearly eliminates both errors (about 16.18 s and 3.78 m).
I inspected 10–21 s in tenths as well. This diagnoses the displacement
empirically and does not establish its cause. No calf outcome was used.
Also, S01 includes one single on 133b omitted by S19A. Retain it when
checking coda strips, exclude it from the cross-table ICI comparison.

Keep the planned literal centres as the first score. They may leak
future events through the 10 s buffer. Require the exact same tests
with a +0.229 point correction before entertaining any candidate.
Check the displacement independently against the adult path in the
PDF alone. Report the fraction of apparently recent cues whose latest
circle would move past issue, and loss of support under correction.
If the corrected clocks fail the coverage rule, no biological verdict.
Use full one-second bins for sustained pressure excursions (contiguous
seconds at or deeper than 20 m). Rotate marks inside the exact shared
span. Define endpoints by first and last plotted times, including
the zero tick as the start. Only use shifts 30 s or more from identity
in both directions. Report a conservative inclusive tail with identity.

## After the forecast

With displaced points the shared forecast improves 1.676 m where
marked, below 2 m. All gain comes from intervals already going down.
Forcing equal graph origins gives a larger 4.226 m and a much smaller
shift tail despite a demonstrably bad join. Keep both. As a diagnostic
of the damped baseline, project the calf's own change at full speed
(twice the last 30 s). Also try exactly the 10 m adjustment on *every*
eligible descent without using the sound. Compare each on all 86
decisions. Use these as retrospective challenges only. No replacement
candidate on these data.

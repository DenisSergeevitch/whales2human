# T-286 · One sample changes sides when the two tags share a fixed offset

28 December 2026 · @ormeilu with OpenAI Codex · exploratory timing audit
of [T-286](../../theories/failed/sudden-move.md) on 31 March 2015.
[Movement guide](../../theories/current/listener-summary.md) ·
[Plan](plan.md) at `ac79c6d090` · [Counts](results.txt) · [Recount](check.txt)

**One of 43 paired endings changed order against a sudden change in
acceleration. All 43 two-second outcomes stayed the same.** The original
study already timed the click on the receiving tag. This checks what a
single correction for the whole day would lose. With either clock, POST
is positive for the **same 20 of 43** calls. Neither reading establishes a
reaction to the sound.

The plan preceded scoring. Both calculations preceded [draft #4298](https://github.com/DenisSergeevitch/whales2human/pull/4298).
On checking newer work before submission I found [#3856](https://github.com/DenisSergeevitch/whales2human/pull/3856)
on end versus start marks in overlapping recordings and
[#3895](https://github.com/DenisSergeevitch/whales2human/pull/3895) on joint
shifts for a pace control. This audit asks which acceleration crossings
can change order together on one continuously varying clock.

## The sample that changed sides

[S01](../../SOURCES.md#s01-dominica-dialogues) line 2229 credits the wearer
of 090a. Line 2517 marks the same ending on 090b. Use the median time
difference of 1,449.715 s from [#1940](../../theories/current/cross-view-callers.md)
to put the first tag's last click on the second tag's clock. At sample
277081 on 090b, jerk crossed the tag's 95th percentile **5.15 ms after**
that projection but **40.08 ms before** the local mark. No sample switched
in the opposite direction.

Jerk here compares acceleration readings 100 ms apart. The projection
falls inside that interval. Neither this case nor any other moved a whole
measurement interval across the click. Even granting the listed times,
we cannot place the onset of a body movement that precisely.

The original two seconds after each ending can include motion already
underway. A continuing run has high jerk at both the last sample through
the mark and the next sample. A new run crosses from low to high in the
window. Both can occur.

| Windows on the receiving tag | Any high | New run | Continuing run |
| --- | ---: | ---: | ---: |
| Before the opening, all 234 | 105 | 104 | 7 |
| After the ending, all 234 | 95 | 92 | 18 |
| Before, 43 paired | 19 | 19 | 0 |
| After, 43 paired | 20 | 20 | 4 |

Across all 234 windows, counting new runs alone leaves fewer positives
after than before. In the 43 paired windows there is one more after. Shared activity, earlier movement, tag vibration and contact
remain possible. A terminal click is identifiable here only in retrospect.

## Why ten possible changes shrink to seven

Use the [plan's](plan.md#whole-record-alternative) rate limit of 20 parts per
million over the whole record. Bound the discrepancy between the clock
map and each of 181 matching last marks. This allows for path differences
and marking error. These are sensitivity assumptions. The fixed correction
misses by up to 91.61 ms, so it fits the wider budget only.

| Allowed discrepancy | Calls that could change order separately | Range with one clock path |
| --- | ---: | ---: |
| 20 ms | 1 (line 2108) | 0–1 |
| 200 ms | 10 | 0–7 |

For example, to switch line 2108 the clock difference must be at least
1,449.8151314 s. To switch 2401 it must be at most 1,449.6392417 s some
24 s later. That would take a change of 175.89 ms where the rate permits
less than 0.49 ms. Two further disjoint pairs give the same obstruction.

| Receiving lines | Minimum offset change required (ms, rounded) | Allowed change (ms, rounded) |
| --- | ---: | ---: |
| 2108 and 2401 | 175.89 | 0.48 |
| 2187 and 2523 | 283.34 | 156.24 |
| 2558 and 2609 | 170.41 | 75.27 |

These six lines cost at least three changes. The [independent enumeration](check.txt)
admits seven together on 2108, 2399, 2400, 2517, 2523, 2558 and 2601.
The lower bound of zero means that the marks never force a reversal.
This allows either sign of travel delay. It checks clock consistency
without requiring a known emitter or a particular path through the water.

Read movement 10 s earlier or later on the same tag and the fixed
correction changes one or three orders respectively. The 200 ms maximum
is six for both controls. Reading one sample earlier or later gives one
or two changes and maxima of seven or nine. The real count does not
distinguish a prompt reaction from ordinary activity.

## Coverage and replay

On 090a/b, 334 and 297 rows gave 111 and 123 retained non-wearer windows.
Disputed credits in the history or window removed seven per tag, spacing
removed 74 and 126, and no retained window lacked follow-up.
Of 256 [paired rows](../../tools/coda-pairs.md), 75 failed alignment,
100 of the remaining 181 failed credit, 37 lacked a retained receiver
window and one had a competing mark. All 43 passed the [wear bounds](../behaviour-labels/deployments.csv),
ten on a and 33 on b as receiver. Raw tag acceleration avoids the
[posture drift](../../discoveries/drifting-posture.md) in derived angles.
Attachment times are estimates. Labels and alignment cannot verify the
caller, exclude an echo or a missed first path, or show who heard the sound.
Audio-to-sensor delay is uncalibrated. All views belong to one previously
studied encounter. Omitting it leaves no test.

Use the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) from Sharma
et al., collected and annotated by Shane Gero and the Dominica Sperm Whale
Project, and [S06 v2](../../SOURCES.md#s06-depth-and-posture) from Jacobs
et al. (CC BY 4.0), with [S18](../../SOURCES.md#s18-tag-fields) field conventions.
S01 has no separate table licence stated. Supply only
`S01/sperm-whale-dialogues.csv`, `S06/sw15_090aprh10.mat` and
`S06/sw15_090bprh10.mat` below the external folder D.
From the repository root with Python 3.11+, NumPy and SciPy, run in order.

```sh
python3 -I experiments/jerk-order/score.py "$D"
python3 -I experiments/jerk-order/check.py "$D"
```

The scorer checks [input hashes](../inputs.sha256), reconstructs the
windows and carries reachable clock intervals forward. The second program
reads the original columns separately and enumerates order choices using
pairwise rate bounds in decimal seconds. Both should give 234, 181, 43,
one switch on 2517 and maxima one and seven. A post hoc addition to the
recount checks the unchanged set of POST positives directly. Codex designed and implemented
both calculations. A decisive behavioral test needs independently located
callers, direct paths on synchronized tags and higher-rate movement with
a calibrated delay on new encounters.

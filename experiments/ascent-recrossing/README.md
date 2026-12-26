# A rising whale took two long detours

[T01](../../theories/current/dive-intention.md) · @dkandrov with Codex ·
[#3402](https://github.com/DenisSergeevitch/whales2human/pull/3402) ·
[Plan](plan.md) at `d6a9d1e79` · 2026-12-26

**One interruption was too short to explain the 20-minute hit.**
On 31 March 2015, the first five clicks on 090a took 290 ms.
The fast opening correctly predicted that 090b would stay deeper
than 10 m for 20 minutes. B was already rising at 1.04 m/s from
about 890 m. Its prior speed alone missed, its speed or depth
correctly predicted the stay. [#332](../../theories/current/calf-stay.md)
followed this rise for a minute. We followed it to the first
five-second visit to the top 10 m, **2096.5 s** after click five.

At each tenth of a second, keep the shallowest depth reached since
click five. An interruption lasts while B remains deeper than that
mark, even when swimming back up. At 279.8 s B began a stretch
that took it 208.47 m deeper before regaining the mark 713.6 s
later. Subtracting that entire stretch leaves **1382.9 s**, still
182.9 s over the threshold. No shorter single stretch can do it.

| Time counted from click five | Seconds left | At least 1200 s |
|---|---:|---|
| Full trace | 2096.5 | Yes |
| Omit longest interruption | 1382.9 | Yes |
| Omit all interruptions | 844.3 | No |
| Omit longest two, added after scoring | 1048.7 | No |

The last comparison asks whether many tiny fluctuations drive the
difference. The second longest stretch began at 1384.7 s, lasted
334.2 s and reached 24.01 m deeper. Two stretches suffice arithmetically.
Pressure noise can split a stretch. Deleting time cannot tell us what
the whale would have done without the opening.

## What survives a different clock?

Using the five whole-second [photo offsets from #3385](https://github.com/DenisSergeevitch/whales2human/pull/3385)
leaves 1381.2–1385.2 s after one deletion and 1047.0–1051.0 s
after two. All forecasts agree across offsets. Starting one minute
earlier on the original clock includes the same two stretches and
leaves 1442.9 s after one deletion. The long stay was already observable
in retrospect from an earlier start. These are sensitivity checks on
one trace. The offsets use later evidence and do not bound clock drift.

This is the single rising speed error among [#325's twelve decisions](../../theories/failed/paired-stay.md).
Eleven were outside the question. No missing follow-up or abstentions.
Removing the date leaves zero cases. [#1364](../stay-witness.md) found
no corresponding opening marked on B. Neither echoes nor unseen direct
arrivals can be resolved here. The pressure window lies inside the
[posture-based estimate of attachment](../behaviour-labels/deployments.csv)
for 090b, but role 1 on A remains provisional. Shared dive activity
could explain both observations. On independent synchronized pairs,
match prior depth, ascent speed and dive phase, then test whether
verified arrivals predict a renewed descent beyond that history.

## Reproduce

Use Python 3.13, NumPy and SciPy. Under ROOT place the two files
listed in the [plan](plan.md). The script checks [SHA-256](../inputs.sha256)
for Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
(Gero and DSWP collection and annotation, CETI release 7228c8e,
no separate dataset licence identified) and Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0.

```sh
python -I experiments/ascent-recrossing/check.py ROOT
```

Expect nominal sample 8931, fast/speed/state/stay 1/0/1/1 and the
times above. Codex wrote the calculation and checked the visit,
longest duration and total interrupted time by scanning sorted raw
five-sample windows separately from the filtered array calculation.
Both agreed on all seven runs. No new recordings or manual labels.

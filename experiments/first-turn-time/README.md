# A turn counted before the coda can begin after it

**At 57 first codas, eleven of the 25 turns counted before the call in [T-2642](../../theories/current/largest-hidden-effect.md) use a body direction measured after the call ended.** A movement beginning two seconds into the post-call window can fall entirely on the “before” side of the count. The reported 16 versus 25 is correct for the start times of the ten-second comparisons. It cannot exclude a doubling of prompt physical turn onsets in general.

This is the exploratory 30 s comparison of 57 first non-wearer codas, on 15 tags and 11 dates in Dominica. A first call follows at least 120 seconds without a listed coda on either side, or is first on its tag. Neither actual silence nor sound reception is established. The same timing issue affects [effort](#swimming-harder). Across [all codas](#all-codas), turning is already elevated before the call. The planned day and spell results are unchanged. This audit does not address dive starts.

## Which side uses the motion?

The detector compares body direction in seconds s and s+10, and dates a high change to **s**. L is the second containing the first click, H the first whole second after the coda. Of 25 earlier marks, 12 depend on direction in L or later. Eleven include H or later, six of those on 31 March 2015. We cannot tell how many turns actually began later.

| Same calls, same detector marks | After | Before | Ratio and date interval | Omit one date, point range |
| --- | ---: | ---: | ---: | ---: |
| Mark starts within 30 s | 16 | 25 | 0.647 [0.271, 1.547] | 0.535–0.829 |
| Both measurements within the corresponding 30 s | 11 | 13 | 0.852 [0.341, 2.128] | 0.704–1.211 |

The second row keeps 20 possible starts per side. It removes five later marks as well as twelve earlier ones. The shorter exposure also reduces precision. This is a check on the upper limit, not an estimate of a corrected response. Even for a retained comparison, ten seconds of eligibility history and the tag-wide threshold can involve other times. [All date counts](first.txt) include three dates with no detected events on either side.

## Put a turn only after the coda

In the [frozen example](plan.md), a tag at 5 m turns through 30° in three seconds. No movement occurs near the call until H+2. A distant section of the trace sets the detector threshold at 15° over ten seconds. At H+3 the body has already moved 20°. That first threshold crossing is assigned to **H−7**, three to six seconds before L for the observed durations. All 285,019 such turns planted across 10,000 panels went into the earlier count.

In each panel a physical turn occurs before with probability 1/4, after with probability 1/2, otherwise neither. Each panel has the original 57 durations and date assignments. We kept the published interval with the half-count correction and leave-one-date-out standard error. The earlier turn starts uniformly in the first 28 seconds of its window. The later turn either starts at H+2 or is spread uniformly over the first 28 seconds after the coda.

| What was counted | Upper end below 2 | Interval includes 2 | Lower end above 1 |
| --- | ---: | ---: | ---: |
| Physical starts, either schedule | 3.42% | 94.44% | 46.12% |
| Detector marks, prompt | 100% | 0% | 0% |
| Detector marks, spread out | 31.74% | 68.22% | 6.02% |

This [counterexample](plant.txt) passes the planned test for false exclusion, over 10% for prompt marks and at most 10% for physical starts. Even direct observation of onsets missed the 80% power requirement for detecting an increase. The synthetic trace isolates timing. It cannot tell how often these listeners moved, whether the coda caused a turn, or how a different shape of movement would score. A direct observation of movement onset, timed independently of the coda, would address the measurement issue.

## Swimming harder

**Seven of the 16 effort marks counted before the coda use accelerometer readings from after it ends.** The [detector](../largest-hidden-effect/limit.py) dates an effort burst to the start of a ten-second average. Four of those 16 averages include an entire second from H onwards. The count rises to seven because each acceleration sample is compared with a centred mean reaching five seconds both ways. None of the 14 later marks used acceleration from before H in its score.

| Same 57 calls, required inside each 30 s window | Possible starts per side | After | Before | Ratio and date interval | Omit one date, point range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Start of the average only | 30 | 14 | 16 | 0.879 [0.554, 1.393] | 0.806–1.000 |
| All ten effort seconds | 21 | 7 | 11 | 0.652 [0.224, 1.899] | 0.524–0.867 |
| Also all acceleration samples for the centred means | 11 | 5 | 5 | 1.000 [0.266, 3.757] | 0.636–1.286 |

Keeping the ten seconds still gives an upper limit below two. Keeping all the sensor inputs to the score leaves too few marks to exclude a doubling. The threshold and preceding eligibility check still depend on other times. These [counts](effort.txt) leave the actual movement onsets unknown.

In an artificial trace the acceleration on one axis alternates between +0.10 and −0.10 g for three seconds from H+2. For each of the four observed coda widths the detector first marked **H−7**, before the coda. With no burst it found nothing nearby. This example shows how a late physical onset can get an early label. It gives no frequency for such errors in these recordings.

## All codas

**Turning is already elevated before the call.** This separate [post hoc
check](plan.md#all-codas-post-hoc-check-requested-in-review) uses the
2,319 listed non-wearer ends in range on 22 tags. The estimates compare
each set of seconds with similar seconds away from codas. They do not
test the difference between the two sides.

| Seconds compared with the original reference | Turns, ratio (95%) | Effort, ratio (95%) |
| --- | ---: | ---: |
| Only after, unchanged | 1.79 (0.77 to 4.17) | 2.06 (1.29 to 3.27) |
| Only before, original | 5.06 (2.41 to 10.61) | 3.59 (1.90 to 6.75) |
| Before, ten seconds to the next onset | 4.22 (1.85 to 9.58) | 3.01 (1.22 to 7.42) |
| Before, complete score before the next onset | 4.17 (1.67 to 10.40) | 2.14 (0.86 to 4.60) |
| Complete score, count back 30 s from onset instead of end | 3.96 (1.61 to 9.70) | 3.02 (1.19 to 7.66) |

The [published routine](../largest-hidden-effect/after_review.py)
counts back 30 seconds from the **end** of a coda and excludes seconds
also after another. We restrict eligible seconds and events together.
The ten-second check allows the final turn bin to start before the
coda. For the full score that bin must finish too. Include the centred
means for effort. All five effort marks lost at this step use sensor
samples at or after the first click. This leaves 27 earlier turn marks
on 13 contributing dates and 8 effort marks on 9 dates.

**Why the effort interval changes.** Counting back from the first click
adds 79 eligible seconds and three marks. All three fall 29.30–29.75 s
before the first click and more than 30 s before the last. Only one
had contributed to the original comparison as a control. The other two
had no matching exposed time on the same tag in the same depth and
depth-change bins. For the onset row, each second counted as “before”
is also removed from the reference before matching. The later comparison
stays fixed. Both earlier effort
estimates exceed the later estimate, but only the onset-based lower
limit clears one when the centred means must fit. For turns the extra
82 seconds add no marks. This fits heightened activity around codas.
We cannot identify the actual onset of a movement from its label.

[Counts by date and deletion ranges](all_calls.txt) · [Boundary
diagnostics](boundaries.txt). The all-coda check was specified at
`4ed1b2d21` after seeing estimates of 4.14 for turns and 2.72 for
effort. Those estimates allowed 11 seconds from the start of a
measurement to the first click. That covers the last direction bin.
For effort the [centred acceleration mean](../largest-hidden-effect/limit.py#L45)
uses up to five more seconds beyond the ten scored seconds.
With 15 seconds allowed for effort and the original end anchor, the
interval includes one. An increase in effort remains unresolved.

**In the whole-frame replay, turning was elevated before the coda. An
increase after it remains uncertain.** The [movement code](../largest-hidden-effect/limit.py#L37-L45)
reads acceleration (`Aw`) alongside pitch and heading, so the
[posture audit](../posture-audit/README.md#two-kinds-of-run-and-where-they-disagree)
gives precedence to `whole`, which rotates the fields together where a repair is available.
In the [replay](angles.txt), the “Before, complete score before the next
onset” row gives 3.90 (1.56 to 9.71) for turns, compared with 4.17 above.
“Only after” gives 1.91 (0.99 to 3.68). Earlier effort remains uncertain
at 2.24 (0.90 to 4.82). For turns measured entirely on either side of
the 57 first codas the upper limit rises from 2.13 to 2.42.

[Excluding sw16_115b and turn windows across posture jumps](jumps.txt)
from events and risk time gives 3.72 (1.35 to 10.26) before and
1.84 (0.93 to 3.64) only after, with the same conclusions when the
unrepaired dive on sw14_106b is also excluded.

We also reproduced [@sergey-nechaev’s mixed run](https://github.com/DenisSergeevitch/whales2human/pull/4492#pullrequestreview-6533554562)
(`both`), with 3.84 (1.56 to 9.43) before and 2.10 (1.06 to 4.19)
only after. On sw14_106b and sw14_114b this gives the same angles as
`raw` because the [compass repair](../../tools/s06.py#L125-L136)
recomputes them from axes unchanged by `both`. The [audit’s warning](../posture-audit/README.md#L145)
about the compass sign on those tags still matters. In `whole` the
wrapper adjusts posture once and our [loader](first.py#L43) repairs
the sign once. Neither correction is applied twice. The loader assumes
the accelerometer was at fault. [Which sensor was wrong remains
unproven](../../tools/s06.md#L36).

Testing only the next start
can admit an ongoing call. Allowing any later start can miss a closer
one. Neither rule replaces the complete-score check. The first
sampling-rate assertion stopped on sw16_134a before scoring, documented
at `12bbf8de1`. Its 12.5 Hz data fit the same whole-second limits.

## Replay

Timing check by @rocketmandrey with OpenAI Codex, 28 December 2026. [Plan](plan.md) at `36fa34e19` before calculations, after seeing the counts of @NikitaZhidkov. [Effort extension](plan.md#effort-extension-before-the-recount) at `22e718aeb` after the turn result and before the effort calculation. [Listener guide](../../theories/current/listener-summary.md). [#3087](../departure-own-history/), [#3703](../surface-order/) and open [#4266](https://github.com/DenisSergeevitch/whales2human/pull/4266) concern departures. No new encounters. Reuse [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant and [S06](../../SOURCES.md#s06-depth-and-posture) v2 by Jacobs and colleagues, DSWP. No new sound. The tag labels are retrospective. Compass and end corrections follow [the shared loader](../../tools/s06.md). Known posture and clock uncertainties remain. The timing example works even if those are absent.

Use Python 3.12 with NumPy and SciPy, the S19A CSV and a directory containing the 22 movement MAT files in [the plan](plan.md). The code verifies [source hashes](../inputs.sha256) and [the comparison code](inputs.txt).

```sh
d=experiments/first-turn-time
for p in first plant check effort effort_check all_calls boundaries
do
    python3 -IB "$d/$p.py" "$RETAG" "$S06" | diff - "$d/$p.txt"
done
```

Expect seven empty diffs. To repeat the [angle check](angles.py), run
the following from the same directory. The counts in [first.py](first.py)
are checked against the original 16 turns after and 25 before. The
separate check counts turns on each set of axes, including the repaired
14 after and 26 before. The wrapper reports the fields it changes on
standard error. Expect two empty diffs on standard output.

```sh
for mode in raw both whole
do
    echo "$mode"
    python3 -IB experiments/posture-audit/turned.py "$mode" "$d/angles.py" "$RETAG" "$S06"
done | diff - "$d/angles.txt"
python3 -IB experiments/posture-audit/turned.py whole "$d/jumps.py" "$RETAG" "$S06" | diff - "$d/jumps.txt"
```

The [post hoc sensitivity check](jumps.py) was specified at `af310f1ad`
before applying exclusions. [Posture can jump](../posture-audit/README.md#limits)
at a repair boundary. We mask the affected seconds after marking turns,
keeping the original thresholds and ten seconds of prior eligibility history.
We use `whole` because the detector would convert a missing angle in
`whole+cut` to zero. Of the [two unrepaired dives](../../tools/s06.md#L65),
only sw14_106b is in this sample.

[All codas](all_calls.py) rebuilds both time masks and matched counts, checks them against the parent code and verifies point estimates with a separate root solver. [Diagnostics](boundaries.py) followed the first count. [Independent extraction](first.py) shares the S06 repairs but uses separate time bins, vector operations and event selection. All 3,525 marks agree with the published detector. [Simulation](plant.py) uses that detector on the constructed traces. [A second check](check.py) reconstructs call widths, counts by integer timing inequalities and deletes the dates explicitly. It checks all four distributions and compares 12 intervals directly to the original routine ([output](check.txt)).

[Effort replay](effort.py) uses direct convolutions and matches all 2,505 marked seconds from the parent detector. The first run stopped after the field counts when the synthetic check received one depth value per second instead of one per sample. Repeating the same constant depth at the sampling rate fixed the example and left all field counts unchanged. [Independent timing check](effort_check.py) starts from the parent marks, enumerates supporting sample times and verifies all 11 dates and three intervals ([output](effort_check.txt)).

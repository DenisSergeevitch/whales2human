# T-576 · Does a longer buzz predict relatively more heading variation?

**Retire this adjustment.** It saved the required 1% of forecast error
on just one of three deployments. On July 5 both recipients lost ground.
For example, after sw17_186a_163 the forecast for sw17_186b_232 rose
from .02064 to .07951. The observed balance was −.10983.

At the onset of a recorded feeding buzz on tag B, predict the square
root of heading angular variance minus the square root of pitch angular
variance across that buzz. A longer pursuit by A might mark prey that
also lead B to search more sideways. This is a test of two posture
summaries. Near vertical, a small turn can swing heading sharply.
In [article Table 1](https://www.frontiersin.org/journals/ecology-and-evolution/articles/10.3389/fevo.2018.00200/full),
[Isojunno and Miller (2018), S101B](../../SOURCES.md#s101b-buzz-tables)
define the two within-buzz angular variances. They describe a fourth-order
Butterworth low-pass filter for pitch with a deployment-specific
0.04–0.07 Hz cutoff and give no matching specification for heading.
We used the separate Supplementary Table 2 data report to map
`head_var` and `pitch_var` to these measures and check the timing
fields `sfromtot` and `duration`.
Prior B values help with persistent scale differences but cannot undo
smoothing, magnetometer problems or dependence on how long B pursues.
There is no physical path reconstruction here.

## Comparison

The [plan](../../experiments/buzz-axis-plan.md) was committed at
[683035e](https://github.com/Oyshoboy/whales2human/commit/683035e98856e4da72db6f06ef67e543a10b1375).
All three groups were already explored. This changes the target from
[duration](https://github.com/DenisSergeevitch/whales2human/pull/523),
[heading alone](https://github.com/DenisSergeevitch/whales2human/pull/377)
or [pitch alone](buzz-peaks.md), and uses continuous length instead of
[peak timing](https://github.com/DenisSergeevitch/whales2human/pull/555).
No retuning or independent biological replication. All three groups
met the planned minimum of 30 targets and 10 distinct cues. Each
had to beat copying and save at least 1% against ridge.

Hold out each entire deployment including overnight recordings and
all directions. Fit ridge on the other two using both whales' earlier
orientation, depth, vertical velocity, activity, depth separation,
elapsed times, B's previous duration and A's preceding duration.
Add .02 for each doubling of A's duration relative to its preceding
buzz, subtract for shortening. Reverse flips that sign. Repeat copies
B's last balance. Entries are mean squared errors per B onset.

| Held out | B / distinct A | Repeat | Ridge | Add | Reverse | Closer / tied / worse vs ridge |
| --- | --- | --- | --- | --- | --- | --- |
| 199 · 2005 July 18 | 170 / 96 | .03902328 | .03640331 | .03627176 | .03694466 | 85 / 4 / 81 |
| 182 · 2017 July 1 | 31 / 22 | .06040960 | .03597721 | .03539571 | .03686871 | 11 / 0 / 20 |
| 186 · 2017 July 5 | 90 / 51 | .03925658 | .01598136 | .01775846 | .01573362 | 34 / 0 / 56 |

Savings ranged from −.001777 to +.000582. Equal-date mean −.000355,
or −.000823 without the largest group, −.000598 without July 1 and
+.000357 without July 5. A single A served up to 9, 3 and 8 forecasts.
Circularly rotating length contrasts within each donor tag preserved
reuse and sequence but changed alignment. 271/999 matched or beat
the mean saving (central 95% −.001408 to +.000188). This is a timing
control. Three groups cannot support precise population uncertainty.

On the same fitted forecasts, requiring B's prior buzz over before A
finished and no newer A start through B onset left 46/13/17 cases.
Pooled saving was −.000436. Requiring B's prior buzz over before A
even started left 55/14/24 and saved −.000165. These small subsets
cannot establish the direction of an immediate response.

## Coverage and clocks

Use [S101B](../../SOURCES.md#s101b-buzz-tables) audited rows regardless
of retrospective class. Only B's tag and onset enter before scoring.
Sequential exclusions follow the plan. Both B history and the latest
qualifying other-tag completion must end 30–600 seconds earlier.
P is that donor's immediately preceding buzz, ending within 600 seconds
before the donor started. No tied donors, missing inputs or missing
eligible outcomes. The table cannot count unmarked pursuits or clicks.

| Group | Rows | Past cutoff | No B history | No A | No P | Scored |
| --- | --- | --- | --- | --- | --- | --- |
| 199 | 586 | 0 | 214 | 146 | 56 | 170 |
| 182 | 230 | 63 | 82 | 37 | 17 | 31 |
| 186 | 466 | 29 | 186 | 137 | 24 | 90 |

Follow [#119](buzz-peaks.md) and [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
recording origins despite the supplement's tag-on wording.
Shift [S95T](../../SOURCES.md#s95t-norway-deployment-clocks) labels
together by −7200 s in 2005. Relative to
[S101T](../../SOURCES.md#s101t-paired-tag-times) shift 182a by −282 s
and 186b by +5 s, keeping the other two and absolute pair stops fixed.
Round comparisons to microseconds for arithmetic only.

Different tag wearers establish roles independently of synchrony.
We rely on source audits and cannot resolve competing clicks, echoes,
direct arrivals or audibility. The margin reduces clock, propagation
and filter overlap risk without guaranteeing any of them. Historical
summaries were computed offline. B may already be turning, and common
prey or experimental exposure could drive both animals. On fresh pairs
measure received buzzes, prey and continuous orientation before arrival,
then forecast a fixed interval of three-dimensional turning.

[Replay and independent calculation](../../experiments/README.md#buzz-axis)

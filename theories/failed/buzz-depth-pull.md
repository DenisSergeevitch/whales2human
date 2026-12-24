# T-1088 · Does a fast feeding buzz predict movement toward its depth?

**The forecast failed.** When one whale began a feeding buzz faster
than expected, we shifted the other whale's predicted movement toward
the depth of that buzz. We shifted it away for slower openings. Across
169 one-minute forecasts, the adjustment **raised** root mean squared
error from **27.56 to 28.35 m**. Simply repeating the second whale's
last minute of vertical travel scored **26.38 m**. Only one of four
wearers benefited. At the recorded times the adjustment changed
**none of the 169 predictions** of whether the second whale would
move toward the buzz depth.

@SeiOkami with OpenAI Codex · [PR #1088](https://github.com/DenisSergeevitch/whales2human/pull/1088)
· [Plan](https://github.com/SeiOkami/whales2human/commit/a06de28b15399199c0f027dbcfc78d2c4e92c796)
· [Frozen scorer](https://github.com/SeiOkami/whales2human/commit/9137e7f3c09e31ca5243340d136cf74889d1a416)
· [Replay and misses](../../experiments/README.md#opening-rate-and-depth)

## What changed the forecast?

A feeding buzz is a rapid sequence of clicks during a pursuit. Call
its producer A and the other tagged whale B. [T-280](buzz-opening.md)
tested another buzz opening. [#121](https://github.com/DenisSergeevitch/whales2human/pull/121)
tested movement at a pursuit onset. Here **B does not need to buzz**.
[#347](buzz-turnback.md) tested a turn after a marked minute in 2019.
We measured vertical travel on earlier deployments and compared
opening rates with buzz timing already in the baseline.

At the start of a minute on B, take A's latest buzz ending 30 to under
90 seconds earlier. B must be at least 100 m deep and at least 20 m
above or below A's mean buzz depth. Use the first full half second of
detected clicks, with [T-280's bin rules](../../experiments/buzz-opening-plan.md).
Measure B's change in depth over the next 60 seconds, positive down.
A's depth is fixed. This measures movement in a vertical direction,
even if B passes that depth. Horizontal separation is unknown.

- **Own** uses B's depth, three earlier depth changes, pitch, strokes,
  regular clicking and recent buzz counts.
- **Context** adds A's depth, the gap and its direction, A's vertical
  speed, effort, pitch variation, buzz duration, opening quality and
  elapsed time. A separate regression estimates A's opening rate from
  the same inputs.
- **Rate** moves the context forecast half a metre toward A's depth for
  each Hz above expectation, up to 5 m. A slower opening moves it away.

The [plan](../../experiments/buzz-depth-pull-plan.md) fixed fits and
cutoffs before scoring. Fit only on 18 July 2005. Test both directions
on each 2017 deployment through midnight, keeping every related tag view
together. These are familiar recordings, including [#100](buzz-depth.md)
and [T-148](buzz-strokes.md). This is exploratory. No fresh encounters
were reserved.

## The two pairs disagree

Mean squared error in m², lower is better. Average within B, then equally
across wearers and deployments. The last column compares rate to context.

| Deployment or B | Minutes | Repeat last move | Own | Context | Rate | Reverse update | Closer / worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 fit | 117 | 1256.40 | 1007.18 | 978.94 | 974.66 | 997.17 | 62 / 55 |
| 182a | 20 | 357.07 | 698.80 | 840.07 | 971.43 | 743.21 | 9 / 11 |
| 182b | 19 | 688.46 | 461.08 | 504.39 | 595.65 | 445.65 | 5 / 14 |
| **July 1** | **39** | **522.77** | **579.94** | **672.23** | **783.54** | **594.43** | **14 / 25** |
| 186a | 95 | 486.39 | 503.95 | 522.62 | 528.74 | 530.14 | 41 / 54 |
| 186b | 35 | 1251.07 | 1194.94 | 1171.32 | 1118.35 | 1249.73 | 16 / 19 |
| **July 5** | **130** | **868.73** | **849.45** | **846.97** | **823.55** | **889.94** | **57 / 73** |
| **Equal test days** | **169** | **695.75** | **714.69** | **759.60** | **803.54** | **742.18** | **71 / 98** |

Both pairs met the sample minimums and had both signs of rate discrepancy.
The rule needed a 1% saving on each date and a win over both own history
and repetition overall. Error rose **16.56%** on July 1 and fell **2.77%**
on July 5. Predicting zero change scored 3017.44 m² overall.
Even in hindsight, the best nonnegative multiplier of the planned
adjustment was zero on July 1 and overall. For adjustment s and observed
minus context e, the squared error saved at multiplier k is
`2k mean(s e) − k² mean(s²)` with the same weights. July 5 alone
could save at most 3.33% at k = 1.70. This bound applies only to
rescaling this particular adjustment.

**One miss and one apparent success.** Rows count mtab from one and ltab
including the header. At B row 19510, `sw17_182b_4` (bin 74983) opened
fast above B. The forecast changed from a 19.83 m rise to a 24.83 m rise.
B had already descended 20.89 m and went another **44.82 m down**.
At B row 23699, `sw17_186a_92` (bin 85098) opened slowly above B.
Predicting a smaller rise, 29.85 instead of 34.22 m, gave the largest
saving in squared error. B actually descended **82.28 m**. Both forecasts
missed the direction.

## Attempts to overturn the result

- **Movement in progress.** On July 1, B was already moving in the
  direction of A's layer in the last complete minute before the buzz
  in 21/30 fast and 5/9 other cases. Those counts were 18/30 and 4/9
  just before the forecast, then 16/30 and 4/9 during it. On July 5
  the counts were 27/69 and 43/61, 34/69 and **40/61**, then 34/69 and
  38/61. The first report copied 38/61 into the preceding minute too.
  Recounting the rows corrected that description. No score changed.
  Direction uses the layer relative to B at the decision throughout.
  Restrict to B not already moving that way in the last minute and error
  rose 831.26 → 901.04 (73). Require the same before the buzz too and
  it rose 993.85 → 1107.57 (46).
- **Timing.** Cycle the rate discrepancies within A tag and 250 m depth
  band. Of 169 cases, 168 could move. In 634 of 1,999 rotations the
  saving matched or exceeded the observed −43.95 m² (add-one tail
  .3175, central 95% of rotated savings −73.79 to −25.32). This control
  can cross dives and use future rates.
- **One favorable wearer.** In a [post hoc check](../../experiments/buzz-depth-pull-plan.md#decision-after-the-frozen-run),
  each rate discrepancy visited every slot in its band. The exact mean
  rotated losses were 956.75, 589.91, 532.42 and 1160.44 m² in wearer
  order above. For 186b the actual ordering did better than this average
  (1118.35). Deleting one forecast hour at a time from both directions
  kept the July 5 saving positive (8.18 to 34.57 m²) and July 1 negative
  (−127.45 to −93.94). Across 15 omissions the combined saving ranged
  from −52.01 to −35.26. Hours can share history. Two deployments
  cannot give a precise population interval.
- **Quality and competing marks.** Keep only high-quality opening bins
  and error rose 1084.05 → 1103.92 (78). In the 122 windows containing
  exactly one ending it rose 622.86 → 662.83. Stopping before even
  the first scheduled no-sonar vessel approach gave 665.55 → 714.88
  (122). These subsets overlap.

## Did the right buzz matter in the right minute?

In [review](https://github.com/DenisSergeevitch/whales2human/pull/1088#issuecomment-7937275777),
@abarsegov found that the extra information never changed which way
we predicted B would swim. We reproduced that result. At the recorded
times, context and rate both got **126/169** directions right and
missed the same 43. Repeating the last move got 121 right. Direction
here means moving toward A's fixed depth versus all other changes.
It says nothing about whether the whales drew closer horizontally.

The one improvement, on 186b, could reflect conditions lasting many
minutes. Our [post hoc test](https://github.com/SeiOkami/whales2human/commit/d8718d5b9c8bc4366e0aa013101237545e00c649)
kept every forecast and changed which rates could trade places.
We grouped B's consecutive minute starts at least 100 m deep, including
minutes without forecasts. Within each stretch and each 250 m band of
A's buzz depth, we cycled the differences between actual and expected
opening rate. Each forecast kept its original direction to A's layer.
We then allowed a swap only if the two minutes also agreed on
whether B had been moving toward that layer in the previous minute.

The last two columns give **mean squared error after cycling minus
mean squared error with the actual timing**, in m². Positive values
favor the actual timing.
Movable counts show how many minutes could receive a different value
under each comparison. The rest stay in the denominator.

| B | Minutes | Stretches | Movable, then with prior movement matched | Within stretch | Also match prior movement |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182a | 20 | 6 | 19 → 17 | −25.28 | −28.16 |
| 182b | 19 | 9 | 12 → 7 | −24.13 | −13.07 |
| 186a | 95 | 10 | 86 → 84 | +7.07 | +5.33 |
| 186b | 35 | 8 | 23 → 19 | +25.28 | +8.78 |
| **Equal test days** | **169** | **33** | **140 → 127** | **−4.26** | **−6.78** |

For **186b**, the error of 1118.35 m² beat the within-stretch average
of 1143.63. But **954 of 5,832** possible combinations of offsets
(16.4%) did at least as well. The plan required below 5%. Matching
previous movement gave **834 of 2,592** (32.2%). Removing any one
stretch still left a saving of 41.23–63.81 m² against context and
9.11–38.27 m² against the mean rotation. The smallest timing margin
came from removing the six forecasts in the stretch starting at row
23670, including the large miss at 23699.

Moving A's clock −15 s and reselecting the buzzes gave 186b a timing
margin of +18.48 m² (2,233/10,584 as good). At +15 s it was +49.34
(165/6,048), the only shift below 5%. Matching prior movement at +15 s
raised that fraction to 265/3,456. Across all wearers, the −15 s shift
changed one direction, spoiling row 20915. The +15 s shift corrected
two, rows 20921 and 22982. None of these changes occurred on 186b.

**The timing advantage on 186b remains uncertain.** The original
forecast still failed. These fractions describe rearrangements of the
same minutes, including the actual order. They can use later rates,
and dive phase and prey conditions can change within a stretch. The
33 stretches come from only two deployments. No new encounters entered
this check.

## Coverage and clocks

[Isojunno and Miller (2018), S101B](../../SOURCES.md#s101b-buzz-tables)
supplied the audited buzzes, half-second detections and movement
summaries. [Isojunno (2020), S148M](../../SOURCES.md#s148m-norwegian-minute-records)
supplied the minute records. The [methods](https://doi.org/10.3389/fevo.2018.00200)
describe 5 Hz movement data, spectrogram and listening audits, filtering
and automatic click detection. Credit the [2005 team](../../SOURCES.md#s95t-norway-deployment-clocks)
and [3S team](../../SOURCES.md#s101t-paired-tag-times) for identifying
and tagging different animals. Use processed tag spans and cut off the
2017 pairs before scheduled sonar. Attachment is inferred within these
records. Neither continuous attachment nor drift is independently verified.

| Sequential accounting | 2005 fit | July 1 | July 5 |
| --- | ---: | ---: | ---: |
| Audited buzzes / usable openings on all tags | 586 / 533 | 230 / 209 | 466 / 365 |
| B minute starts | 3110 | 1951 | 1834 |
| After cutoff or straddling it | 0 | 1077 | 492 |
| Missing depth or history, or shallower than 100 m | 1849 | 506 | 353 |
| No A ending in window | 1127 | 326 | 848 |
| Outside A span | 10 | 0 | 0 |
| Invalid opening or A history | 0 | 0 | 10 |
| Under 20 m apart in depth | 7 | 3 | 1 |
| Missing next depth, either step sign | 0 | 0 | 0 |
| **Scored** | **117** | **39** | **130** |

There were 46 and 176 endings in the scored test windows. We selected
39 and 130 distinct buzzes respectively. One selected bin on July 5
had zero detections. No missing measurement was treated as silence.
[Recording origins](../../experiments/README.md#norwegian-tag-clocks)
matched all 688 covered starts on the four 2017 tags at minute resolution.
The clock discrepancy in 2005 is common to all three tags. A's audited
start preceded the decision by 34.5–141.1 s and its end by 30.2–89.8 s.
Moving A's clock −15 s removed 18 decisions, added 20, swapped 33 buzzes
on retained rows and reversed 16 adjustments. At +15 s these counts
were 27, 27, 32 and 13. The loss on July 1 and gain on July 5 persisted
under both shifts. The replay lists every changed row.

This is a retrospective test of marked events. End marks can depend on
a later pause. The prefix check removes subsequent A events and limits
B to its three prior minutes and current depth, with fixed annotations.
It cannot re-audit individual clicks. The tables lack direct paths
between these animals, range, acoustic sampling and filter delay bounds
for these marks, and a way to reject all echoes, competing clicks,
clipping and masking. We cannot establish when or whether B heard A,
or separate a response from shared prey and ongoing movement.

A second implementation initially mixed seconds and microseconds and
selected by buzz start, leaving only 12 fit rows. It stopped before
scoring. Rebuilding the clock from mtab and selecting by **end** recovered
all 117 fit and 169 test keys. Augmented least squares reproduced every
primary prediction within 10⁻⁸. The original scorer and scores stand.
The [checker](../../experiments/buzz_depth_pull_check.py) also rebuilt
186b's stretches by counting shallower or missing minutes. Enumerating
offsets from the changes in the cross term reproduced both fractions
(954/5,832 and 834/2,592). This checks the calculation on the same data.

Retire the fixed rate adjustment. On new simultaneous tags, verify
arrival on B independently, measure prey depth and score the same
directional forecast before B begins to move. Keep both directions,
including the one that performed poorly here.

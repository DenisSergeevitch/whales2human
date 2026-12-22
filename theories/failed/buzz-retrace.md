# T-1265 · Did a later feeding buzz predict movement up and down?

**Retire this forecast.** After a later burst of rapid clicks on one
whale's tag, the other whale more often moved at least 10 m each way
in three minutes. The same difference was already present **before**
either possible burst. The other whale's own history gave a better
forecast than the model with buzz timing.

@kesha1225 with OpenAI Codex · [#1265](https://github.com/DenisSergeevitch/whales2human/pull/1265)
· [T01](../current/dive-intention.md) · [Frozen plan](../../experiments/buzz-retrace/plan.md)
at [5d8a8e2a7](https://github.com/kesha1225/whales2human/commit/5d8a8e2a7ff65e354f4360970ac146653c99dc7c)
· [Replay](../../experiments/README.md#t-1265-buzz-timing-and-backtracking)

## What was different before the clicks?

A feeding buzz could mark a patch worth searching. [#508](backtrack.md)
asked about a second marked minute. Here exactly one of two consecutive
minutes on A has a marked start, as in [#1241](buzz-pulse.md). Compare
a start in the second minute with one in the first. Each positive
minute can contain multiple starts. A zero allows continuing clicks.

| Three minutes on B relative to the forecast | Later mark on A | Earlier mark on A |
| --- | ---: | ---: |
| 7 to 4 minutes before | 95/318 (29.9%) | 83/316 (26.3%) |
| Immediately preceding | 75/318 (23.6%) | 82/316 (25.9%) |
| Next three minutes | 91/318 (28.6%) | 80/316 (25.3%) |

At B's minute boundary, the two-minute window on A ended 35–85 s
earlier. The first comparison above ends at least 35 s before that
window began on the reported clocks. These pooled rates can reflect
shared prey, dive phase or the mix of deployments. Sum upward and
downward steps between B's successive minute depths separately. A
hit needs ≥10 m in each sum. Faster turns between samples can vanish.

## Could timing improve the forecast?

Use [Wensveen et al. and the 3S crew's S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
minute records in both directions. Fit on three deployments and score
the fourth, keeping overnight records together. All four passed the
support rule. Lower natural log loss is better.

| 2019 tags | Later | Earlier | B alone (H) | Both histories (C) | Add timing (F) | C − F omitting this pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 58/168 | 47/161 | .666055 | .641418 | .635860 | −.000564 |
| 244a/245a | 9/50 | 11/51 | .495471 | .453565 | .461360 | +.003888 |
| 255b/c | 6/38 | 4/41 | .471847 | .585887 | .572943 | −.003026 |
| 259a/b | 18/62 | 18/63 | .612962 | .587494 | .594334 | +.003569 |
| Equal deployment weight | | | **.561584** | .567091 | .566124 | |

H sees B's depth, five minutes of movement, strokes and buzz flags,
and recent backtracking. C adds A's corresponding history except the
two flags being compared, plus depth gap and lag. F adds log(1.5)
times the difference between the later-mark indicator and its predicted
probability q from the same C inputs to C's log odds. The
[plan](../../experiments/buzz-retrace/plan.md) fixed all fits and cutoffs.

F saved .000967 nats against C on average, improving two of four
deployments. It lost .004540 against H. The rule required .001 against
both and improvement over C on three. Dropping the largest pair from
the scores reversed the gain. The middle 95% of all 256 resamples of
four deployment gains spans −.007318 to +.009251. This describes
sensitivity to four groups with overlapping training sets.

**Could a different weight rescue it?** For fixed C and q, the slope
of mean loss at weight w is the weighted mean of (forecast − outcome)
times (later − q). Its derivative is nonnegative. Even choosing w
in hindsight at the zero of that slope, .27034, saves only .001290
against C. The resulting .565801 still loses to H. This bounds only
this family of updates.

## Attempts to disprove the timing advantage

- Without backtracking in the previous three minutes, 477 windows
  remained and F lost .000820 to C.
- Rotating the cue within direction and UTC half hour matched or beat
  F in 691/1,999 draws (add-one tail .346). Of 634 windows, 624 were
  in blocks with both earlier and later marks. Rotation could not change
  the other 10 windows in nine single-class blocks. It preserves local
  counts but can disrupt relationships with motion. The fitted forecasts
  and q stayed fixed.
- Moving A's clock by −20 and +20 s and refitting gave 635 and 637
  windows, saving .001316 and .002228 over C. Of 506 and 490 shared B
  decisions, 130 and 131 changed class. These are stresses, not measured
  clock bounds.
- [Post hoc coverage checks](../../experiments/buzz-retrace/coverage.md)
  kept the fits fixed. Removing both uses of 114 repeated marked
  minutes left 406 windows. C scored .529779, F .529837 and H .557176.
  Separately, a ten-minute buffer at both ends of each record left 623
  windows and losses of .569913, .568786 and .563850 respectively.

At a 50% cutoff H, C and F missed 195, 205 and 201 windows. F raised
loss relative to C in 307. For example, on 255c row 42997 a later mark
on 255b row 41987 raised the forecast from 81.4% to 84.5%. B did not
backtrack. On 244a row 32868 the earlier mark in the two minutes
ending with 245a row 33499 cut the forecast from 9.8% to 7.4%. B
backtracked. Neither had met the criterion in the previous three minutes.

## Coverage and attribution

| Tag | 2019 UTC first–last minute starts, rounded down | Rows | Scored as B |
| --- | --- | ---: | ---: |
| 241a | Aug 29 08:33 – Aug 30 07:58 | 1,406 | 171 |
| 241b | Aug 29 09:43 – Aug 30 06:36 | 1,254 | 158 |
| 244a | Sep 1 19:20 – Sep 3 05:54 | 2,075 | 61 |
| 245a | Sep 2 19:23 – Sep 3 08:15 | 773 | 40 |
| 255b | Sep 12 07:11 – Sep 13 00:49 | 1,059 | 45 |
| 255c | Sep 12 08:04 – Sep 12 16:15 | 492 | 34 |
| 259a | Sep 16 09:25 – 15:27 | 363 | 59 |
| 259b | Sep 16 10:28 – Sep 17 08:59 | 1,352 | 66 |

Of 8,774 boundaries, 3,418 lacked clock overlap, 2,470 failed history
or depth checks and 2,239 had equal flags. Follow-up excluded 7/325
later and 6/322 earlier cases. The 634 windows use 520 distinct marked
A minutes and 1,181 distinct B outcome steps. Inputs truncated at each
decision gave identical histories. A second implementation reconstructed
all windows and outcomes and reproduced probabilities within 0.000001
using a different optimizer. This is exploratory reuse of four deployments.

The [field report, S164F](../../SOURCES.md#s164f-double-deployments)
and study assignments separate wearers independently of timing.
Exclude 248a/b, 250a/b and the second device on 255b's wearer (255a).
Use only published baseline minutes, which can include post-exposure
time. The deployment logs and recorded movement support tag use, but
continuous attachment is unverified. In particular 259a released early
(Fig. 3.14). [#401](norway-pair-separation.md) found the strongest
proximity evidence for 241. The minute table cannot resolve competing
clicks, echoes, recorder delays, sound travel or reception at B. No
pair establishes a listener response. Test new close pairs with
synchronized sound arrivals, continuous pressure and prey measurements
before interpreting any change as a reaction.

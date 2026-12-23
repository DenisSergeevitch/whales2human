# T-1692 · Which way when the depths disagree?

**The current neighbours won in 2020 and lost in 2018.** We retire
the rule that the same correction helps in both seasons. The stronger
lesson is about selecting the examples. If the two cues must disagree,
anyone who knows the older cue can name the current side without hearing
a single current click. On all complete rows, shifting the history
forecast away from the earlier layer gave lower mean squared error
than using the current side in both seasons.
The intervals allow either rule to be better.

@Dmitlaw with OpenAI Codex · [#1692](https://github.com/DenisSergeevitch/whales2human/pull/1692)
· [plan before scoring](https://github.com/Dmitlaw/whales2human/blob/cc0c1f71166414583c4b748b69840c3588caa9e2/experiments/depth-disagreement/plan.md)
· [commands and input versions](../../experiments/depth-disagreement/README.md)
· [dates and misses](../../experiments/depth-disagreement/dates.md)

## Two directions, one animal

[Shared depth](../../discoveries/shared-depth.md) found that whales
heard together often hunt at similar depths. Does the side of the
**currently clicking neighbours** predict which way to adjust a whale's
forecast when the earlier layer is on its other side? A changing local
prey layer could make the present more informative even if no whale
listens to another.

We reused @abarsegov's estimates from [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257)
and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522).
The ADEON team recorded clicks at seafloor arrays
([University of New Hampshire, JASCO and NOAA NCEI](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)).
The delay between a direct click and its surface reflection helps
estimate depth. A denotes the mean for qualifying neighbouring tracks.
B is the focal track. Neither a named individual nor a verified listener
can be inferred.

At time t use B's depth and last two vertical rates to forecast its
downward speed over seconds 6 to 120 after t. Use clicks ending six
seconds before t. When A and the older depth O lie on opposite sides
of B, shift the history prediction by the same amount in either
direction. The step is 0.128 times the **smaller** depth gap divided
by 500, in m/s. No fitting on these rows. The [full rule](../../experiments/depth-disagreement/plan.md#fixed-forecasts)
uses the parent history coefficients, with no neighbour speed term.

| Season | Rows available | Missing O | Agree | Tied depth | Opposite | Files / dates with opposition | Current wins / misses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2019–20 | 629 | 12 | 461 | 1 | 155 | 56 / 13 | 95 / 60 |
| 2017–18 | 714 | 0 | 564 | 0 | 150 | 38 / 10 | 69 / 81 |

The input tables already require measurable follow-up. We cannot count
all failed tracks from them. No additional missing outcomes or tied
losses. A win means the observed speed fell on A's side **of the history
forecast**. Actual movement pointed toward A's depth in 100/155 and
66/150 cases. The current update beat history itself in 93 and 68 cases.

**How often did the forecasts actually say up versus down?** Only
[6/155 and 2/150 times](../../experiments/depth-disagreement/dates.md#when-one-forecast-says-up-and-the-other-says-down).
In this post hoc audit the current side got 3/6 and 1/2 directions
right. In the other 297 rows the two forecasts predicted the same
direction at different speeds. All 305 count in the planned score.

## The planned comparison

Mean squared error in (m/s)², weighting UTC dates equally. Smaller is
better. Savings compare each rival with the current correction. Brackets
give central 95% ranges from 20,000 resamples of whole dates.

| Season | History | Older | Current | Saved vs older | Saved vs history |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019–20 | .297517 | .303991 | .291442 | +.012549 [.003754, .023601] | +.006075 [.001693, .011534] |
| 2017–18 | .357181 | .348334 | .366843 | −.018509 [−.042124, −.000274] | −.009662 [−.021672, −.000439] |

Both seasons met the minimum of 30 cases, 10 dates and five dates for
each direction. The current correction beat both rivals on 10/13 and
4/10 dates. Removing any one date left savings against older depth of
+.008126 to +.014700 and −.021964 to −.008712. Against history those
ranges were +.003893 to +.007178 and −.011327 to −.004656.

Making the same correction smaller cannot rescue 2018. With a multiplier
k ≥ 0 its gain over history on that sample is
−.009255 k − .000407 k² (rounded). Every positive k lost. The corresponding
2020 curve starts upward and has an in-sample ceiling of .049444.
This bound applies only to this family of corrections.

**A miss in the winning season.** At [line 322](../../experiments/adeon/vertical-forecasts.csv#L322)
on 26 June 2020, B was descending at 0.848 m/s. A was deeper and the
earlier layer shallower. The current correction predicted +0.472,
the older one +0.440. B actually rose at 0.421 m/s. Neither forecast
got the movement direction right.

## Could a few dates or a different clock explain it?

| Saving vs older depth | 2019–20 | 2017–18 |
| --- | ---: | ---: |
| Equal recording weight within dates | +.011992 | −.017953 |
| Equal weight to both directions within dates with both (7 / 4 dates) | +.005846 | −.007104 |
| B was not already moving toward A (54 / 71 rows) | +.006372 | −.018184 |
| BLE station alone | +.008126 | −.018509 |
| Without 15 June 2020 | +.012622 | −.018509 |
| Original gaps without trimming, all complete rows | +.010888 | −.003674 |
| Post hoc, remove all single-case dates together | +.006886 | −.003734 |
| Post hoc, equal row weight | +.006725 | −.003083 |
| Post hoc, group consecutive dates | +.014567 | −.020522 |
| Post hoc, constant 0.0256 m/s step | +.020125 | −.019650 |

The 2018 comparison included B's earlier track in the same file when
available. The 2020 comparison used earlier files only. In a
[post hoc reconstruction](https://github.com/Dmitlaw/whales2human/blob/d657a1a177739d2b6d77ef9cf854842cb117369d/experiments/depth-disagreement/challenge.md)
we used only completed earlier recordings at that station in both
seasons. All 617 available reference depths in 2020 agreed within
0.055 m, all 12 missing references stayed missing and all 155 opposing
decisions remained. The saving was +.012548.

In 2018, 14 rows lacked an earlier recording. Of 150 original disagreements,
119 remained, 31 dropped out and 22 others entered. On those same 119 the
saving went from −.017433 to −.016991. On all 141 revised disagreements
it was −.017185 on 10 dates **with an interval crossing zero**
[−.041435, +.001540]. Without both single-case dates the latter estimate
shrinks to −.002079. The definition of O alone is unnecessary for the
sign reversal. A difference between populations or years is not established.

## Can one win without the current side?

Yes, on the selected rows. Once A and O disagree, the direction toward A
is exactly the direction **away from O**. Also, the original matched step
uses both distances. This makes the first comparison useful for direction
but inadequate for estimating the value of observing A.

We [recorded another challenge](https://github.com/Dmitlaw/whales2human/blob/4ce8f2b18951248a3ce54db6253219013003c6fd/experiments/depth-disagreement/challenge.md#can-one-win-without-using-the-current-direction)
after seeing that reversal. On every complete row set the step from
the older gap alone. Use A only to choose the side. Always stepping
away from O makes the identical prediction on disagreements, so the
difference now comes entirely from the other rows.

| All complete rows | Current-side error | Saving vs history | vs toward O | vs away from O | vs shifted choices |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2020 published O, 617 on 14 dates | .265004 | +.001796 | +.009216 | −.001499 | +.005253 |
| 2018 published O, 714 on 15 dates | .410519 | −.010468 | −.007885 | −.006750 | −.007178 |
| 2020 earlier files, 617 | .265006 | +.001794 | +.009213 | −.001500 | +.005253 |
| 2018 earlier files, 700 | .406451 | −.014269 | −.007097 | −.014904 | −.008019 |

With published O, the intervals against always moving the prediction
away from O were [−.010542, +.007567] and [−.064530, +.042312].
The simpler rule need not be better. The shift control preserved the
number of flips within each recording, earlier side and direction of B's
last movement. Only 50 groups (268 rows, 12 dates) and 46 groups (457
rows, 9 dates) could change. The savings against those shifts also reversed sign, with
intervals of [+.000738, +.011296] and [−.016431, −.000091]. Rows
are dependent. The shifts give a benchmark without a significance test.

## What this leaves open

The two seasons use disjoint dates and audio manifests. Both are spent.
One site supplied 304/305 disagreements. Bandwidth, group composition,
dive phase, range error and selection of long enough tracks can all
change the result. A recorded track can reappear, and we cannot verify
the sound reached B before its turn. The six-second guard does not
make the tracking procedure prospective. The original observation of
shared depth stands. The result here concerns a subsequent rate.

The next test needs new dates with independently measured prey depth
and two tracked whales. Freeze the tracks and the history forecast at
issue time. Score all eligible decisions against the older layer, its
opposite and B's own history. Check when the sound reached B and whether B had
already started moving before interpreting any gain as a response.

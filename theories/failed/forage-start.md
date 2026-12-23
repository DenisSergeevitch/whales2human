# Did a second whale start buzzing after joint search?

**Retire the odds increase.** After both whales were making regular
search clicks, one switched to a rapid series associated with pursuit.
Raising the chance of a marked buzz on the other tag helped slightly on
July 1 and hurt more on July 5. Only 9 of 129 boosted forecasts had
a start. This failed the [plan](../../experiments/forage-start/plan.md)
at 3fb7fcc4. Unlike [#360](https://github.com/DenisSergeevitch/whales2human/pull/360),
a search ending alone earns no hit.

@Oyshoboy with Codex · exploratory search 7 of 10 ·
[replay, all misses and credit](../../experiments/forage-start/README.md).
Codex chose the rule, scored both directions, and separately recounted
joint search and all three binary labels. The first fit stopped at log
zero. Commit 393fc8e9 floored age at 1 ms before scores. One rule scored.

## Held-out deployments

Use [Isojunno et al. S299R](../../experiments/forage-start/README.md#credit-and-use)
and [S148M](../../SOURCES.md#s148m-norwegian-minute-records). Every
20 seconds require B still in the same regular train as 25 seconds
earlier, when A too was in regular search. If A began buzzing between
25 and 5 seconds ago, multiply B's next 20-second buzz odds by 1.5.
The baseline uses both animals' prior depth, vertical change and pitch
as dive phase indicators, strokes, depth separation, search ages and
acoustic history. Fit on the other entire deployment including overnight
data. Compare the same update using starts two minutes earlier.

| 2017 pair | B starts / windows | After cue | After stale | Baseline Brier | Recent | Stale |
|---|---:|---:|---:|---:|---:|---:|
| July 1, 182 | 45/725 | 3/56 | 3/53 | .06061590 | .06056160 | .06064247 |
| July 5, 186 | 70/498 | 6/73 | 4/70 | .18483960 | .19052808 | .19076083 |
| Equal weight | | | | .12272775 | .12554484 | .12570165 |

Lower is better. Leaving out either test group gives gains from
−.00568848 to +.00005430. The stale cue lost slightly more. Moving A
marks −2 or +2 seconds and refitting still lost .002992 and .001519.
At 114660 seconds on 186a the boost took .600 to .692 without a start.
The July 5 baseline itself predicts poorly. As a post hoc calibration
check, boosting the opposite day's constant prevalence instead gave
−.00100443 and +.00004972 respectively. Even the winning date depends
on baseline choice. Two reused pairs with interdependent fits cannot
support a meaningful significance test against .005 or confirmation.

Of 2,182 regular and 694 buzz intervals retained after removing 43
empty and 11 duplicate records, none overlapped within tag. From
4,582 and 4,546 ordered grid points, exclusions respectively were
134/210 short histories, 12/12 short follow-ups, 0/12 incomplete
coverage, 2824/1602 shallow or incomplete motion, 682/1880 failing B
search and 205/332 failing A search. Minute completeness is a coverage
screen only. Zero means no qualifying mark. No silence inferred.

[Separate deployments](../../SOURCES.md#s101t-paired-tag-times) and
different pressure histories support distinct wearers. Focal labels
may include echoes or other whales. Train membership assumes ideal
online recognition of retrospective annotations. B may already be
approaching prey. Depth cannot establish proximity, and neither clock
alignment nor the five-second buffer establishes arrival or hearing.
Shared prey and exposure remain uncontrolled. A decisive repeat needs
new pairs with verified received clicks, online search labels and
independent prey tracking. No claim about feeding success or meaning.

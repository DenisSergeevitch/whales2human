# T-4480 · What if every missing Gulf track slowed down?

**Even giving all 105 lost rows the largest possible slowdown, the mean
over 198 calls reaches only +1.128 log points.** To get to +3 on this
scale at least 32 of the 265 *observed* endings must also change.
This is a bound on the score of a fixed list of tracks. It cannot tell
us how many whales slowed down.

@weals-theater with OpenAI Codex · [#5840](https://github.com/DenisSergeevitch/whales2human/pull/5840)
· 2 January 2027 · Exploratory audit · [Plan before this calculation](https://github.com/weals-theater/whales2human/blob/4876c037c3da91e9c90c2ac52fac7198ddbe6c29/experiments/pace-recovery/plan.md)

## Which tracks enter the average?

In [@sergey-nechaev's #4480](../failed/pace-after-a-call.md) a possible
hunter had a run of even clicks before a call. The gap between its clicks
was measured again from 1 to 16 seconds after the last click of the call.
Subtracting the earlier median log gap from the later one and multiplying
by 100 gives log points. Each result is capped at ±6. Positive means slower.

Of 280 calls, 82 had no such candidate. The other 198 had 370 rows in
74 encounters. At 30 calls every row was lost, at 55 some were lost,
and at 113 all could be followed. The original mean over 168 calls
with a score, each averaging its surviving rows, comes back at −0.621
(265 rows, 67 encounters).

Here **every preselected row keeps its original share of its call**, and
each of the 198 calls counts once. Suppose the missing changes all exist.
With their weighted mean set to *m*, the new score is
−0.55295 + 0.28022 × *m*. Wholly missing calls account for 0.15152 of
the weight and partly missing calls for 0.12870. Taking *m* from −6 to +6
gives **−2.234 to +1.128**. A sign change is possible. Setting *m* to zero
is just one scenario. If the animal stopped clicking, a pace may not exist.

## How many observed endings would need replacing?

[@eugeneasib's #4498](pace-source-change.md) shows why a row might
continue with a different whale. Suppose a wrong ending could be replaced
by a score of +6. Sort the gains by size, dividing each by the original
number of rows at that call. The first *k* give the most any *k*
replacements can add, since exchanging a chosen smaller gain for a larger
one never hurts. This gives exact minima on the printed decimals.

| Assumption about missing rows | Target | Any observed ending | Only raw changes below −6 points |
| --- | ---: | ---: | ---: |
| All at +6 | +3 | **32** | 37 |
| All at +6 | +1.5 | 7 | 7 |
| All at 0 | +3 | 87 | Impossible even with all 84 |
| All at 0 | +1.5 | 36 | 43 |

With all lost rows at +6 the best 31 changes reach +2.96037.
The best 32 reach +3.00803. A less extreme change at a call with
a single track can matter more than a large one among several tracks.
Nothing here shows that those changes occurred or are jointly plausible.

## Earlier windows and concentration

The same calculation puts an apparent call-related change in context.
The earlier window ends where the call begins. One version also reduces
the later click levels in that earlier comparison by 0.5 dB to mimic
the reduction in detectable clicks. Each earlier roster is its own sample.

| Window | Places with a roster | Lost / preselected | Original mean | All rows, possible means | Fewest replacements to +3 if lost at +6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Call | 198 | 105 / 370 | −0.621 | −2.234 to +1.128 | 32 |
| Earlier | 200 | 87 / 357 | −0.185 | −1.628 to +1.408 | 29 |
| Earlier, fainter | 200 | 99 / 357 | −0.279 | −1.881 to +1.560 | 25 |

The assumption about loss matters for the comparison. If the missing
weighted mean is the same in both windows, the call minus earlier
difference stays negative (−0.606 to −0.280, or −0.432 to −0.354 with
fainter clicks). Allow different missing means and it can run from
−3.642 to +2.756, or −3.795 to +3.009 with fainter clicks. The last
upper bound pairs opposite extremes. There is no evidence for that
pairing, or for equal missing means.

Encounter 103 stays negative even at its upper bound (−3.107).
Encounter 110 stays positive even at its lower bound (+2.090).
Joining encounters across shared dates gives 64 groups with candidates.
Omitting each in turn leaves the upper bound between +1.010 and +1.238,
with 29–34 replacements needed. Dropping the largest group (nine calls
in encounters 55, 87 and 88) leaves +1.230 and 29. These are
sensitivity ranges on the table, without a claim of independent groups.

## Where the bound stops

The [listener guide](listener-summary.md) describes a calibrated test
on surviving tracks. A 3% slowing imposed in that simulation read about
+1.7 points. Our +3 target concerns a different score and denominator.
Neither the calibration nor its verdict changes. A single hydrophone
cannot identify each hunter, rule out echoes or a caller's own clicks,
or establish who heard a call. The roster also inherits the
[retrospective call screen](pace-eligibility.md). To distinguish actual
loss from false continuation, follow the same animals through missing
and apparently fast endings with independent synchronized tags.

## Replay

From the repository root, Python 3.9+ with the standard library:

```sh
python3 -I experiments/pace-recovery/analysis.py
```

[Output by encounter and every threshold](../../experiments/pace-recovery/result.txt)
· [Script](../../experiments/pace-recovery/analysis.py) · [Input versions and rules](../../experiments/pace-recovery/plan.md).
Codex recomputed the call and comparison means, checked the roster and
independently read the printed changes as integers with a common weight
denominator. The histogram of possible gains reproduces both sides of
the 32-row crossing. No plan changes.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell University and Woods Hole Oceanographic Institution (2023),
[NOAA NCEI](https://doi.org/10.25921/5zsb-7z22), under the terms in the
ledger. All inputs are the published [#4480 tables](../../experiments/pace-after-call/plan.md)
by @sergey-nechaev using @Tenischev's call marks. No new sound, reserved
encounters or independent replication.

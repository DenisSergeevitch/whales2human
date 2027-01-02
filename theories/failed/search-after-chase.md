# T-3716 · Faster search on the other tag did not reliably predict an earlier return

@ormeilu with Codex · [#3716](https://github.com/DenisSergeevitch/whales2human/pull/3716)
· 27 December 2026 · [Movement and hunting](../current/listener-summary.md)

**Retire the half-second adjustment.** After a feeding buzz on tag B,
we predicted how long until its next marked train of ordinary search
clicks. When the median gap shortened between two earlier search
trains on A, we subtracted half a second from B's predicted wait.
When it lengthened we added half a second. This helped slightly on
July 1 and hurt on July 5, even when keeping only the first use of
each cue. Neither night tells us whether B heard A.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* This test counts a return as unknown if the next train is a doubtful one (at most 5 clicks, or more than 5 a second; the table's authors leave these out). If such trains are left out *before* the next one is looked for, 113 returns count on July 1 in place of 59, and the half second no longer helps (−0.005 s² in place of +0.246). On July 5 it hurts as before. In 20 copies that lack as many trains drawn by lot it helps on July 1 in ten, and in 20 more that keep the doubtful ones in nine ([T-5512](../../experiments/norway-trains/README.md)).

## The same speedup preceded opposite errors

On July 5, trains 64302 and 64313 on A gave a speedup. Two chases
on B, 20665 and 20666, each had a forecast of 3.07 s. Moving it to
2.57 s helped when train 58491 began at the marked end. It hurt when
train 58502 began 5.3 s later. These share the very same cue. For
the immediate return, waiting to recognize the end could already
be too late.

[The plan](../../experiments/search-after-chase/plan.md) follows
[T-956](tempo-return.md) on the same July 1 and 5, 2017 Norwegian
pairs. That test used the other tag's feeding rate. Here both ordinary
trains finished 60–600 s before B even began its buzz. At B's marked
end we used the nine closest examples from the other deployment, keeping
both directions and overnight continuations together. Own history includes
B's chase duration, preceding gap, previous recovery, depth and vertical
speed, plus the first scheduled run flag. Context adds A's depth, train
length, lead and average pace. Only the adjustment uses the order of
A's two median gaps. All scores use the same verified returns per date.

Mean squared error in seconds squared for onset waits capped at 15 s.
Lower is better. The constant changes also start from context.

| July | Graded | Training mean | Own | Context | Adjusted | Always −0.5 | Always +0.5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 59 | 23.8864 | 23.6980 | 22.2853 | 22.0395 | 22.2398 | 22.8308 |
| 5 | 168 | 18.4945 | 17.0019 | 16.6722 | 17.3941 | 16.3139 | 17.5304 |

Both dates cleared the support floor. On July 5 both comparisons
failed, with a larger loss after slowing (15.9902 to 17.2158, 32/93
wins) than after speeding up (17.5178 to 17.6151, 37/75). On July 1
the two changes gave 28.0016 to 28.0778 (16/34) and 14.5111 to 13.8273
(13/25) respectively.

## Which forecasts could be graded?

Use Isojunno et al. and the 3S crews'
[S299R](../../SOURCES.md#s299r-regular-search-trains) reviewed intervals,
[Lam et al. S101T](../../SOURCES.md#s101t-paired-tag-times) joint bounds
and [S101C](../../SOURCES.md#s101c-clock-comparison) corrected origins.
All 2,930 timestamps agree to printed seconds. Removing 43 empty and
11 repeated entries left 2,182 ordinary trains and 694 buzzes. Following
[T-312](zero-pause.md), require the very next positive mark to be regular
with ≥5 detections at ≤5 per second. Never substitute a later train or
score the summary pause. A weak mark or another buzz leaves the outcome
unknown.

| B | Buzzes | Outside coverage | No usable A pair | Issued | Weak | Buzz next | Graded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 182a | 141 | 63 | 14 | 64 | 29 | 0 | 35 |
| 182b | 87 | 0 | 27 | 60 | 36 | 0 | 24 |
| 186a | 187 | 30 | 68 | 89 | 33 | 3 | 53 |
| 186b | 279 | 29 | 63 | 187 | 71 | 1 | 115 |

No other exclusions. Faster cues yielded 25/51 and 75/131 graded,
slower 34/73 and 93/145. No ties. Of the 59 and 168 graded returns,
20 and 63 began immediately, 4 and 6 reached the cap, and 26 and 17
lacked a known recent recovery. Assigning each unresolved wait either
0 or 15 s to minimize or maximize the saving over context gives
**−3.73 to +4.13** and **−3.40 to +2.47** across all issued forecasts
with the fits fixed. These endpoints suffice because the difference
of two squared errors is linear in the outcome. Selection or masking
could reverse either sign.

## Could one source or another alignment do as well?

Savings over context in s². Positive helps. Parentheses give graded
counts except for the hour deletion range.

| Check | July 1 | July 5 |
| --- | ---: | ---: |
| All | +0.246 (59) | −0.722 (168) |
| B=a / B=b | +0.075 / +0.495 | −0.167 / −0.978 |
| First use of newer A train | +0.208 (50) | −0.588 (112) |
| Before first scheduled run | +0.134 (41) | −0.665 (68) |
| Overlapping, different pace | +0.871 (42) | −0.849 (147) |
| A / same-tag sign on common cases | +0.128 / −0.197 (55) | −0.672 / −0.028 (167) |
| Omit one issue hour | −0.757 to +0.657 (9 hours) | −1.118 to −0.488 (11 hours) |
| A clock −10 s / +10 s, refit | +0.104 (59) / +0.263 (59) | −0.234 (166) / −0.909 (165) |

No near copies met the one-second two-boundary rule, including the
extra history and outcome screens. Injecting a copy of B's buzz on A
blocked all 400 decisions. B's own two earlier trains supplied the
same-tag sign, keeping the context unchanged. Even requiring ≥5 s of
overlap with a B train differing in median gap by ≥10% left the loss
on July 5. Overlap challenges a simple sequential source. Echoes,
split trains and competing detections remain possible.

Moving A earlier/later lost, added or changed the newer cue or sign
for 0/2/8 and 1/1/6 decisions on July 1, 8/0/35 and 8/2/35 on July 5.
Rotating distinct newer train signs within sender, including zero and
keeping reuses together, matched or beat the gain in 127/621 and
2,401/2,695 combinations. Neither cleared 5%. Two reused dates cannot
estimate population uncertainty from repeated buzzes.

## Would a smaller change have worked?

[After scoring](../../experiments/search-after-chase/checks.md) we
allowed any common nonnegative step with forecasts clipped to 0–15 s.
Between clipping points the loss is quadratic. Checking each endpoint
and interior minimum gives 0.496 s on July 1 (MSE 22.03944) and
**zero on July 5** (16.67217). Only this fixed direction, context and
graded set are covered. An independent 1 ms grid agreed. Removing
immediate starts left 39 and 105 waits, all over one second. Savings
were +0.945 and −0.533. This uses future outcomes.

The minimum modeled margin from A's end to B's onset after estimated
travel was 19.35 and 16.06 s, with no missing fixes among issued cases.
These are scenarios using positions at mark starts. The table cannot
bound clock drift, path length, annotation latency or attachment error.
B was already chasing prey by issue. Shared dive stage, prey and
exposure remain plausible. Next test on new nearby pairs with
synchronized sound, verified arrivals, movement before the cue and
independently marked first search clicks, including weak returns.

## Replay

Save the [pinned CSV](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv)
outside the checkout. Python 3.11+, standard library, no manual decisions.

```sh
python3 -I experiments/search-after-chase/score.py ../Supplement_data.csv --rows
```

The program verifies SHA-256, checks truncated histories and added
marks at issue, and prints both tables' counts and scores. Each case
lists B tag, buzz, older and newer A IDs, step sign, next ID, observed
seconds or None, own, context and adjusted predictions, same-tag sign
and overlap flag. Codex separately rebuilt times from GMTtime plus
decimal tenths, scanned backward for returns and recomputed neighbor
distances and scores. All 400 links and 227 grades agreed, maximum
forecast difference below 2 × 10⁻¹⁵ s. This checks arithmetic on
the same recordings.

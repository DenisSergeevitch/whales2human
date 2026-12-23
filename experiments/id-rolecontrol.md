# The same two labels with the opening order reversed

[Plan](id-rolecontrol-plan.md) · [Per-pair costs](id-rolecontrol-results.txt)

**The planned rule failed.** Of two role reversals it ordered one
strictly correctly and tied on the other. The 0.10 ms gate accepted
both labels for ten queries and neither for one. Only one query
received a unique correct match. The name order on this small
subset is predictable even without acoustic measurements.

| Held pair group | Pairs | First caller rule | Aligned lag | Earlier lag | True accepts | False accepts | Both | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Feb 3 ordinary |4|4|4|2|8|7|7|0|
| Feb 3 reversal 240/259 |1|0|1|0|2|2|2|0|
| Feb 17 reversal 309/304 |1|0|0.5|0|1|1|1|1|

The final four columns count individual aligned queries. Earlier
windows received no acceptances. The four Jan 23 gallery values
were 150, 149, 150, 150 samples for 5560 and 148 throughout for
5561. The 0.10 ms radius equals 4.41 samples, more than twice their
median difference. For 309/304 the peaks were 93 and 147. The two
permutations cost 57+1 and 55+3 samples, explaining the tie.

## Method and limits

Audit the primary #1511 pairs after inspecting their published scores.
Use equal PCM on the entire overlap. Map the first #1399 mark of each
call to this clock for order, before removing close anchors. A positive
onset difference means 5560 starts first. All four Jan 23 pairs had
5561 first, giving the fixed first-caller rule. Use 47 anchors per
label across the ten pairs, over 10 ms from every opposing mark,
inside the intersection with 40 ms left and 10 ms right margins.
Take the strongest mean absolute normalized autocorrelation at
89–220 samples in 441-sample windows starting 88 samples before
each anchor or 1,323 samples earlier for the control. Each query pays
its median absolute distance to the four gallery lags per name.
Take the cheaper permutation or independently accept each name
within 4.41 samples. An independent implementation reproduced the counts.

Only Feb 3 has both orders. This comparison cannot separate individual
anatomy, role, direction and label construction from two reversals.
Neither the earlier control nor common PCM excludes spatial effects.
Use simultaneous localized calls with repeated reversals on more days.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips).
Follow [#1511](id-coincident.md#replay) for clips 1–362 and dependencies.
The script replays that experiment before filtering to this pair and type.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_rolecontrol.py ../inputs > ../roles.txt
cmp ../roles.txt experiments/id-rolecontrol-results.txt
```
